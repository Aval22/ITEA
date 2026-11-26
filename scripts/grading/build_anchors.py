#!/usr/bin/env python3
"""
Grading layer 3 (issue #2): anchored zero-shot NLI scores E3 and K3 for the
18,796 O*NET 30.2 tasks. Runs locally (Apple MPS GPU if available). Work is
saved in chunks, so an interrupted run resumes where it stopped.

Usage:
    caffeinate -i python scripts/grading/build_anchors.py --external data/external [--limit 64]
"""

import argparse
import datetime
import json
import os
import time

import pandas as pd

from itea.onet import CURRENT, onet_dir, read as onet_read

from itea.grading.anchors import ANCHORS, MODEL, entailment_logits, grade


def _reuse(a, tasks, cdir, model, tok, device):
    """Logits for `tasks`: cached ones of a previous release for identical texts, new ones scored."""
    import numpy as np
    prev = onet_read(onet_dir(a.external, a.reuse_release), "Task Statements")["Task"].reset_index(drop=True)
    files = [os.path.join(cdir, f"logits_{s:05d}_{len(prev)}.csv") for s in range(0, len(prev), a.chunk)]
    missing = [f for f in files if not os.path.exists(f)]
    if missing:
        raise SystemExit(f"cached logits of release {a.reuse_release} incomplete: {len(missing)} chunks missing")
    old = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    lookup = dict(zip(prev, range(len(prev))))            # identical texts share a row
    pos = tasks["Task"].map(lookup)
    new = tasks.loc[pos.isna(), "Task"].drop_duplicates()
    path = os.path.join(cdir, f"logits_new_{CURRENT}_{len(new)}.csv")
    if os.path.exists(path):
        fresh = pd.read_csv(path)
    else:
        fresh = entailment_logits(new, model, tok, device=device, batch_size=a.batch)
        fresh.to_csv(path, index=False)
    fresh.index = new.to_numpy()
    out = pd.DataFrame(index=tasks.index, columns=old.columns, dtype=float)
    hit = pos.notna()
    out.loc[hit] = old.iloc[pos[hit].astype(int)].to_numpy()
    out.loc[~hit] = fresh.loc[tasks.loc[~hit, "Task"]].to_numpy()
    # verification: re-score a random sample of reused texts
    sample = tasks.loc[hit, "Task"].drop_duplicates().sample(min(a.check, int(hit.sum())), random_state=20261125)
    again = entailment_logits(sample, model, tok, device=device, batch_size=a.batch)
    cached = old.iloc[sample.map(lookup).astype(int)].to_numpy()
    diff = float(np.abs(again.to_numpy() - cached).max())
    meta = {"reused_from_release": a.reuse_release, "n_reused": int(hit.sum()), "n_scored_new": int(len(new)),
            "check_n": int(len(sample)), "check_max_abs_logit_diff": round(diff, 5)}
    return out.reset_index(drop=True), meta


def _write(a, g, revision, device, tasks, t0, extra=None):
    suffix = f"_limit{a.limit}" if a.limit else ""
    os.makedirs(a.out, exist_ok=True)
    g.round(4).to_csv(os.path.join(a.out, f"task_anchors{suffix}.csv"), index=False)
    meta = {"layer": 3, "built": datetime.date.today().isoformat(), "model": a.model, "model_revision": revision,
            "device": device, "anchors": ANCHORS, "onet_release": CURRENT, "n_tasks": int(len(tasks)),
            "seconds": round(time.time() - t0, 1), **(extra or {})}
    json.dump(meta, open(os.path.join(a.out, f"task_anchors{suffix}.meta.json"), "w"), indent=2)
    print(json.dumps({k: v for k, v in meta.items() if k != "anchors"}, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--external", default="data/external")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--out", default="v4.0/outputs/grading")
    ap.add_argument("--cache", default="data/external/nli")
    ap.add_argument("--chunk", type=int, default=500)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--limit", type=int, default=None, help="score only the first N tasks (timing test)")
    ap.add_argument("--reuse-release", default=None,
                    help="reuse the cached logits of this O*NET release for task texts that did not change "
                         "(e.g. 30.2 when building on 31.0); only new texts are scored")
    ap.add_argument("--check", type=int, default=64, help="reused tasks re-scored to verify the reuse")
    a = ap.parse_args()

    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(a.model)
    model = AutoModelForSequenceClassification.from_pretrained(a.model).to(device)
    revision = getattr(model.config, "_commit_hash", None)

    ts = onet_read(onet_dir(a.external), "Task Statements")
    tasks = ts.rename(columns={"O*NET-SOC Code": "SOC", "Task ID": "TaskID"})[["SOC", "TaskID", "Task"]]
    if a.limit:
        tasks = tasks.head(a.limit)

    slug = a.model.replace("/", "__")
    cdir = os.path.join(a.cache, slug)
    os.makedirs(cdir, exist_ok=True)
    t0, parts = time.time(), []
    reuse_meta = None
    if a.reuse_release:
        logits, reuse_meta = _reuse(a, tasks, cdir, model, tok, device)
        g = pd.concat([tasks[["SOC", "TaskID"]].reset_index(drop=True), grade(logits)], axis=1)
        _write(a, g, revision, device, tasks, t0, reuse_meta)
        return
    for s in range(0, len(tasks), a.chunk):
        path = os.path.join(cdir, f"logits_{s:05d}_{len(tasks)}.csv")
        if os.path.exists(path):
            parts.append(pd.read_csv(path))
            continue
        lg = entailment_logits(tasks["Task"].iloc[s:s + a.chunk], model, tok, device=device, batch_size=a.batch)
        lg.to_csv(path, index=False)
        parts.append(lg)
        done = min(s + a.chunk, len(tasks))
        rate = done / (time.time() - t0)
        print(f"{done}/{len(tasks)} tasks · {rate:.1f} tasks/s · ~{(len(tasks) - done) / rate / 60:.0f} min left", flush=True)

    logits = pd.concat(parts, ignore_index=True)
    g = pd.concat([tasks[["SOC", "TaskID"]].reset_index(drop=True), grade(logits)], axis=1)
    suffix = f"_limit{a.limit}" if a.limit else ""
    os.makedirs(a.out, exist_ok=True)
    g.round(4).to_csv(os.path.join(a.out, f"task_anchors{suffix}.csv"), index=False)
    meta = {"layer": 3, "built": datetime.date.today().isoformat(), "model": a.model, "model_revision": revision,
            "device": device, "anchors": ANCHORS, "onet_release": CURRENT, "n_tasks": int(len(tasks)),
            "seconds": round(time.time() - t0, 1)}
    json.dump(meta, open(os.path.join(a.out, f"task_anchors{suffix}.meta.json"), "w"), indent=2)
    print(json.dumps({k: v for k, v in meta.items() if k != "anchors"}, indent=2))


if __name__ == "__main__":
    main()

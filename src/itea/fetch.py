"""
Download the public inputs of the EU pipeline and verify them by SHA-256.

The AXI task grades ship inside the package (itea/data/). The O*NET text
database and the BLS crosswalks are third-party files and are fetched from
their publishers instead of being redistributed.
"""

from __future__ import annotations

import hashlib
import os
import urllib.request
import zipfile

from .onet import DEFAULT_DIRS

SOURCES = {
    # O*NET 31.0 (August 2026), CSV edition: the base of ITEA 4.2 (decision D66)
    "onet": {
        "url": "https://www.onetcenter.org/dl_files/database/db_31_0_csv.zip",
        "file": "db_31_0_csv.zip",
        "sha256": "55033fc68b4c13ec23e7f74dc6378660f6e854e75d55d6e333ae0a761d3987cd",
    },
    "isco_soc": {
        "url": "https://www.bls.gov/soc/ISCO_SOC_Crosswalk.xls",
        "file": "ISCO_SOC_Crosswalk.xls",
        "sha256": "0936c78c4ab2cb0b61d7cfe3dcf0f94d943a4e30b11dade1f11676307e2c0aae",
    },
    "soc_2010_2018": {
        "url": "https://www.bls.gov/soc/2018/soc_2010_to_2018_crosswalk.xlsx",
        "file": "soc_2010_to_2018_crosswalk.xlsx",
        "sha256": "f3a847561562d3e5a30eb848f2902a5f7b02e9c48b3d7f2cc8879899fbc242a7",
    },
}

# O*NET 30.2 text edition: the base of ITEA 4.1, kept so that 4.1 can be rebuilt
# (`fetch(release="30.2")`, then ITEA_ONET_RELEASE=30.2 when running the scripts).
ONET_30_2 = {
    "url": "https://www.onetcenter.org/dl_files/database/db_30_2_text.zip",
    "file": "db_30_2_text.zip",
    "sha256": "b5479271931796b838f7173dc0f673a9ec961b7833ac87168fd11e92e7453741",
}

# External references used only to validate itea.grading (never to build it).
VALIDATION_SOURCES = {
    "eloundou": {
        # Eloundou et al. (2024), human and GPT-4 exposure labels per O*NET task; MIT licence.
        "url": "https://raw.githubusercontent.com/openai/GPTs-are-GPTs/"
               "0471612fef3cc22b74fb884d27bff9dbd3770582/data/full_labelset.tsv",
        "file": "eloundou_full_labelset.tsv",
        "sha256": "094378905e1f3349e50a9a83dc69643a2ef227954d611c8316a46da08cb3d8de",
    },
}

# bls.gov rejects requests without a browser-like user agent
_HEADERS = {"User-Agent": "Mozilla/5.0 (ITEA Framework; https://github.com/Aval22/ITEA)"}


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(dest: str = "data/external", verify: bool = True, release: str = "31.0") -> dict:
    """
    Download every source into `dest` (skipping files already present) and
    unpack the O*NET archive. Returns the local paths keyed as in SOURCES,
    plus "onet_dir" for the unpacked database.
    """
    os.makedirs(dest, exist_ok=True)
    paths = {}
    sources = {**SOURCES, **VALIDATION_SOURCES}
    if release == "30.2":
        sources["onet"] = ONET_30_2
    elif release != "31.0":
        raise ValueError(f"unknown O*NET release {release!r}: use '31.0' or '30.2'")
    for key, src in sources.items():
        path = os.path.join(dest, src["file"])
        if not os.path.exists(path):
            req = urllib.request.Request(src["url"], headers=_HEADERS)
            with urllib.request.urlopen(req) as r, open(path, "wb") as f:
                f.write(r.read())
        if verify and sha256(path) != src["sha256"]:
            raise ValueError(f"{src['file']}: SHA-256 mismatch; the publisher may have "
                             "replaced the file. Re-run with verify=False to accept it.")
        paths[key] = path
    with zipfile.ZipFile(paths["onet"]) as z:
        z.extractall(dest)
    paths["onet_dir"] = os.path.join(dest, DEFAULT_DIRS[release])
    return paths

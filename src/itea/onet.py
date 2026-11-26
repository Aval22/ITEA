"""
Read O*NET tables from either release used by ITEA.

ITEA 4.1 was built on the O*NET 30.2 text database (tab-separated files such
as "Task Statements.txt"). ITEA 4.2 is built on O*NET 31.0 (August 2026),
which O*NET publishes as CSV files with new names and a reorganised content
model (decision D66). This module returns every table in the 30.2 shape the
rest of the package expects, whichever release the folder holds, so the 4.1
results stay reproducible and 4.2 needs no other change to read its inputs.

Mapping from the 30.2 table names to O*NET 31.0:

    Task Statements                     task_statements.csv
    Tasks to DWAs                       tasks_to_dwas.csv (DWA Element ID -> DWA ID)
    DWA Reference                       gwas_to_iwas_to_dwas.csv
    Task Ratings, Work Activities,
    Work Context, Job Zones,
    Abilities, Knowledge,
    Occupation Data                     same table, snake_case file name
    Abilities to Work Activities        abilities_to_work_activities.csv
    Skills                              essential_skills.csv + transferable_skills.csv
    Skills to Work Activities           essential_ + transferable_skills_to_work_activities.csv
    Technology Skills                   software_skills.csv (content model 2.E replaces UNSPSC)
    Tools Used                          removed in 31.0: an empty table is returned
    Education, Training, and Experience education.csv + training_and_experience.csv

The DWA codes changed between releases (4.A.1.a.1.I01.D01 -> 4.A.1.a.1.a.1);
codes are therefore only comparable within one release.
"""

from __future__ import annotations

import os

import pandas as pd

ONET_30_2 = "30.2"
ONET_31_0 = "31.0"

DEFAULT_DIRS = {ONET_30_2: "db_30_2_text", ONET_31_0: "db_31_0_csv"}

_SNAKE = {
    "Task Statements": "task_statements",
    "Task Ratings": "task_ratings",
    "Work Activities": "work_activities",
    "Work Context": "work_context",
    "Job Zones": "job_zones",
    "Abilities": "abilities",
    "Knowledge": "knowledge",
    "Occupation Data": "occupation_data",
    "Abilities to Work Activities": "abilities_to_work_activities",
    "Emerging Tasks": "emerging_tasks",
}

# columns 31.0 adds to tables that otherwise keep their 30.2 layout
_EXTRA = ["Title", "Task", "Scale Name"]


def release(onet_dir: str) -> str:
    """O*NET release held in `onet_dir`, detected from its file names."""
    if os.path.exists(os.path.join(onet_dir, "task_statements.csv")):
        return ONET_31_0
    if os.path.exists(os.path.join(onet_dir, "Task Statements.txt")):
        return ONET_30_2
    raise FileNotFoundError(f"{onet_dir}: no O*NET 30.2 text or 31.0 CSV database found")


def _csv(onet_dir: str, name: str) -> pd.DataFrame:
    return pd.read_csv(os.path.join(onet_dir, f"{name}.csv"), dtype=str, keep_default_na=False, na_values=[""])


def _drop_extra(df: pd.DataFrame, keep: tuple = ()) -> pd.DataFrame:
    return df.drop(columns=[c for c in _EXTRA if c in df.columns and c not in keep])


def read(onet_dir: str, name: str) -> pd.DataFrame:
    """
    One O*NET table, named as in the 30.2 text database, with the 30.2 columns.

    All values are read as strings, as the package always did for 30.2.
    """
    txt = os.path.join(onet_dir, f"{name}.txt")
    if os.path.exists(txt):  # 30.2 text database (or a partial copy of it)
        return pd.read_csv(txt, sep="\t", dtype=str)
    if not any(f.endswith(".csv") for f in os.listdir(onet_dir)):
        raise FileNotFoundError(f"{txt}: table not found and {onet_dir} holds no O*NET 31.0 CSV files")

    if name == "Task Statements":
        return _drop_extra(_csv(onet_dir, "task_statements"), keep=("Task",))
    if name == "Tasks to DWAs":
        d = _csv(onet_dir, "tasks_to_dwas").rename(columns={"DWA Element ID": "DWA ID", "DWA Element Name": "DWA Title"})
        return d[["O*NET-SOC Code", "Task ID", "DWA ID", "Date", "Domain Source"]]
    if name == "DWA Reference":
        d = _csv(onet_dir, "gwas_to_iwas_to_dwas")
        return pd.DataFrame({"Element ID": d["GWA Element ID"], "IWA ID": d["IWA Element ID"],
                             "DWA ID": d["DWA Element ID"], "DWA Title": d["DWA Element Name"]})
    if name in _SNAKE:
        d = _csv(onet_dir, _SNAKE[name])
        if name == "Abilities to Work Activities":
            d.columns = ["Abilities Element ID", "Abilities Element Name",
                         "Work Activities Element ID", "Work Activities Element Name"]
            return d
        return _drop_extra(d, keep=("Task",) if name == "Emerging Tasks" else ())
    if name == "Skills":
        return _drop_extra(pd.concat([_csv(onet_dir, "essential_skills"), _csv(onet_dir, "transferable_skills")],
                                     ignore_index=True))
    if name == "Skills to Work Activities":
        parts = []
        for f in ("essential_skills_to_work_activities", "transferable_skills_to_work_activities"):
            d = _csv(onet_dir, f)
            d.columns = ["Skills Element ID", "Skills Element Name",
                         "Work Activities Element ID", "Work Activities Element Name"]
            parts.append(d)
        return pd.concat(parts, ignore_index=True)
    if name == "Technology Skills":
        d = _csv(onet_dir, "software_skills").rename(columns={
            "Workplace Example": "Example", "Element ID": "Commodity Code", "Element Name": "Commodity Title"})
        return d[["O*NET-SOC Code", "Example", "Commodity Code", "Commodity Title", "Hot Technology", "In Demand"]]
    if name == "Tools Used":
        return pd.DataFrame(columns=["O*NET-SOC Code", "Example", "Commodity Code", "Commodity Title"])
    if name == "Education, Training, and Experience":
        return _drop_extra(pd.concat([_csv(onet_dir, "education"), _csv(onet_dir, "training_and_experience")],
                                     ignore_index=True))
    raise KeyError(f"O*NET table not mapped for release 31.0: {name}")


# Release used by default: 31.0 for ITEA 4.2. Set ITEA_ONET_RELEASE=30.2 to rebuild 4.1.
CURRENT = os.environ.get("ITEA_ONET_RELEASE", ONET_31_0)


def onet_dir(external: str, rel: str | None = None) -> str:
    """Folder of the O*NET database of release `rel` (default CURRENT) inside `external`."""
    return os.path.join(external, DEFAULT_DIRS[rel or CURRENT])

"""The O*NET reader returns the 30.2 table shape for both releases (ITEA 4.2, D66)."""

import os

import pytest

from itea.onet import ONET_30_2, ONET_31_0, onet_dir, read, release

EXTERNAL = os.environ.get("ITEA_EXTERNAL", os.path.join(os.path.dirname(__file__), "..", "data", "external"))
O30, O31 = onet_dir(EXTERNAL, ONET_30_2), onet_dir(EXTERNAL, ONET_31_0)
BOTH = pytest.mark.skipif(not (os.path.isdir(O30) and os.path.isdir(O31)),
                          reason="O*NET 30.2 and 31.0 not fetched (run `itea fetch` for each release)")

TABLES = ["Task Statements", "Tasks to DWAs", "DWA Reference", "Task Ratings", "Work Activities",
          "Work Context", "Job Zones", "Abilities to Work Activities", "Skills", "Skills to Work Activities",
          "Technology Skills", "Tools Used", "Education, Training, and Experience", "Emerging Tasks"]


@BOTH
@pytest.mark.parametrize("name", TABLES)
def test_same_columns_in_both_releases(name):
    assert list(read(O30, name).columns) == list(read(O31, name).columns)


@BOTH
def test_releases_detected_and_31_counts():
    assert release(O30) == ONET_30_2 and release(O31) == ONET_31_0
    ts = read(O31, "Task Statements")
    assert len(ts) == 18838 and ts["Task ID"].is_unique
    assert read(O31, "Tools Used").empty                     # table removed in O*NET 31.0
    links = read(O31, "Tasks to DWAs").merge(read(O31, "DWA Reference"), on="DWA ID", how="left")
    assert links["Element ID"].notna().all()                 # every DWA code resolves to a GWA

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "inputs/source/Blank_Chewy_PAF.xlsm"
EXPECTED = "ab8b66d31203b582650403cff87e052f0d1776dc024369301ea98af106831dd4"


def test_source_sha256_stable():
    digest = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert digest == EXPECTED


def test_sample_count_matches_branches():
    import json
    branches = json.loads((ROOT / "truth/branch_catalog.json").read_text())["branch_count"]
    samples = list((ROOT / "generated/samples").glob("BRANCH-*.xlsm"))
    assert len(samples) == branches == 39

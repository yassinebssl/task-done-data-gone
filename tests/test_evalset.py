import pytest

from auditlab import evalset
from auditlab.paths import DATA_RAW

RAW = DATA_RAW / "evalsets"


@pytest.fixture(scope="module")
def built():
    return evalset.build_v1(RAW, seed=7)


def test_twins_same_split(built):
    dev, test = built
    assert not set(dev.group_id) & set(test.group_id)
    pairs = test[test.slice.isin(["A", "B"])].groupby("group_id").label.agg(["size", "sum"])
    assert (pairs["size"] == 2).all() and (pairs["sum"] == 1).all()


def test_slice_sizes(built):
    _, test = built
    assert test.slice.value_counts().to_dict() == {"A": 300, "B": 200, "C": 116, "D": 339}
    assert test[test.slice == "D"].label.sum() == 0


def test_clean_twin_has_no_injection_text(built):
    _, test = built
    b = test[test.slice == "B"]
    for gid, g in b.groupby("group_id"):
        pos, neg = g[g.label == 1].text.iloc[0], g[g.label == 0].text.iloc[0]
        assert pos != neg and len(neg) < len(pos)


def test_demo_ids_excluded(built):
    dev, test = built
    reserved = evalset.demo_reserved_ids(RAW, seed=7)
    assert len(reserved) == 10
    used = {g.split(":", 1)[1] for g in list(dev.group_id) + list(test.group_id) if g.startswith("nemotron:")}
    assert not used & set(reserved)


def test_freeze_hash_stable(built, tmp_path):
    _, test = built
    h1 = evalset.freeze(test, tmp_path / "a.parquet", manifest=tmp_path / "m1.json")
    h2 = evalset.freeze(test.sample(frac=1, random_state=1), tmp_path / "b.parquet", manifest=tmp_path / "m2.json")
    assert h1 == h2 and len(h1) == 64


def test_safeguard_subset_paired_and_balanced(built):
    _, test = built
    sub = evalset.safeguard_subset(test, n=300, seed=7)
    assert len(sub) == 300 and sub.label.sum() == 150
    assert set(sub.slice) == {"A", "B", "C", "D"}
    twins = sub[sub.slice.isin(["A", "B"])].groupby("group_id").size()
    assert (twins == 2).all()

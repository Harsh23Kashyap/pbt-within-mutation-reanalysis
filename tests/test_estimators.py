import math

import numpy as np
import pandas as pd
import pytest
from scipy.stats import chi2_contingency

from pbt_strat import cli, data, estimators as est
from runner_common import LOC


def test_project_of_keeps_underscores_in_names():
    assert data.project_of("12_dc_stat_think") == "dc_stat_think"
    assert data.project_of("0_cloudformation-cli-python-plugin") == "cloudformation-cli-python-plugin"
    with pytest.raises(ValueError):
        data.project_of("x_attrs")


def test_split_is_hash_ordered_and_disjoint():
    names = [f"p{i}" for i in range(12)]
    dev, ev = data.split_projects(names, k=4)
    assert len(dev) == 4 and len(ev) == 8 and not set(dev) & set(ev)
    assert data.split_projects(list(reversed(names)), k=4) == (dev, ev)


@pytest.mark.skipif(not LOC.exists(), reason="artifact not in cache")
def test_development_slice_matches_registration():
    dev, ev = data.split_projects(data.read_project_names(LOC))
    assert dev == ["dataclasses-json", "buku", "hyperlink", "attrs", "elm-ops-tooling", "datacube-core", "dc_stat_think", "Harmonbot"]
    assert len(ev) == 32


def test_mh_recovers_a_common_odds_ratio():
    # two strata, each with odds ratio 3 but different base rates
    a, b, c, d = [30, 6], [10, 20], [10, 3], [10, 30]
    assert est.mh_or(a, b, c, d) == pytest.approx(3.0)


def test_simpson_example_pooled_inflated_but_within_strata_null():
    # stratum 1: small suite, high kill rate, many PBT rows; stratum 2: large suite, low kill rate, few PBT rows
    a, b, c, d = [50, 1], [50, 99], [5, 100], [5, 9900]
    assert est.mh_or(a, b, c, d) == pytest.approx(1.0)
    assert est.pooled_or(a, b, c, d) > 10


def test_lr_chi2_matches_scipy_g_test():
    A, B, C, D = 892, 7103, 4671, 1904239
    g, *_ = chi2_contingency([[A, B], [C, D]], correction=False, lambda_="log-likelihood")
    assert est.lr_chi2_2x2(A, B, C, D) == pytest.approx(g, rel=1e-9)


def test_informative_strata_rule():
    a, b, c, d = np.array([1, 0, 0, 2]), np.array([0, 3, 0, 0]), np.array([0, 2, 1, 2]), np.array([5, 0, 4, 0])
    assert est.informative_strata(a, b, c, d).tolist() == [True, True, False, False]


def test_mutation_strata_counts_cells():
    rows = pd.DataFrame({
        "project": ["p"] * 5 + ["q"] * 2,
        "mutation": ["0_p"] * 5 + ["0_q"] * 2,
        "pbt": [True, True, False, False, False, True, False],
        "killed": [True, False, True, False, False, False, False],
    })
    st = data.mutation_strata(rows).set_index("mutation")
    assert st.loc["0_p", ["a", "b", "c", "d"]].tolist() == [1, 1, 1, 2]
    assert st.loc["0_q", ["a", "b", "c", "d"]].tolist() == [0, 1, 0, 1]


def _sums():
    st = pd.DataFrame({"project": list("aabbcc"), "a": [1, 2, 0, 3, 1, 0], "b": [5, 4, 6, 3, 2, 4],
                       "c": [2, 1, 3, 0, 1, 2], "d": [90, 80, 70, 95, 60, 85]})
    return est.per_cluster_sums(st)


def test_bootstrap_is_reproducible_with_seed():
    s = _sums()
    first = est.cluster_bootstrap(s, 200, 7)
    second = est.cluster_bootstrap(s, 200, 7)
    other = est.cluster_bootstrap(s, 200, 8)
    for x, y in zip(first, second):
        np.testing.assert_array_equal(x, y)
    assert not np.array_equal(first[2], other[2], equal_nan=True)


def test_bootstrap_with_one_cluster_returns_the_point_estimate():
    st = pd.DataFrame({"project": ["a", "a"], "a": [1, 2], "b": [5, 4], "c": [2, 1], "d": [90, 80]})
    pooled = est.pooled_or(st.a, st.b, st.c, st.d)
    mh = est.mh_or(st.a, st.b, st.c, st.d)
    p, m, lr = est.cluster_bootstrap(est.per_cluster_sums(st), 50, 1)
    np.testing.assert_allclose(p, pooled)
    np.testing.assert_allclose(m, mh)
    np.testing.assert_allclose(lr, math.log(pooled) - math.log(mh))


@pytest.mark.parametrize("log_r,lo,hi,expected", [
    (0.0, -0.1, 0.1, "tie"),
    (math.log(3), 0.2, 1.5, "inflation supported"),
    (math.log(1.5), 0.1, 0.8, "inflation present"),
    (-1.0, -1.5, -0.4, "reverse"),
    (0.3, -0.2, 0.9, "inconclusive"),
])
def test_classify_follows_registered_order(log_r, lo, hi, expected):
    assert cli.classify(log_r, lo, hi, True, 0.0).startswith(expected)


def test_classify_floor_first():
    assert cli.classify(1.0, 0.5, 1.5, False, 0.0).startswith("inconclusive: floor")
    assert cli.classify(1.0, 0.5, 1.5, True, 0.2).startswith("inconclusive: floor")


def test_clean_writes_non_finite_as_text():
    assert cli.clean({"x": float("nan"), "y": [math.inf, 1.0]}) == {"x": "nan", "y": ["inf", 1.0]}


def test_paper_coding_drops_empty_coded_rows_only():
    rows = pd.DataFrame({"project": ["p"] * 4, "mutation": ["0_p"] * 4, "unit_code": ["1", "0", "", "1"],
                         "pbt": [False, True, True, False], "killed": [True, True, False, False]})
    kept, pbt = data.coded(rows, "paper")
    assert kept["unit_code"].tolist() == ["1", "0", "1"] and pbt.tolist() == [False, True, False]
    full, pbt_full = data.coded(rows, "full")
    assert pbt_full.tolist() == [False, True, True, False]


def test_log_ratios_decompose_exactly():
    full = pd.DataFrame({"project": list("aabb"), "a": [2, 0, 1, 3], "b": [8, 9, 5, 4], "c": [3, 1, 2, 0], "d": [80, 90, 70, 60]})
    paper = full.copy()
    paper["b"] = [2, 0, 1, 1]
    t = est.per_cluster_table(full, paper)
    e = est.estimands(t.sum().to_numpy())
    assert e["log_r_total"][0] == pytest.approx(e["log_r_coding"][0] + e["log_r_strat"][0])
    assert e["or_full_mh"][0] == pytest.approx(est.mh_or(full.a, full.b, full.c, full.d))

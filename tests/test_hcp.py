import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analyse_extension  # noqa: E402
import hcp  # noqa: E402
import run_extension  # noqa: E402


def test_hcp_with_singleton_groups_is_split_conformal():
    rng = np.random.default_rng(0)
    s = rng.random(19)
    q = hcp.hcp_threshold([np.array([v]) for v in s], 0.2)
    assert q == np.sort(s)[int(np.ceil(0.8 * 20)) - 1]


def test_pooling_equals_hcp_at_adjusted_level():
    # Proposition 1; the 1e-9 absorbs float error at the tied cumulative weight
    rng = np.random.default_rng(1)
    k, alpha = 10, 0.2
    scores = [rng.random(2) for _ in range(k)]
    adj = alpha + (1 - alpha) / (k + 1)
    assert hcp.pooling_threshold(scores, alpha) == pytest.approx(hcp.hcp_threshold(scores, adj + 1e-9))


def test_hcp_threshold_infinite_when_too_few_groups():
    assert hcp.hcp_threshold([np.array([1.0, 2.0])] * 3, 0.2) == np.inf


def test_replay_is_deterministic():
    a = hcp.summarise(hcp.notebook_replay(seed=5, n_trial=3)[1])
    b = hcp.summarise(hcp.notebook_replay(seed=5, n_trial=3)[1])
    assert a == b


def test_runner_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit):
        run_extension.require_seal(str(tmp_path))


def test_runner_refuses_on_changed_file(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "f.txt").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"f.txt": "0" * 64}}))
    with pytest.raises(SystemExit):
        run_extension.require_seal(str(tmp_path))


def test_classify_outcomes():
    c = analyse_extension.classify
    assert c(4.6, 0.1, 4.5582, 5.4151) == "supported"
    assert c(5.4, 0.1, 4.5582, 5.4151).startswith("not supported: matches the notebook")
    assert c(6.5, 0.1, 4.5582, 5.4151) == "not supported: matches neither"
    assert c(4.6, 0.3, 4.5582, 5.4151) == "inconclusive"


def test_analyse_on_synthetic_draws():
    rows = []
    for seed in (1, 2, 3):
        _, trials = hcp.notebook_replay(seed=seed, n_trial=4, m=50)
        rows.append({"seed": seed, "summary": hcp.summarise(trials)})
    res = analyse_extension.analyse({"rows": rows, "n_trial": 4})
    assert res["R"] == 3
    assert 0 <= res["ordering_fraction"] <= 1
    assert set(res["methods"]) == set(hcp.METHODS)

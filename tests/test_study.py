import os
import sys

import pytest
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

import analyze  # noqa: E402
import nist_data  # noqa: E402
import run_pairs  # noqa: E402


def test_kendall_tau_extremes():
    assert analyze.kendall_tau([1, 2, 3], [4, 5, 6]) == 1.0
    assert analyze.kendall_tau([1, 2, 3], [6, 5, 4]) == -1.0


def test_fig4_ranks_match_text():
    rk = analyze.ranks(dict(analyze.FIG4))
    assert rk[analyze.CLOSEST] == 1
    assert rk[analyze.FARTHEST] == 10
    assert rk[analyze.TARGET] == 2


def test_endpoint_rules():
    rows = [{"standardize": s, "lambda_y": 1.0, "seed": seed, "target_rank": r}
            for seed, (raw, std) in enumerate([(1, 5), (2, 6)]) for s, r in ((False, raw), (True, std))]
    assert analyze.endpoint(rows)["verdict"] == "supports"
    rows = [{"standardize": s, "lambda_y": 1.0, "seed": 0, "target_rank": 3} for s in (False, True)]
    assert analyze.endpoint(rows)["verdict"] == "tie"


def test_standardize_per_image():
    x = torch.rand(4, 1, 28, 28) * 3 + 2
    z = nist_data.standardize_per_image(x).reshape(4, -1)
    assert torch.allclose(z.mean(dim=1), torch.zeros(4), atol=1e-6)
    assert torch.allclose(z.norm(dim=1), torch.ones(4), atol=1e-5)


def test_subsample_is_deterministic():
    x, y = torch.arange(100).float(), torch.arange(100)
    a = nist_data.subsample(x, y, 10, 7)[1]
    b = nist_data.subsample(x, y, 10, 7)[1]
    assert torch.equal(a, b)


def test_runner_refuses_existing_output(tmp_path):
    problems = run_pairs.preflight("train", str(tmp_path))
    assert any("refusing to overwrite" in p for p in problems)


def test_runner_test_split_needs_matching_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_pairs, "PKG", str(tmp_path))
    problems = run_pairs.preflight("test", str(tmp_path / "new"))
    assert any("freeze.json" in p for p in problems)


def test_analyze_refuses_overwrite(tmp_path):
    out = tmp_path / "a.json"
    out.write_text("{}")
    prog = tmp_path / "p.jsonl"
    prog.write_text("")
    assert analyze.main([str(prog), "--out", str(out)]) == 2

"""Self-checks for A002's search engine and EVO-0's table task, on a small made-up table."""

from __future__ import annotations

import json
import math
import random
import sys
import zipfile
from pathlib import Path

from pevo.evolve import Trial, aging_evolution, random_search
from pevo.tabular import Log, Table, load_features, load_logs, mutate

ROOT = Path(__file__).resolve().parents[3]
NAN = float("nan")


def landscape(n_side: int = 20, fail_every: int = 7) -> Table:
    """Designs on a grid; the closer to the corner (3, 4), the lower the loss. Every `fail_every`-th
    design's loss turns non-finite at epoch 3. Each epoch costs 1 second."""
    logs, feats = {}, {}
    for i in range(n_side * n_side):
        x, y = divmod(i, n_side)
        base = 4.0 + 0.1 * math.hypot(x - 3, y - 4)
        val = [base + 2.0 / (e + 1) for e in range(50)]
        test = [v + 0.01 for v in val]
        if i % fail_every == 6:
            val[2] = NAN
        logs[i] = Log(tuple([1.0] * 50), tuple(val), tuple(test))
        feats[i] = (float(x), float(y))
    return Table(logs, feats)


def test_training_continues_and_charges_only_the_extra_epochs():
    t = landscape().fresh()
    assert t.train(0, 5) == (5.0, 4.0 + 0.5 + 2.0 / 5)
    cost, _ = t.train(0, 15)
    assert cost == 10.0
    assert t.train(0, 15)[0] == 0.0


def test_a_failing_design_is_charged_to_its_failing_epoch_and_keeps_its_best_finite_loss():
    t = landscape().fresh()
    cost, fit = t.train(6, 50)              # design 6's loss is not finite at epoch 3
    lg = t.logs[6]
    assert cost == 3.0 and fit == min(lg.val[:2])
    assert t.report(6) == lg.test[1]


def test_the_report_is_the_test_loss_at_the_best_validation_epoch():
    t = landscape().fresh()
    t.train(5, 50)
    lg = t.logs[5]
    assert t.report(5) == lg.test[49] and lg.val[49] == min(lg.val)


def test_hurdles_stop_a_design_worse_than_the_median_so_far():
    table = landscape()
    task = table.fresh()
    trial = Trial(task, 1e9, (5, 15, 50), hurdles=True)
    good, bad = 3 * 20 + 4, 19 * 20 + 19      # the optimum, and the far corner
    trial.evaluate(good)
    assert task.trained[good] == 50           # nothing to compare with yet: trained in full
    trial.evaluate(bad)
    assert task.trained[bad] == 5             # worse than the median at epoch 5: stopped
    assert trial.incumbent() == good


def test_the_budget_is_never_exceeded_and_runs_are_reproducible():
    table = landscape()
    out = []
    for _ in range(2):
        order = list(table.ids)
        random.Random(3).shuffle(order)
        trial = Trial(table.fresh(), 600.0, (5, 15, 50), hurdles=True)
        aging_evolution(trial, order, mutate(10), random.Random(3), 20, 5)
        assert trial.spent <= trial.budget
        out.append((trial.spent, trial.incumbent(), len(trial.fitness)))
    assert out[0] == out[1]


def test_a_child_is_one_of_the_parents_nearest_unevaluated_designs():
    table = landscape()
    trial = Trial(table.fresh(), 1e9, (50,), hurdles=False)
    parent = 10 * 20 + 10
    near = table.neighbours(parent)
    for d in near[:9]:
        trial.evaluate(d)
    assert mutate(10)(parent, trial, random.Random(0)) == near[9]   # the only one of the 10 left
    trial.evaluate(near[9])
    assert mutate(10)(parent, trial, random.Random(0)) == near[10]  # all 10 tried: the next nearest


def test_on_a_smooth_landscape_evolution_finds_better_designs_than_random_search():
    """A sanity check that the engine works: where neighbours resemble each other, evolution should
    win at a small budget. (The real question, on NAS-Bench-NLP, is EVO-0's H34.)"""
    table = landscape(n_side=40)
    gaps = []
    for seed in range(20):
        order = list(table.ids)
        random.Random(seed).shuffle(order)
        rs = random_search(Trial(table.fresh(), 1500.0, (5, 15, 50), True), order)
        ae = aging_evolution(Trial(table.fresh(), 1500.0, (5, 15, 50), True), order, mutate(10),
                             random.Random(seed), 20, 5)
        gaps.append(rs.incumbent_fitness() - ae.incumbent_fitness())
    assert sum(gaps) / len(gaps) > 0


def test_the_loaders_read_nas_bench_nlp_files(tmp_path):
    rec = {"recepie_id": 7, "wall_times": [1.5, 2.0], "val_losses": [5.0, None], "test_losses": [5.1, None]}
    with zipfile.ZipFile(tmp_path / "logs.zip", "w") as z:
        z.writestr("logs/log_stats_model_7.json", json.dumps(rec))
    (tmp_path / "f.csv").write_text("recepie_id,v00,v01\n7,0.5,-1.0\n")
    logs = load_logs(tmp_path / "logs.zip")
    assert logs[7].wall == (1.5, 2.0) and logs[7].usable() == 1
    assert load_features(tmp_path / "f.csv") == {7: (0.5, -1.0)}


def test_the_published_evo0_tests_reproduce_from_the_saved_trials(monkeypatch):
    folder = ROOT / "experiments" / "EVO-0"
    if not (folder / "hypothesis_tests.txt").exists():
        import pytest

        pytest.skip("EVO-0 has not been run yet")
    monkeypatch.syspath_prepend(str(folder))
    sys.modules.pop("analysis", None)
    import analysis

    assert analysis.main() == (folder / "hypothesis_tests.txt").read_text()
    sys.modules.pop("analysis", None)


def test_every_evo0_arm_runs_within_budget_and_the_arms_share_their_random_starts():
    import run_evo0

    table = landscape(n_side=30, fail_every=10**9)  # no failures, so every design costs the same
    table.median_full = 50.0                      # 50 one-second epochs, so the budget is 200 x 50
    rows = {arm: run_evo0.run_trial(table, arm, seed=1) for arm in run_evo0.ARMS}
    for arm, r in rows.items():
        assert r["arm"] == arm and r["spent"] <= r["budget"] == 200 * 50.0
        assert r["regret"] is not None and r["regret"] >= 0
        assert len(r["incumbent_val_at_quarters"]) == 4
    assert rows["RS-50"]["designs"] == 200        # full training: exactly 200 designs fit
    assert run_evo0.run_trial(table, "AE+H", seed=1) == rows["AE+H"]

"""Run EVO-0 part 1 (A002 section 7): does our search code beat random search on NAS-Bench-NLP?

    python run_evo0.py --logs WORK/train_logs_single_run/logs.zip \
        --features WORK/data/doc2vec_features_lowdim.csv --out ../../experiments/EVO-0/results

Four arms x 100 seeded trials, each with a budget of 200 full-training equivalents:
RS-50 (random, full training), RS+H (random, halving hurdles at epochs 5 and 15), AE-50 (aging
evolution, population 20, tournament 5) and AE+H (aging evolution with the same hurdles).
Within a seed every arm draws designs from the same random order, and the two evolution arms use
the same random choices. Plain Python: no GPU, nothing downloaded, nothing of NAS-Bench-NLP's run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import subprocess
import time
from pathlib import Path

from pevo.evolve import Trial, aging_evolution, random_search
from pevo.tabular import Table, load_features, load_logs, mutate

SEEDS = range(100)
BUDGET_FULL_TRAININGS = 200
RUNGS = (5, 15, 50)
POPULATION, TOURNAMENT, NEAREST = 20, 5, 10
ARMS = ("RS-50", "RS+H", "AE-50", "AE+H")


def run_trial(table: Table, arm: str, seed: int) -> dict:
    task = table.fresh()
    order = list(table.ids)
    random.Random(seed).shuffle(order)
    trial = Trial(task, BUDGET_FULL_TRAININGS * table.median_full, RUNGS, hurdles=arm.endswith("+H"))
    if arm.startswith("RS"):
        random_search(trial, order)
    else:
        aging_evolution(trial, order, mutate(NEAREST), random.Random(10_000 + seed), POPULATION, TOURNAMENT)
    best = trial.incumbent()
    regret = None if best is None else task.report(best) - table.best_test
    # the incumbent's regret at quarters of the budget, for the learning curve
    quarters = []
    for q in (0.25, 0.5, 0.75, 1.0):
        fits = [f for s, f in trial.curve if s <= q * trial.budget and f is not None]
        quarters.append(min(fits) if fits else None)
    return {"arm": arm, "seed": seed, "regret": regret, "spent": trial.spent, "budget": trial.budget,
            "designs": len(trial.fitness), "best": best, "incumbent_val_at_quarters": quarters}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--logs", type=Path, required=True)
    ap.add_argument("--features", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    t0 = time.perf_counter()
    table = Table(load_logs(a.logs), load_features(a.features))
    here = Path(__file__).parent
    meta = {"designs": len(table.ids), "best_test": table.best_test, "median_full_wall": table.median_full,
            "budget_full_trainings": BUDGET_FULL_TRAININGS, "rungs": RUNGS, "population": POPULATION,
            "tournament": TOURNAMENT, "nearest": NEAREST, "seeds": len(SEEDS),
            "logs_sha256": hashlib.sha256(a.logs.read_bytes()).hexdigest(),
            "features_sha256": hashlib.sha256(a.features.read_bytes()).hexdigest(),
            "code_commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                                          cwd=here).stdout.strip()}
    a.out.mkdir(parents=True, exist_ok=True)
    with (a.out / "trials.jsonl").open("w") as fh:
        for seed in SEEDS:
            for arm in ARMS:
                fh.write(json.dumps(run_trial(table, arm, seed)) + "\n")
            if seed % 10 == 9:
                print(f"seed {seed + 1}/{len(SEEDS)}, {time.perf_counter() - t0:.0f} s", flush=True)
    meta["seconds"] = round(time.perf_counter() - t0, 1)
    (a.out / "run.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()

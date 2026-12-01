"""EVO-0 part 1's pre-registered tests (A002 section 7), from the saved trials.

Regret = reported test loss - the table's lowest test loss (lower is better). Differences are paired
by seed; ranges are 95% percentile bootstraps over the 100 seeds (10,000 resamples, seed 0).

H34  RS-50 - AE+H > 0, range excluding 0 (primary)
H35  RS+H  - AE+H > 0, range excluding 0
H36  RS-50 - AE-50 > 0, range excluding 0

Run from the repository root:  python3 experiments/EVO-0/analysis.py
"""
import json
import random
import statistics
from pathlib import Path

HERE = Path(__file__).parent
RESAMPLES = 10_000
TESTS = {"H34": ("RS-50", "AE+H"), "H35": ("RS+H", "AE+H"), "H36": ("RS-50", "AE-50")}


def main(folder: Path = HERE / "results") -> str:
    rows = [json.loads(x) for x in (folder / "trials.jsonl").read_text().splitlines() if x]
    run = json.loads((folder / "run.json").read_text())
    by = {(r["arm"], r["seed"]): r for r in rows}
    arms = sorted({r["arm"] for r in rows}, key=["RS-50", "RS+H", "AE-50", "AE+H"].index)
    seeds = sorted({r["seed"] for r in rows})
    if any(by[(a, s)]["regret"] is None for a in arms for s in seeds):
        raise SystemExit("a trial found no design with a finite loss")
    L = [f"EVO-0 part 1: NAS-Bench-NLP (PTB), {run['designs']:,} designs; {len(seeds)} seeds; budget "
         f"{run['budget_full_trainings']} full trainings each; population {run['population']}, tournament "
         f"{run['tournament']}, {run['nearest']} nearest; hurdles at epochs {run['rungs'][:-1]}", "",
         f"{'arm':8s}{'mean regret':>13s}{'median':>9s}{'designs tried':>15s}"]
    for a in arms:
        reg = [by[(a, s)]["regret"] for s in seeds]
        n = statistics.fmean(by[(a, s)]["designs"] for s in seeds)
        L.append(f"{a:8s}{statistics.fmean(reg):13.4f}{statistics.median(reg):9.4f}{n:15.1f}")
    L += ["", "Predictions (mean paired difference in regret [95% range]; > 0 means the second arm is better):"]
    rng = random.Random(0)
    idx = [[rng.randrange(len(seeds)) for _ in seeds] for _ in range(RESAMPLES)]
    for h, (x, y) in TESTS.items():
        d = [by[(x, s)]["regret"] - by[(y, s)]["regret"] for s in seeds]
        boot = sorted(statistics.fmean(d[i] for i in ix) for ix in idx)
        lo, hi = boot[int(0.025 * RESAMPLES)], boot[int(0.975 * RESAMPLES) - 1]
        verdict = "PASS" if lo > 0 else "FAIL"
        L.append(f"  {h}  {x} - {y}: {statistics.fmean(d):+.4f}  [{lo:+.4f}, {hi:+.4f}]  {verdict}")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    print(main(), end="")

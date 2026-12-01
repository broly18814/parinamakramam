"""EVO-0 part 1: NAS-Bench-NLP's table as a search task (A002 section 7).

Plain picture: 14,322 small designs were already trained by NAS-Bench-NLP's authors, and their
scores after every training round were saved. "Training" a design here means looking those up, so
our search code can be checked in seconds without a GPU.

The rules (fixed in A002 section 7 before this code was written):
- training a design to epoch e costs the sum of its first e epoch wall times; training further
  later costs only the extra epochs;
- a design whose log ends, or whose loss is not finite, stops there: its time up to that epoch is
  still charged, and its fitness is its best finite validation loss so far (None if none);
- fitness = best validation loss over the epochs trained;
- the reported result = the test loss at that best-validation epoch.

The table is read as data only (JSON and CSV); none of NAS-Bench-NLP's code is run.
"""
from __future__ import annotations

import csv
import json
import math
import random
import statistics
import zipfile
from dataclasses import dataclass
from pathlib import Path

from pevo.evolve import Trial


@dataclass(frozen=True)
class Log:
    wall: tuple[float, ...]
    val: tuple[float, ...]
    test: tuple[float, ...]

    def usable(self) -> int:
        """Epochs with a finite validation and test loss before the first non-finite one."""
        n = min(len(self.wall), len(self.val), len(self.test))
        for i in range(n):
            if not (math.isfinite(self.val[i]) and math.isfinite(self.test[i])):
                return i
        return n


def _floats(xs) -> tuple[float, ...]:
    return tuple(float("nan") if x is None else float(x) for x in xs)


def load_logs(path: Path) -> dict[int, Log]:
    """The logs, from NAS-Bench-NLP's `logs.zip` or a folder of its JSON files, by `recepie_id`."""
    out: dict[int, Log] = {}

    def add(raw: bytes) -> None:
        x = json.loads(raw)
        out[int(x["recepie_id"])] = Log(_floats(x["wall_times"]), _floats(x["val_losses"]),
                                        _floats(x["test_losses"]))

    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as z:
            for name in sorted(z.namelist()):
                if name.endswith(".json"):
                    add(z.read(name))
    else:
        for f in sorted(path.rglob("*.json")):
            add(f.read_bytes())
    return out


def load_features(path: Path) -> dict[int, tuple[float, ...]]:
    with path.open(newline="") as fh:
        rows = csv.reader(fh)
        next(rows)
        return {int(r[0]): tuple(float(v) for v in r[1:]) for r in rows}


class Table:
    """The task interface of pevo.evolve, backed by the logs. Each trial gets its own `trained`
    state through `fresh()`, so trials never share training progress."""

    def __init__(self, logs: dict[int, Log], features: dict[int, tuple[float, ...]]):
        self.logs = logs
        self.ids = sorted(set(logs) & set(features))
        self.features = features
        self.trained: dict[int, int] = {}
        self._order: dict[int, list[int]] = {}       # nearest-neighbour order, computed once per design
        self.best_test = min(min(t for t in lg.test[:lg.usable()]) for lg in logs.values() if lg.usable())
        self.median_full = statistics.median(sum(lg.wall) for lg in logs.values())

    def fresh(self) -> Table:
        t = object.__new__(Table)
        t.__dict__.update(self.__dict__)
        t.trained = {}
        return t

    def train(self, design: int, rung: int) -> tuple[float, float | None]:
        lg = self.logs[design]
        done = self.trained.get(design, 0)
        # a run that fails (its log ends, or a loss isn't finite) is charged up to the failing epoch
        charged_to = min(rung, lg.usable() + 1, len(lg.wall))
        cost = sum(lg.wall[done:max(done, charged_to)])
        self.trained[design] = max(done, charged_to)
        best = min(lg.val[:min(self.trained[design], lg.usable())], default=None)
        return cost, best

    def report(self, design: int) -> float:
        lg = self.logs[design]
        n = min(self.trained.get(design, 0), lg.usable())
        i = min(range(n), key=lambda k: lg.val[k])
        return lg.test[i]

    def neighbours(self, design: int) -> list[int]:
        """Every other design, nearest first, by Euclidean distance on the 10-number fingerprint
        (ties: the smaller id)."""
        order = self._order.get(design)
        if order is None:
            f = self.features[design]
            dist = [(sum((a - b) ** 2 for a, b in zip(f, self.features[d], strict=True)), d)
                    for d in self.ids if d != design]
            order = self._order[design] = [d for _x, d in sorted(dist)]
        return order


def mutate(k: int = 10):
    """A002 section 7's mutation: a uniformly random pick among the parent's k nearest designs not yet
    evaluated in this trial; if all k were evaluated, the nearest unevaluated design."""
    def child(parent: int, trial: Trial, rng: random.Random) -> int:
        table = trial.task
        assert isinstance(table, Table)
        near = table.neighbours(parent)
        fresh = [d for d in near[:k] if d not in trial.fitness]
        if fresh:
            return rng.choice(fresh)
        return next(d for d in near[k:] if d not in trial.fitness)
    return child

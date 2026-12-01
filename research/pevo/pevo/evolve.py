"""A002's search engine: aging evolution with halving hurdles, and random search, over anything
that can be "trained" to a given fidelity (docs/research/A002-continuously-evolving-architecture.md).

Plain picture: keep a small population of designs. Each round, pick a few at random, take the best
of them as the parent, make a child from it, train the child, add it, and retire the oldest
member. "Hurdles" save effort: a child is trained a little first, and only trained further if it
beats the median of everything trained that far before.

For EVO-0 the "training" is a lookup in NAS-Bench-NLP's table (pevo.tabular), so the search code
can be checked on the CPU in seconds. Later stages plug in real training behind the same interface.

The interface a task provides (see `Task`):
- `train(design, rung)` trains a design up to fidelity `rung` (continuing, if it was trained
  before) and returns (cost of this increment, fitness so far). Lower fitness is better; None means
  it has no finite fitness.
- `report(design)` gives the number reported if this design is the final choice.
Nothing here runs any outside code.
"""
from __future__ import annotations

import random
import statistics
from collections import deque
from collections.abc import Callable, Hashable, Iterable, Sequence
from dataclasses import dataclass, field
from typing import Protocol

Design = Hashable


class Task(Protocol):
    def train(self, design: Design, rung: int) -> tuple[float, float | None]: ...

    def report(self, design: Design) -> float: ...


class OutOfBudget(Exception):
    """The next training increment would exceed the budget, so the trial ends."""


@dataclass
class Trial:
    """One search run: the budget it may spend, what it spent, and every design it trained."""

    task: Task
    budget: float
    rungs: Sequence[int]                       # the fidelities, last = full training
    hurdles: bool
    spent: float = 0.0
    fitness: dict = field(default_factory=dict)    # design -> best fitness so far (None if none)
    seen_at: dict = field(default_factory=dict)    # rung -> fitnesses of designs that reached it
    curve: list = field(default_factory=list)      # (spent, incumbent's fitness) after each design

    def _step(self, design: Design, rung: int) -> float | None:
        cost, fit = self.task.train(design, rung)
        if self.spent + cost > self.budget:
            raise OutOfBudget
        self.spent += cost
        self.fitness[design] = fit
        self.seen_at.setdefault(rung, []).append(fit)
        return fit

    def evaluate(self, design: Design) -> float | None:
        """Train one design: straight to full fidelity, or rung by rung while it clears each hurdle.
        A hurdle is the median fitness of every design that reached that rung before it in this trial."""
        fit = None
        rungs = self.rungs if self.hurdles else self.rungs[-1:]
        for k, rung in enumerate(rungs):
            before = [f for f in self.seen_at.get(rung, []) if f is not None]
            fit = self._step(design, rung)
            last = k == len(rungs) - 1
            if last or fit is None or (before and fit > statistics.median(before)):
                break
        self.curve.append((self.spent, self.incumbent_fitness()))
        return fit

    def incumbent(self) -> Design | None:
        """The design with the best fitness so far (ties: the one trained first)."""
        best, best_fit = None, None
        for d, f in self.fitness.items():
            if f is not None and (best_fit is None or f < best_fit):
                best, best_fit = d, f
        return best

    def incumbent_fitness(self) -> float | None:
        d = self.incumbent()
        return None if d is None else self.fitness[d]


def random_search(trial: Trial, order: Iterable[Design]) -> Trial:
    """Train designs in the given (random) order until the budget runs out."""
    try:
        for d in order:
            trial.evaluate(d)
    except OutOfBudget:
        pass
    return trial


def aging_evolution(trial: Trial, order: Iterable[Design], mutate: Callable[[Design, Trial, random.Random], Design],
                    rng: random.Random, population: int, tournament: int) -> Trial:
    """Regularised (aging) evolution (Real et al. 2019): the first `population` designs come from
    `order`; then repeatedly the best of a random `tournament` is the parent, its child is trained
    and added, and the oldest member leaves."""
    pop: deque = deque()

    def key(d: Design) -> tuple:
        f = trial.fitness.get(d)
        return (f is None, f if f is not None else 0.0)

    it = iter(order)
    try:
        while len(pop) < population:
            d = next(it)
            trial.evaluate(d)
            pop.append(d)
        while True:
            parent = min(rng.sample(list(pop), tournament), key=key)
            child = mutate(parent, trial, rng)
            trial.evaluate(child)
            pop.append(child)
            pop.popleft()
    except (OutOfBudget, StopIteration):
        pass
    return trial

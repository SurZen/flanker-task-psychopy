# shuffle.py
from __future__ import annotations
import random
from typing import List, Dict, Any, Optional

def shuffle_with_max_run(trials: List[Dict[str, Any]], field: str, max_run: int, seed: Optional[int]=None, tries: int=5000):
    """Shuffle while preventing runs > max_run for a categorical field (e.g., congruency)."""
    rng = random.Random(seed)
    best = None
    best_worst = 10**9

    for _ in range(tries):
        tmp = trials[:]
        rng.shuffle(tmp)
        run = 1
        worst = 1
        ok = True
        for i in range(1, len(tmp)):
            if tmp[i].get(field) == tmp[i-1].get(field):
                run += 1
            else:
                run = 1
            worst = max(worst, run)
            if run > max_run:
                ok = False
                break
        if ok:
            return tmp
        if worst < best_worst:
            best_worst = worst
            best = tmp
    return best if best is not None else trials

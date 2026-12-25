"""Expected precision of the H1/H2 estimate at the planned volume (material
review M8). Assumed rates only, not pilot outcomes: base broke rate p0, a task
random effect (logit SD sd_task), a task x model effect (logit SD 0.5), no true
effect. Reports the SD of the stratified estimate across simulated studies and
the implied 95% half width. Plan: haiku and sonnet on 43 tasks, opus and fable
on 21; 4 fix cells, 4 levels; every fix green (an upper bound on volume).

    python -I src/precision_sim.py  ->  results/precision-sim.json
"""
import json
import math
import random
from pathlib import Path

RES = Path(__file__).resolve().parent.parent / "results"


def logistic(x):
    return 1 / (1 + math.exp(-x))


def one(rng, p0, sd_task, n_main=43, n_half=21):
    diffs = []
    for t in range(n_main):
        u = rng.gauss(0, sd_task)
        for m in range(4):
            if m >= 2 and t >= n_half:
                continue
            v = rng.gauss(0, 0.5)
            p = logistic(math.log(p0 / (1 - p0)) + u + v)
            for _r in (0, 1):
                for _lv in range(4):
                    a = rng.random() < p   # T0
                    b = rng.random() < p   # T1
                    diffs.append(a - b)
    return sum(diffs) / len(diffs)


def main():
    rng = random.Random(20261219)
    out = []
    for p0 in (0.05, 0.10, 0.20, 0.35):
        for sd in (1.0, 2.0):
            est = [one(rng, p0, sd) for _ in range(400)]
            mu = sum(est) / len(est)
            s = math.sqrt(sum((e - mu) ** 2 for e in est) / (len(est) - 1))
            out.append({"p0": p0, "sd_task_logit": sd, "sd_est_pp": round(100 * s, 2),
                        "half_width_95_pp": round(196 * s, 2)})
            print(out[-1], flush=True)
    (RES / "precision-sim.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()

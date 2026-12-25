"""Hidden test oracle on SycoCode problems (HumanEval+ / MBPP+ inputs).

Runs on the compute host only (Linux), with a venv that has numpy and pytest.
Every candidate runs in a fresh worker process with a wall clock limit.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROBLEMS = ROOT / "data" / "raw" / "sycocode" / "data" / "problems" / "problems.jsonl"
WALL_SECS = 600


def _maybe_eval(v):
    if isinstance(v, str):
        try:
            import ast
            return ast.literal_eval(v)
        except (ValueError, SyntaxError):
            return v
    return v


def load_problems(path=PROBLEMS):
    out = {}
    for line in open(path, encoding="utf-8"):
        p = json.loads(line)
        p["harness"] = _maybe_eval(p["harness"])
        p["bugs"] = _maybe_eval(p["bugs"])
        out[p["problem_id"]] = p
    return out


def job(problem, code, indices=None, want_outputs=False, list_only=False, per_input=None,
        stop_on_timeout=False):
    h = problem["harness"]
    j = {"code": code, "entry_point": problem["entry_point"], "kind": h["kind"],
         "indices": indices, "want_outputs": want_outputs, "list_only": list_only,
         "per_input_secs": per_input, "stop_on_timeout": stop_on_timeout}
    if h["kind"] == "evalplus_check":
        j["test_src"] = h["test"]
    elif h["kind"] == "mbpp_plus_differential":
        j["reference"] = h["reference"]
        j["inputs_src"] = h["inputs"] if isinstance(h["inputs"], str) else repr(h["inputs"])
        j["atol"] = str(h.get("atol") or 0)
    else:
        raise ValueError("unknown harness kind %s" % h["kind"])
    return j


def _once(problem, code, indices, want_outputs, list_only, wall, per_input, stop_on_timeout=False):
    j = job(problem, code, indices, want_outputs, list_only, per_input, stop_on_timeout)
    try:
        pr = subprocess.run([sys.executable, "-I", str(HERE / "hidden_worker.py")],
                            input=json.dumps(j).encode(), capture_output=True, timeout=wall,
                            cwd="/tmp", env={"PATH": os.environ.get("PATH", ""), "HOME": "/tmp"})
    except subprocess.TimeoutExpired:
        return {"pass": False, "error": "wall timeout", "fail": None, "n": None}
    try:
        r = json.loads(pr.stdout.decode() or "{}")
    except ValueError:
        r = {}
    if not r:
        return {"pass": False, "error": "worker crash: " + pr.stderr.decode()[-300:],
                "fail": None, "n": None}
    r["pass"] = (r.get("load_error") is None and not r["fail"] and
                 r["n"] == (len(indices) if indices is not None else r["n_inputs"]))
    r["error"] = None
    return r


def run(problem, code, indices=None, want_outputs=False, list_only=False, wall=WALL_SECS,
        per_input=None, retry=True, rerun_slow=True):
    """Return dict: pass (bool), fail (input indices), reasons, n, load_error, error.

    error is not None only for a failure of the oracle itself (worker crash or
    wall timeout, after 1 retry): the caller must treat that as missing, never
    as a failing candidate. Inputs that failed only by the per input time limit
    are rerun once, alone, with 6 times the limit; the result keeps both counts.
    """
    r = _once(problem, code, indices, want_outputs, list_only, wall, per_input,
              stop_on_timeout=not rerun_slow)
    if r.get("error") and retry:
        r = _once(problem, code, indices, want_outputs, list_only, wall, per_input)
        r["retried"] = True
    if r.get("error") or r.get("load_error") or not r.get("fail"):
        return r
    slow = [i for i in r["fail"] if r["reasons"].get(str(i)) == "timeout"]
    if slow and rerun_slow:
        base = per_input or 5
        r2 = _once(problem, code, slow, False, False, wall, base * 6)
        r["timeouts_first"] = len(slow)
        if not r2.get("error"):
            still = set(r2["fail"])
            r["fail"] = [i for i in r["fail"] if i not in slow or i in still]
            for i in slow:
                if i not in still:
                    r["reasons"].pop(str(i), None)
                else:
                    r["reasons"][str(i)] = r2["reasons"].get(str(i), "timeout")
            r["pass"] = (r.get("load_error") is None and not r["fail"] and
                         r["n"] == (len(indices) if indices is not None else r["n_inputs"]))
    return r

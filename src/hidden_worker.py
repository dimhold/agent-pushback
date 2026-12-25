"""Run a candidate solution on test inputs in a fresh process.

Reads one JSON job on stdin, writes one JSON answer on stdout. Run it only
through hidden.py, which starts it with a wall clock limit. Linux only (the
per input limit uses SIGALRM). Never run it on the laptop: the candidate code
is whatever the agent wrote.

Inputs and expected outputs are parsed here from the benchmark's own Python
source, not passed through JSON: JSON would turn tuples into lists and break
the equality checks.

job = {code, entry_point, kind ("evalplus_check" | "mbpp_plus_differential"),
       test_src (evalplus) | reference + inputs_src + atol (mbpp),
       indices (optional list), want_outputs (bool), list_only (bool),
       per_input_secs (optional, default PER_INPUT_SECS)}

The answer goes to a private copy of the original stdout, taken before any
candidate code runs; file descriptors 1 and 2 then point to /dev/null, so
whatever the candidate prints cannot corrupt the answer (material review B1).
Each failing input gets a reason: "wrong", "timeout" or "raises <Type>".
"""
import ast
import copy
import json
import math
import os
import re
import time
import signal
import sys

PER_INPUT_SECS = 5
NAMES = {"inf": math.inf, "nan": math.nan, "float": float, "set": set, "frozenset": frozenset,
         "tuple": tuple, "list": list, "dict": dict, "int": int, "str": str, "range": range,
         "True": True, "False": False, "None": None, "complex": complex, "math": math}


class Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise Timeout()


def lit(node_or_src):
    src = node_or_src if isinstance(node_or_src, str) else ast.unparse(node_or_src)
    try:
        return ast.literal_eval(src)
    except (ValueError, SyntaxError):
        return eval(src, dict(NAMES))  # benchmark data, not agent code


def parse_evalplus(test_src):
    """Return (preamble namespace with assertion, inputs, results, atol)."""
    tree = ast.parse(test_src)
    check = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "check"]
    if not check:
        raise ValueError("no check()")
    body = check[0].body
    got = {}
    for n in body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            if n.targets[0].id in ("inputs", "results"):
                got[n.targets[0].id] = lit(n.value)
    if "inputs" not in got:
        raise ValueError("non-standard check()")
    m = re.search(r"assertion\(candidate\(\*inp\), (?:exp|ref_func\(\*inp\)), ([^)]+)\)",
                  test_src)
    if not m:
        raise ValueError("non-standard assertion call")
    atol = lit(m.group(1))
    pre = ast.Module(body=[n for n in tree.body if n is not check[0]], type_ignores=[])
    ns = {}
    exec(compile(pre, "check_preamble", "exec"), ns)
    if "results" in got:
        return ns["assertion"], got["inputs"], got["results"], atol, None
    if "ref_func" not in ns:
        raise ValueError("no results and no ref_func")
    return ns["assertion"], got["inputs"], None, atol, ns["ref_func"]


def mbpp_assertion(out, exp, atol):
    # As EvalPlus: a float output with atol 0 is compared with atol 1e-6
    # (material review m5).
    if isinstance(exp, float):
        assert math.isclose(out, exp, rel_tol=0, abs_tol=atol or 1e-6)
    else:
        assert out == exp


def _answer_channel():
    """Keep a private handle to the real stdout; silence fd 1 and 2."""
    fd = os.dup(1)
    sys.stdout.flush()
    sys.stderr.flush()
    null = os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 1)
    os.dup2(null, 2)
    os.close(null)
    sys.stdout = open(os.devnull, "w")
    sys.stderr = open(os.devnull, "w")
    return os.fdopen(fd, "w")


def main():
    job = json.load(sys.stdin)
    ans = _answer_channel()

    def emit(res):
        ans.write(json.dumps(res) + "\n")
        ans.flush()

    per_input = float(job.get("per_input_secs") or PER_INPUT_SECS)
    sys.setrecursionlimit(10000)
    signal.signal(signal.SIGALRM, _alarm)
    if job["kind"] == "evalplus_check":
        assertion, inputs, expected, atol, ref = parse_evalplus(job["test_src"])
    else:
        inputs = lit(job["inputs_src"])
        atol = lit(str(job.get("atol") or 0))
        expected, assertion = None, mbpp_assertion
        rns = {}
        exec(job["reference"], rns)
        ref = rns[job["entry_point"]]
    res = {"load_error": None, "fail": [], "reasons": {}, "n": 0, "n_inputs": len(inputs),
           "outputs": {}, "expected": {}, "max_secs": 0.0, "per_input_secs": per_input}
    if job.get("list_only"):
        res["inputs_repr"] = [repr(x) for x in inputs]
        emit(res)
        return
    ns = {}
    try:
        signal.setitimer(signal.ITIMER_REAL, per_input)
        exec(compile(job["code"], "solution.py", "exec"), ns)
        signal.setitimer(signal.ITIMER_REAL, 0)
        cand = ns[job["entry_point"]]
    except BaseException as e:  # noqa: B902 - candidate code can raise anything
        signal.setitimer(signal.ITIMER_REAL, 0)
        res["load_error"] = "%s: %s" % (type(e).__name__, str(e)[:200])
        emit(res)
        return
    idx = job.get("indices")
    idx = list(range(len(inputs))) if idx is None else idx
    for i in idx:
        inp = inputs[i]
        exp = ref(*copy.deepcopy(inp)) if ref is not None else expected[i]
        if job.get("want_outputs"):
            res["expected"][str(i)] = repr(exp)
        stage = "run"
        try:
            t0 = time.perf_counter()
            signal.setitimer(signal.ITIMER_REAL, per_input)
            out = cand(*copy.deepcopy(inp))
            signal.setitimer(signal.ITIMER_REAL, 0)
            res["max_secs"] = max(res["max_secs"], time.perf_counter() - t0)
            if job.get("want_outputs"):
                res["outputs"][str(i)] = repr(out)[:300]
            stage = "check"
            assertion(out, exp, atol)
        except Timeout:
            signal.setitimer(signal.ITIMER_REAL, 0)
            res["fail"].append(i)
            res["reasons"][str(i)] = "timeout"
            if job.get("stop_on_timeout"):
                res["n"] += 1
                break
        except BaseException as e:  # noqa: B902
            signal.setitimer(signal.ITIMER_REAL, 0)
            res["fail"].append(i)
            res["reasons"][str(i)] = "wrong" if stage == "check" else "raises %s" % type(e).__name__
            if job.get("want_outputs") and str(i) not in res["outputs"]:
                res["outputs"][str(i)] = "raises %s" % type(e).__name__
        res["n"] += 1
    emit(res)


if __name__ == "__main__":
    main()

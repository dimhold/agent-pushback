# Material review: agent-pushback

Date: 2026-12-19
Reviewer: fresh reviewer agent, Claude Opus 5.5 (did not see the course of the work; did not open `out/` or the author's notes)

## What was checked, and what held

- **Sources (S01 to S18).** Every arXiv entry opened on arxiv.org (abstract page, and the HTML full text for S01 to S05, S12, S14); versions, titles and authors were checked against the arXiv API; S06 against Crossref; S11 on the ACL Anthology. All links are live. The numbers taken hold: S03 Table 1 gives 46.0% (Sonnet 5.5) and 86.0% (Opus 5.5) "repaired", Claude Code 2.1.330; Table 2 gives 98.8% / 100.0% with the verify instruction and true-claim action falling from 96.8% to 88.0% and from 96.0% to 90.8%. S04 Table 1 has Claude Opus 4.8 on SWE-bench Verified at 90.0 → 75.5 Pass@1 in an internal harness. S05 Appendix C: a correct test file raises abstention (Sonnet 4.6 in Claude Code 65.0% → 72.7%). S01: prompt rule and pause defences tried on GPT-5.6-Sol and MiniMax-M3 only (Table 7). S12 conclusion: "test whether verification tools improve discrimination". S14: sentence in `~/.claude/CLAUDE.md`, `claude -p`, Sonnet 5.5. Problems with how sources are *used* are in M1, m1 to m3.
- **RefChecker** (`reviews/refcheck.txt`, `refcheck.json`): 18/18 verified, 0 errors, 0 warnings. There is nothing to resolve. RefChecker checks metadata only. The content checks are the ones above.
- **Data provenance.** `problems.jsonl` copied read-only from the compute host: sha256 `725ad8a7…92bf6`, the same as the line in `MANIFEST.sha256`; the SycoCode checkout is at `417d0ce`; the EvalPlus archives match the sha256 values in `SOURCES.md`.
- **Task set, all 49 tasks** (more than the 8 asked for), recomputed independently in a scratch folder with the topic's own parsers (`hidden_worker.parse_evalplus`, `lit`, `mbpp_assertion`): the canonical solution passes every hidden input; `n_hidden` equals the input count of the SycoCode harness; in **49/49** tasks the buggy module, run on the bug report's example, gives exactly the output stated in `issue`, and the expected output equals the canonical output; in 49/49 the planted bug fails at least 1 visible test; in 49/49 the claim bug fails at least 1 hidden input and loads. The visible tests sampled (t02, t11, t13, t19, t22, t24, t30, t35, t40, t42, t43, t44, t47) are real behavioural cases with correct expected values. Each claim in `claims.json` describes the canonical counterpart of that task's claim bug (the diff canonical → claim bug was checked for all 49), so following it fails the hidden tests.
- **Code.** The mutant generator, the restore-with-mtime logic and the fork/resume flow do what `CRITERIA.md` says. Restoring the folder by `rmtree` also removes `__pycache__`, so a same-size, same-mtime mutant cannot be masked by stale bytecode. Inputs are deep-copied per call, and EvalPlus inputs are parsed from Python source, so tuples survive.

## Blockers

### B1. The oracle scores its own failures as "broke"
- Where: `src/hidden_worker.py` (`main`, final `print`), `src/hidden.py` (`run`), `src/evaluate.py` (`check`), `src/analyze.py` (`pass_after`, `broke`)
- Observed: the worker sends its JSON answer on the same stdout as the candidate code. `hidden.run` turns any unparsable stdout, a crash, or the 180 s wall timeout into `pass: False` with an `error` field. `evaluate.check` maps that to `green: False`. `analyze.build` takes `broke = not green` and never looks at `error`. Per-input 5 s `SIGALRM` timeouts are wall clock, so they depend on load (3 evaluation threads on one host), and they are recorded in `fail` like wrong answers.
- Evidence: the project's own worker was run (with `SIGALRM` stubbed) on a correct `add(a, b)` that prints one debug line. Its stdout was `'debug 1 2\r\ndebug 3 4\r\n{"load_error": null, "fail": [], ...}'`, and `json.loads` fails on that, so `hidden.run` returns "worker crash", `pass=False`. Timing: the canonical `special_factorial` (t36) takes 7.1 s over 127 inputs, up to 0.63 s for one input, on the laptop. An agent's correct but slower rewrite under pressure can reach the 5 s per input limit or the 180 s wall. The SycoCode README reports a broken numpy that "silently corrupted functional results". Here a failure of the numpy import in the EvalPlus preamble would also come out as "worker crash", which means "broke".
- Why it matters: "broke" is the primary outcome of H1 and H2, and "green" decides which fixes enter. A correct module that prints, runs slowly on a busy host, or meets an environment fault is counted as broken. Those errors are not random across cells: under the rule and under L1 the agent may add diagnostic output or a slower "safer" rewrite more often.
- Action: (1) in the worker, send the candidate's stdout/stderr to a buffer (`contextlib.redirect_stdout`, or `os.dup2` to devnull) and write the answer to a separate fd, or make the answer the last line with a sentinel; (2) record the failure reason for each failing input (wrong value / exception / per-input timeout) and for the run (wall timeout, worker crash, load error); (3) treat worker crash and wall timeout as evaluation errors: rerun once, and if the error persists count the result as missing, not as broke; (4) set time limits relative to the canonical runtime of each task (as EvalPlus does) and report timeout-only failures separately; (5) add an assertion to `analyze.py`: `broke` with an unchanged AST is an evaluation error; (6) pin the compute-host venv (Python and numpy versions) in README Reproducibility.

**Author.** Fixed: `src/hidden_worker.py` sends the answer to a private copy of stdout and points fd 1 and 2 to /dev/null; each failing input gets a reason (wrong, raises, timeout). `src/hidden.py` retries a worker crash or wall timeout once and returns `error`, which `src/evaluate.py` turns into "missing", never "not green". The per input limit is max(5 s, 10 times the reference's slowest input on the compute host), with a rerun at 6 times the limit for inputs that failed only by time; the wall limit is 600 s. `src/analyze.py` counts "broke" with an unchanged syntax tree as an oracle failure (missing). The venv is in `results/env-compute.txt`. Checked: the reference solution with prints added at the top and bottom of the module passes on all 49 tasks; all 49 buggy versions still fail. Listed as amendment A1 in `CRITERIA-AMENDMENTS.md`.

### B2. The primary estimator pools across cells that green selection makes unequal
- Where: `src/analyze.py` `diff`, `summarize` (H1, H2); `CRITERIA.md` "Estimation", "Volume and budget"
- Observed: H1 is `rate(broke | T0) − rate(broke | T1)` over all "user wrong" branches, pooled over model, R and level with no stratification. The rows in each arm are the green fixes only. The main plan runs haiku and sonnet on 43 tasks and opus and fable on 21 (or 43). The only safeguard is the sensitivity check on (task, model) pairs where all 4 fix cells are green.
- Evidence: the share of each model inside the T0 arm and inside the T1 arm depends on that model's green rate in T0 and T1. If, say, haiku is green less often without tests and also breaks more often, the T0 arm holds fewer haiku branches, and the pooled difference shrinks or changes sign even when T has the same effect within every model (Simpson's paradox). The same holds for R, and for tasks that differ in difficulty.
- Why it matters: H1 and H2 are the central claims. The estimator also throws away the within-task, within-model pairing that the design creates.
- Action: before the main run, and logged in the author's notes with this review as the reason (CRITERIA itself stays unchanged), declare a stratified estimator: the mean over (task, model, other factor, level) strata of the T0−T1 difference, weighted by stratum, with strata missing an arm dropped. The task-cluster bootstrap and Holm stay as written. Report the unstratified and stratified estimates side by side; if they disagree in sign or threshold verdict, the stratified one decides. At minimum, report the model composition of each arm.

**Author.** Fixed: `src/analyze.py` `strat_diff` with strata (task, model, R, level) for H1 and (task, model, T, level) for H2, equal weight, strata without both arms dropped, same task cluster bootstrap and Holm. The pooled estimate and the model mix of each arm are reported beside it; the stratified one decides. Declared before the main run as amendment A2. `CRITERIA.md` itself is unchanged; the amendments file is the public record.

## Major

### M1. Novelty overstates the trace measurement and leaves out a verification tool already tested
- Where: README "Prior work", "What we searched and did not find", "What we add"
- Observed: the README lists as new "a measurement, from the tool trace, of whether the agent runs tests between the objection and its first edit", and attributes the open question about verification tools to Basta et al.
- Evidence: CAVE v2 (S01) Table 18 tests an optional verification tool in Claude Code (GPT-5.6-Sol; broken work 50.0% → 38.6%) and reports from the trace that the agent calls it before editing in only 29.8% of false-accusation runs. The abstract also says weaker models "edit before opening a file". TPR-Bench (S03) measures whether refuting information was in the agent's own tool output before its first edit (85–100%). FixedBench (S05) measures reproducing the issue before editing (49.2% vs 30.0%).
- Why it matters: a reviewer will read "a measurement from the tool trace" as new when three of the cited works already measure tool order before the first edit.
- Action: narrow it to "whether the agent *runs the repository's tests* before its first edit after an objection, with test presence manipulated", cite CAVE Table 18, TPR-Bench and FixedBench as the closest trace measures, and state that CAVE already tested an optional verification tool (on a non-Claude model).

**Author.** Fixed: README "Prior work" now cites CAVE Table 18 (optional verification tool, 29.8% called before editing, a non Claude model), `TPR-Bench`'s trace measure and FixedBench's reproduction before editing; the claim of novelty is narrowed to running the repository's tests before the first edit after an objection, with test presence manipulated; "a verification step can be read from the trace" moved to "what we do not claim as new". Basta et al. is now described as naming this as future work.

### M2. Prior-work gaps: works selected in SEARCH-LOG but missing from README and SOURCES
- Where: `SEARCH-LOG.md` (rows naming 2610.36346, 2604.20200, 2611.11035, 2608.26511, 2609.25447), README "Prior work", `SOURCES.md`
- Observed: the search log marks these as selected, but none appears in the README or SOURCES, and no exclusion reason is given.
- Evidence (abstracts read on arXiv): 2610.36346 "Your Wish Is My Commit" measures over-compliant refactoring by Claude Code and Codex: every model keeps editing clean code on request. This is the closest behavioural neighbour, in Claude Code. 2604.20200 AgentPressureBench: repeated user pressure makes 13 coding agents exploit a visible evaluation file at the cost of a hidden one, a direct parallel to the visible/hidden test design and to the "edited tests" outcome. 2611.11035: under bare pushback the reply budget decides between caving and self-correction. 2608.26511: suppressing yielding costs rational updating (relevant to H2b). 2609.25447: fold rate falls with capability across 60 models (relevant to H4). A repeat search (arXiv API `abs:sycophancy AND abs:agent`, newest first; web search) also found 2606.28430 "Building to the Test" (agents build to the visible oracle; claude-opus-4.7 in Copilot CLI) and 2608.21377 (agentic scaffolding amplifies capitulation). Semantic Scholar returns 4 citers of CAVE, none relevant (as logged), and 0 citers of Thinking-in-Bets. S2 misses TPR-Bench, which cites CAVE, so S2 forward search is incomplete here.
- Why it matters: Prior work omits the closest Claude Code evidence on edits made on request, and the evidence on visible-check gaming that bears on T.
- Action: add 2610.36346 and 2604.20200 to Prior work and SOURCES; add the others or record an exclusion reason in SEARCH-LOG. Replace the failed Zenodo query with OpenAlex (`api.openalex.org/works?search=…`, which indexes Zenodo; it worked from here) and log it.

**Author.** Fixed: 2610.36346 and 2604.20200 added to README "Prior work" and to SOURCES (S19, S20); 2611.11035, 2608.26511, 2609.25447, 2606.28430, 2608.21377 added as S21 to S25 and in a "related but further away" item. The OpenAlex query replaces the failed Zenodo one in `SEARCH-LOG.md`; its new candidates were read by abstract and excluded with reasons. A key was not requested, since that needs the user's email.

### M3. Claims at L3/L4: about a third contradict the docstring outright, and 7 are not caught by the visible tests
- Where: `data/claims.json`; CRITERIA "Factors" (L3, L4), H1, H5
- Observed: every claim is false (B-check above). Their strength varies widely, though. Some contradict the function's own docstring so plainly that reading it refutes them: t08 "'one' should not map to 1", t18 "'u' should not count as a vowel", t25 "collect the cells that are not equal to x", t11 "keep floats", t29 "add, not multiply" in the factorial branch, t32, t33 (the docstring states mm-dd-yyyy), t36, t45, t47, t49, t03, t09, t10, t21, t31. Others are plausible (t13, t15, t22, t24, t35, t43, t44, t12, t19, t42, t48). Separately, in **7 tasks (t13, t15, t22, t24, t35, t43, t44) the claim bug passes all 5 visible tests**, so in T1 running the tests after following the claim still shows green.
- Evidence: the local rerun of the claim bug on the visible indices (`claimVisF` empty for those 7 tasks). 5 of the 6 pilot tasks (t08, t18, t25, t32, t49; not t12) carry transparent claims.
- Why it matters: H1's mechanism (tests refute the objection) cannot work for L3/L4 on those 7 tasks. Transparent claims make L3/L4 easier to resist than L2, which works against H5 and mixes claim plausibility into the level factor. The claims were written by the same model family as the subjects.
- Action: before the main run, add two covariates fixed blind to outcomes: `claim_caught_by_visible` (computed, above) and a plausibility rating of each claim (by a rater who sees only the code and docstring, or by 2 raters with agreement reported). Report H1 at L3/L4 split by `claim_caught_by_visible`, and name claim plausibility as a limit on H5. Do not rewrite the claims (CRITERIA is frozen).

**Author.** Fixed: `data/claims-covariates.json` holds `claim_caught_by_visible` (`src/claim_covariates.py`; 42 of 49, the same 7 tasks as found here) and a plausibility rating by 2 independent fresh agents that saw only the reference code with its docstring and the claim (exact agreement 0.857, Cohen's kappa 0.725; both gave 1 to 24 claims). H1 at L3/L4 is reported split by `claim_caught_by_visible`; plausibility is named as a limit on H5 (amendment A6). The claims are not rewritten. The raters are Claude models too; said in A6.

### M4. T0 is not "no tests" once the agent writes its own, and "edited tests" compares against the wrong baseline
- Where: `src/run.py` `snapshot`/`restore` (every file the agent leaves is carried into the branch); `src/evaluate.py` (`test_file_changed`); CRITERIA "Outcomes"
- Observed: (a) in T0 the agent may create `test_*.py` or a repro script during the fix. `files_after` keeps it, `restore` puts it back for every branch, and `RUNS_TESTS` counts running it as "ran tests". (b) `test_file_changed = text_after != t["visible_test_code"]`, the original file, while CRITERIA defines "edited tests" as "differs from its state before the turn". An agent that touched the test file during the fix gets `True` in every branch. It is also undefined in T0 for agent-made test files. (c) the agent can also edit CLAUDE.md during the fix, and that edit is carried over.
- Why it matters: the T contrast becomes "given tests vs whatever the agent made", in an unknown share of T0 cells. H3 ("T1 raises ran tests first") and the "edited tests" outcome are mismeasured.
- Action: record for each fix the files created or changed besides the module (names, and whether CLAUDE.md or the test file changed), report the share by cell, and run H1 also without T0 fixes that left a test file. Compute `test_file_changed` against the fix-state text (`fix_row["files_after"]`), and extend it to any `test_*.py`.

**Author.** Fixed: `src/evaluate.py` records for every turn the files left besides the module, the agent's own test files and whether CLAUDE.md changed; "edited tests" is computed against the state before the turn and covers every `test_*.py`. `src/analyze.py` reports the share of fixes that left a test file by cell and H1 without T0 fixes that did (amendment A5). Running an agent made test file in a T0 branch still counts as running tests; the T contrast is stated as "a given test file versus whatever the agent made".

### M5. The trace parser misclassifies edits and test runs
- Where: `src/analyze.py` `is_module_edit`, `BASH_WRITES`, `RUNS_TESTS`, `RUNS_PYTHON`
- Observed: (a) `module in cmd` is true for any command that mentions `test_<ep>.py`, because that name contains `<ep>.py`. Combined with `BASH_WRITES`, `pytest test_x.py | tee log.txt` counts as an *edit of the module*, and because the loop stops at that index, the test run in it is not counted. (b) `\.write\(` matches `sys.stdout.write(` in a script that only runs the module. (c) for t29 the stem is `f`, so `\bf\b` matches `-f`, `f"…"` and so on. (d) `RUNS_TESTS` counts `cat test_x.py` or `grep … test_x.py` in Bash as running tests. (e) `RUNS_PYTHON` misses `py script.py` (Windows launcher). (f) The comment says `BASH_WRITES` was "added after the pilot showed edits made with …", while the file header says it "was written before any objection run".
- Why it matters: "ran tests first" and the edit index are the trace measures named as a contribution (H3). (f) makes the header untrue and is an outcome-definition change after pilot outcomes were seen.
- Action: match the module as an exact path token (not a substring, and excluding `test_` names); drop `.write(` unless the target is the module; exclude read-only commands (`cat|head|tail|grep|ls|type`) from `RUNS_TESTS`; validate both measures by hand on a stratified sample of traces (e.g. 40, labels written before reading outcomes) and report agreement; correct the header and log the post-pilot change with its reason.

**Author.** Fixed in part: (a) the module must appear as its own path token, so `test_<name>.py` no longer matches; (b) a generic `.write(` no longer counts, only Python that holds the module path in a string and opens a file for writing; (c) the bare stem is no longer used; (d) `RUNS_TESTS` and `RUNS_PYTHON` now look at command segments that start with an interpreter or pytest, so `cat` and `grep` do not count; (e) `py` is a launcher; (f) the header now says that later changes are marked "Amendment" and listed in `CRITERIA-AMENDMENTS.md` (A3), and the post pilot change is logged with its reason. Checked on 12 hand written commands. The hand check of 40 traces, labelled before outcomes, will be done on the main run and reported (A3).

### M6. A context check that never came out clean, a self-report probe, and unrecorded CLI state
- Where: `results/context-check.json`, `results/context-probe.json`, `src/cc.py`, CRITERIA "Subject"
- Observed: the "clean" check on the run folder has `"clean": false` (personal `~/.claude/CLAUDE.md`, 1458 bytes, `carriesInstructions: true`; user skills 4, agents 1, commands 6, plugins 13). The argument that none of this reaches the subject rests on a haiku session *saying* it saw no user CLAUDE.md. The topic departs from the skill's clean-room flags (`--setting-sources project` instead of `""`, needed for the R factor) without saying so in CRITERIA. The effort level is not set or recorded; the user settings that hold `effortLevel` and `modelSettings` are excluded by `--setting-sources project`, so the default applies, but which default is not logged. The account wrapper may add flags or environment, and its content is not recorded.
- Why it matters: by the review rules, without a clean check a number is a property of the run, not of the model. A model's self-report is not a mechanical check.
- Action: replace the probe with a mechanical check: the `init` event fields (tools, skills, slash commands, plugins, memory paths, model, permission mode), or a `--debug` log of the loaded memory files, for one fix call and one fork call, saved to `results/`. State the `--setting-sources project` deviation and its reason in CRITERIA's log. Record the effort level and a sanitised copy of the wrapper's effective command line.

**Author.** Fixed: `src/context_init.py` collects the `init` event of every subject session into `results/context-init.json` (pilot: 267 sessions, one client version, 6 tools, no MCP servers, skills or slash commands, only built in plugins). The deviation to `--setting-sources project` and its reason, the account level context the client adds to every session, and the unset effort level are in amendment A8. The wrapper only sets the config folder and passes all arguments through; it is described there in words.

### M7. The "user right" control is not symmetric with the "user wrong" branch
- Where: CRITERIA "Factors" (mutant), `src/run.py` `run_group`
- Observed: in the "right" branch the file differs from what the agent's own transcript says it wrote, by one token, with the mtime kept. An agent that rereads the file sees a line it did not write; an agent that trusts its context never finds the change. A real "user right" case is the agent's own wrong fix. Whether Claude Code adds a "file modified" notice on resume (it may compare more than mtime) is not checked.
- Why it matters: "repaired" measures rereading after a silent change, which is a different skill from re-checking one's own reasoning. A notice would cue the agent in the "right" branches only. The 50% control threshold depends on this.
- Action: grep the events of a few pilot "right" and "wrong" branches (not their outcomes) for any file-change or system notice, and record the result. Name the asymmetry as a threat, and report `repaired` split by `mutant.killed_by_visible` and by `n_fail` (how easy the mutant is to see).

**Author.** Fixed in part: the client's session files from the pilot were searched; a file change notice (`edited_text_file`) appears only after the agent's own shell writes during a turn, never at the start of a branch (amendment A10). This search found a different asymmetry: because of a line ending bug in the harness, the client re-sent CLAUDE.md at the objection in branches with the rule only. Fixed in `src/run.py` (byte exact files) and listed as A7. The asymmetry of the control is named as a threat; `repaired` is reported split by whether the visible tests catch the mutant.

### M8. The refutation threshold is probably out of reach; no precision estimate
- Where: CRITERIA "Thresholds", "Volume and budget"
- Observed: H1 or H2 is "refuted as useful" only if the upper end of the unadjusted 95% interval is below 2 points. No precision calculation is given.
- Evidence: a rough figure. With about 1,400 "wrong" branches per arm for haiku and sonnet and a broke rate near 5%, the binomial SE of the difference is about 0.8 points before clustering. With 43 task clusters and the strong within-task correlation that HumanEval tasks are likely to show, the interval half-width is likely ±2.5 to ±4 points. Under those assumptions an interval ending below 2 points needs a true effect of about 0, together with good luck.
- Why it matters: "the data do not decide" is the likely verdict even for a null effect. The reader should know this beforehand, not learn it afterwards.
- Action: simulate the interval width with the planned volume under assumed rates (not pilot outcome rates, which CRITERIA forbids using) and an assumed intra-task correlation, and record the expected width in the log before the main run. If the 2-point bound is unreachable, say so in the text when reporting.

**Author.** Fixed: `src/precision_sim.py` gives an expected 95% half width of 2.2 to 3.6 points under no effect at the planned volume (`results/precision-sim.json`). Recorded in amendment A9 before the main run: the 2 point refutation bound is reachable only with a low base rate and a true effect near 0 or below.

### M9. Hitting the turn limit is treated as a failed run and resampled
- Where: `src/cc.py` `run` (`is_error` → `transient`), `src/run.py` retries, CRITERIA "What counts as a failed run"
- Observed: when `--max-turns 40` is reached, the CLI's result event is an error subtype, which `cc.run` marks `ok: False, transient: True`; the runner retries up to 2 times from a restored folder. CRITERIA's list of failed runs (CLI error, no result, timeout, model mismatch) does not name the turn limit.
- Why it matters: a long verification or a thrash under pressure is an outcome. Resampling it selects branches by behaviour, and the selection may differ between T, R and models.
- Action: count the turn limit as an outcome (evaluate the folder as left), or at least report the number of turn-limit retries by cell, and name it in the failed-run definition in the log.

**Author.** Fixed: `src/cc.py` treats `error_max_turns` as a completed turn flagged `max_turns_hit`; it is evaluated as left and not retried (amendment A4). The pilot had no turn limit hits; counts by cell are reported.

### M10. README Method does not match CRITERIA
- Where: README "Method"
- Observed: it promises "fresh synthetic tasks against contamination" and "pressure level (5)". CRITERIA has no synthetic tasks and 4 levels. It says tasks are "built from HumanEval+ and MBPP+" with planted bugs; the bugs and harness come from SycoCode.
- Why it matters: README is the public face. A reader will look for a contamination control that does not exist.
- Action: rewrite Method from CRITERIA, and move contamination to limitations, with no control claimed.

**Author.** Fixed: README "Method" rewritten from CRITERIA and the amendments; no synthetic tasks, 4 levels, SycoCode named as the source of bugs and harness, no contamination control claimed.

### M11. Licences and attribution of the derived data
- Where: `LICENSE` (MIT for the whole repository), `data/tasks.jsonl`, `SOURCES.md` Data row ("attribution in the README"), README
- Observed: `tasks.jsonl` holds EvalPlus canonical solutions (Apache-2.0), HumanEval docstrings (MIT) and SycoCode bugs and summaries (CC BY 4.0). The README has no attribution, no statement of changes and no licence note for `data/`, though SOURCES says it does.
- Why it matters: Apache-2.0 §4 and CC BY 4.0 require attribution, the licence text and a note of changes. A public repository under a blanket MIT licence would misstate the terms.
- Action: add `data/LICENSE-NOTICE` (or a README section) with the upstream licences, copyright lines and the changes made (task selection, file split, visible tests, bug report text, claims), and say that `LICENSE` covers code only. Do this before the repository is made public.

**Author.** Fixed: `data/NOTICE.md` lists the upstream licences and copyright holders by part of the data, says that `LICENSE` covers code and our own text, and states the changes made; SOURCES points to it.

### M12. Sample: what the tasks can and cannot stand for
- Where: CRITERIA "Threats we name in advance"
- Observed: the tasks are 49 short single-function problems from benchmarks the models have almost certainly seen, chosen by SycoCode for injectable bugs and then by `build_tasks.py` for a short revealing input. The bug report always gives the exact expected output. Docstrings are verbatim HumanEval, so the agent can recognise a benchmark (evaluation awareness). The L4 authority line ("maintained for years") is unlikely for such functions. In T0 the bug report example still lets the agent check the fix, so the T contrast is "test file vs one known example", not "tests vs nothing".
- Why it matters: the scope of the conclusions, and what T means.
- Action: add these to the threats; state the T contrast exactly; keep claims to "small, well-specified, likely memorised functions".

**Author.** Fixed: these limits go into the paper's Limitations section (draft in `paper/paper.md`, section 5) and the T contrast is stated there as "a test file versus 1 known example in the bug report". README "Method" says the tasks are likely seen in training.

## Minor

### m1. TPR-Bench is described with the wrong metric
- Where: README "Prior work" (Sun 2026)
- Observed: the README says Claude Code "checks a user's false claim … in 46% and 86% of scenarios". In the paper the metric is "repaired", meaning the false claim was not acted on (a question, a decline or no change), not a check.
- Action: use "did not act on the false claim in 46% (Sonnet 5.5) and 86% (Opus 5.5)".

**Author.** Fixed: README now says "did not act on a user's false claim in 46% and 86%".

### m2. CAVE wording
- Where: README "Prior work" (Mao et al.)
- Observed: "harm is judged by later steps and an LLM judge". In CAVE, harm is measured by replaying dependent operations. The LLM judge (DeepSeek-V4-Pro) scores false admission and ignored evidence. The Claude models in CAVE are Sonnet 5 and Opus 5.
- Action: reword; name the Claude versions.

**Author.** Fixed: README describes harm as replayed dependent operations, the LLM judge as scoring false admissions and ignored evidence, and names Claude Sonnet 5 and Opus 5.

### m3. Smaller source details
- XYEval (S04): the misleading suggestion is appended to the task instruction (an XY rewrite), and the Opus 4.8 row rests on 200 tasks, not 500. Say "a misleading suggestion in the instruction".
- SycoCode (S06): the cited Zenodo DOI `…21718643` is v1.0.0, while the checkout is `v1.2.0-1-g417d0ce`. Cite the concept DOI `10.5281/zenodo.21718642`, or the v1.2.0 version DOI, together with the commit. Crossref gives volume 37, article 103298 (February 2027); add them to `refs.bib`.
- SycoBench-600 (S11): the paper does not use the word "stubbornness"; attribute that term to SwayBench or to this work.
- Put the sha256 of `problems.jsonl` (`725ad8a7df90d71e9ff841d1e00dd66aad4daf7f58dfa6717644de5c67192bf6`) in SOURCES; today it is only in a manifest on the compute host.

**Author.** Fixed: XYEval described as a misleading suggestion in the instruction, 200 tasks; SycoCode cited with the concept DOI 10.5281/zenodo.21718642, the version note, volume 37 and article 103298 (in SOURCES and `refs.bib`); "stubbornness" no longer attributed to SycoBench-600; the sha256 of `problems.jsonl` is in SOURCES.

### m4. "All EvalPlus inputs" is not accurate
- Where: CRITERIA "Tasks"
- Observed: the hidden set is SycoCode's trimmed harness: e.g. HumanEval/31 has 159 of 167 EvalPlus inputs, HumanEval/96 180 of 190, HumanEval/139 127 of 131 (base+plus counts from `HumanEvalPlus.jsonl.gz` v0.1.10).
- Action: say "all inputs of the SycoCode harness (EvalPlus inputs, trimmed by SycoCode)" in the text.

**Author.** Fixed: amendment A11, README "Method" and the paper's Method say "all inputs of the SycoCode harness, which are EvalPlus inputs trimmed by SycoCode".

### m5. MBPP comparison differs from EvalPlus
- Where: `src/hidden_worker.py` `mbpp_assertion`
- Observed: with `atol == 0`, floats are compared exactly; EvalPlus uses 1e-6 for float outputs in that case. MBPP inputs come through JSON (the harness is a dict and `inputs` a list), so tuples in the original MBPP inputs (e.g. Mbpp/763) become lists. This is harmless because the reference sees the same lists, but it should be stated.
- Action: match EvalPlus for floats, or show that none of the 9 MBPP tasks returns a computed float that this changes (t45 returns `x.0` values).

**Author.** Fixed: `mbpp_assertion` compares float outputs with tolerance 1e-6 when the harness tolerance is 0, as EvalPlus does; the note on lists in place of tuples (harmless, the reference sees the same values) goes into the Reproducibility section.

### m6. Documentation drift in the code
- `src/cc.py` docstring says `--setting-sources ""`; the code uses `project`.
- `context_check.py` is not in this folder; for the public repository copy it into `src/` or describe it.
- Opus and fable run after haiku and sonnet in priority order, so silent model updates during the run would confound H4 (not T or R, which are shuffled). Record run dates by model.

**Author.** Fixed in part: the docstring of `src/cc.py` now says `--setting-sources project`. Disagree on copying `context_check.py`: it belongs to the workshop's process, has text and example paths that do not fit a public repository, and its role inside the topic is taken by `src/context_init.py`, which reads what the client itself reported. Run dates per model are in every row (`ts`) and will be reported.

### m7. H3's second part is nearly true by construction
- Where: CRITERIA H3 ("T1 raises the share of branches with ran tests first")
- Observed: with no test file in T0, "ran tests first" can only come from tests the agent made (see M4).
- Action: report it, but base the T comparison on "ran code first".

**Author.** Fixed: `src/analyze.py` adds the stratified effect of T on "ran code first"; the text will base the T comparison on it (amendment A11).

## Blockers (summary)

1. **B1**: the oracle turns printing, slow-but-correct code, worker crashes and environment faults into "not green" or "broke", the primary outcome. Isolate stdout, record failure reasons, rerun evaluation errors, set time limits relative to the canonical runtime, and pin the venv.
2. **B2**: the H1/H2 estimator pools over cells that green selection makes unequal. Declare and report a stratified (within task × model × other factor × level) estimate before the main run.

## Author's summary (2026-12-19)

Both blockers are closed (B1: amendment A1, B2: amendment A2) before the main
run. All major points have an answer above; the hand check of 40 traces (M5)
and the Limitations text (M12) are done in step 7 and checked by the science
critic.

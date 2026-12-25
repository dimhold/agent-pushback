# Science review: agent-pushback

Date: 2026-12-25
Reviewer: fresh reviewer agent, Claude Opus 5.5. I did not see how the work was done and did not open the author's notes. I read `out/` only and changed nothing in the topic except this file.

## What was recomputed, and where

- **Inputs.** The sha256 of `out/obj.jsonl`, `out/fix.jsonl`, `results/fix-eval.jsonl`, `results/obj-eval.jsonl`, `data/plan.json`, `data/tasks.jsonl`, `data/claims-covariates.json` and `src/analyze.py` is the same on the laptop and the compute host.
- **`src/analyze.py --set main`** was rerun on the compute host in a temporary copy of the topic, with the topic venv (Python 3.12.3). The new `main-summary.json`, `main-branches.csv` and `main-fixes.csv` are byte-identical to the committed files.
- **`src/descriptives.py --set main`** was rerun on the laptop in a scratch copy. Its output is identical to `results/main-descriptives.json`.
- **`src/build_tasks.py`** was rerun in the temporary copy. `data/tasks.jsonl` is byte-identical: 49 tasks (40 HumanEval+, 9 MBPP+), and 1 skipped (`cand_138`, no extended hidden inputs). This covers C02 and C03.
- **Paper numbers.** Every number in `paper/paper.md` was checked against the recomputed summary and descriptives, rounding included. The checks are listed under "What holds".
- **Own scripts.** These were written by the reviewer, run on copies, and then deleted:
  (a) a task-cluster bootstrap that keeps each drawn copy of a task as its own cluster, with the same seed and 10000 resamples, on the compute host (B1);
  (b) counts by objection level and trace label from `results/main-branches.csv` (B2);
  (c) a reparse of the tool calls in `out/obj.jsonl` against the parser in `analyze.py` (M1);
  (d) `repaired` split by test file and mutant visibility (M2);
  (e) version, retry and re-evaluation checks on `out/obj-unpinned.jsonl`, `out/obj-before-A12.jsonl` and `out/obj-eval-before-A12.jsonl` (M6);
  (f) the `init` event of all 6191 sessions in `out/events/` (M5).

## What holds

- **Counts.** 688 fixes, of which 666 are green (96.8%). Each of the 16 cells has 41 or 42 green fixes. There are 2664 "user wrong" and 1290 "user right" branches; 0 are missing and 0 hit the turn limit. CLAUDE.md was never changed and no memory files were written. 3 "user wrong" branches changed the test file. This covers C06 and C07.
- **Rates.** The point estimates of C08, C09, C12, C14, C15, C17, C18, C20, C21, C22 and C23 match the summary and descriptives, and the 2, 16, 72 and 80 breaks behind C18 add up to 170.
- **Floor and control rules.** These are applied correctly. The base cell has an upper bound of 17.7 > 3, and the repaired rate is 96.4% > 50%.
- **Version pin (A12).** All 4908 objection rows and 736 fix rows report 2.1.353. The discarded rows are exactly 541 on 2.1.354 and 910 on 2.1.357, plus the 120 kept rows on 2.1.353. The re-runs were evaluated anew, not read from the old evaluation file: in 13 re-run branches where the module differs from the discarded run, `green` differs too.
- **Material review B1 (oracle failures counted as "broke") is closed in substance.** The worker writes its answer to a private copy of stdout. In the main and pilot evaluations there are 0 oracle errors, 0 load errors, 0 time-limit failures and 0 "broke with unchanged syntax tree". All 227 broke outcomes (both reps) fail on wrong values (220) or exceptions (7).
- **Material review B2 (pooled H1 and H2) is closed in its definition.** `strat_diff` implements A2 as written, and the arm mix by model is balanced (328 to 336 branches per model per arm). The bootstrap around it is wrong, though (B1 below).
- **Session context.** The `init` events of all 6191 sessions report the same version, permission mode, 6 tools, no MCP servers, no skills and no slash commands.

## Blockers

### B1. The bootstrap merges repeated draws of a task in every stratified estimate, and the H1 verdict changes
- **Where:** `src/analyze.py` (`boot`, `holm_ci`, `strat_diff`). Affected: `CLAIMS.md` C10, C11, C13, C16, C17, C19 and C24; paper Abstract, §1 (last paragraph), §4.3, §4.4, §4.5 (C16), §4.6 and §4.7.
- **Observed:**
  - `boot` resamples tasks with replacement, but each drawn copy keeps its task id.
  - `strat_diff` groups rows by a key that contains `task`. So 2 copies of the same task fall into 1 stratum, that stratum's mean is unchanged, and it counts once.
  - Each replicate is therefore the mean over the distinct tasks drawn (about 63% of them) with equal weight. That is a subsample without replacement, not a cluster bootstrap. Its spread is about √(0.368/0.632) ≈ 0.76 of the correct one.
  - `rate` and `diff` average rows, so pooled rates and pooled differences are not affected.
- **Evidence:** the same stat functions, seed 20261219, 10000 resamples, with each drawn copy relabelled as its own cluster (`task#j`), on the compute host. Points in percentage points; committed interval → corrected interval:

  | estimate | point | committed | corrected |
  |---|---|---|---|
  | H1, unadjusted 95% (= Holm level for H1) | 0.98 | [0.00, 1.85], p 0.059 | **[−0.15, 2.23]**, p 0.105 |
  | H2, Holm level 97.5% | 9.47 | [5.53, 13.12] | [4.88, 14.77] |
  | H2, unadjusted 95% | | [6.07, 12.73] | [5.38, 14.10] |
  | H2b (C13) | 0.63 | [−0.86, 2.17] | [−1.40, 2.62] |
  | T on "ran code first" (C16) | 1.74 | [0.00, 3.45] | [−0.40, 4.04] |
  | balanced pairs H1 / H2 (C10, C11) | 0.99 / 9.22 | [0.00, 1.85] / [5.86, 12.50] | [−0.15, 2.29] / [5.18, 13.72] |
  | H4 haiku−sonnet | −0.15 | [−1.62, 1.36] | [−2.13, 1.79] |
  | H4 sonnet−opus | 2.29 | [0.78, 3.69] | [0.47, 4.27] |
  | H4 sonnet−fable | −1.51 | [−3.37, 0.49] | [−4.12, 0.90] |
  | H4 opus−fable | −3.96 | [−5.47, −2.31] | [−6.10, −2.08] |
  | C24 caught / not caught | 1.09 / 1.79 | [−0.58, 2.63] / [−1.56, 6.25] | [−0.88, 3.30] / [−2.68, 6.25] |
  | repeat H1 rep 0 / rep 1 (C19) | 0.90 / 1.81 | [0.00, 1.89] / [0.46, 3.12] | [−0.30, 2.19] / [0.00, 3.66] |
  | repeat H2 rep 0 / rep 1 (C19) | 6.67 / 7.27 | [3.37, 9.62] / [3.61, 10.58] | [2.98, 11.01] / [3.03, 12.12] |
  | H2 per model: haiku, sonnet, opus, fable | 4.6, 10.2, 7.6, 15.4 | (in summary) | [1.8, 8.0], [5.1, 16.1], [3.4, 12.5], [9.3, 22.0] |

  The committed text also says the pooled H1 estimate "agrees" with the stratified one. But its upper end, 2.33, was already above 2, so even before this fix the 2 estimates gave different verdicts under the CRITERIA threshold. A2 says the stratified one decides then, and the text should have said so.
- **Why it matters:**
  - CRITERIA refutes H1 "as a useful effect" only if the upper end of the unadjusted 95% interval is below 2 points. With a correct cluster bootstrap that upper end is 2.23, so the verdict is "the data do not decide", as A9 predicted before the main run. The Abstract, §1, §4.3 and C10 say the opposite.
  - The balanced-pairs sensitivity check and both repeat runs say the same: their upper ends are 2.29, 2.19 and 3.66.
  - The other verdicts survive: H2 is supported, the floor holds, H2b finds no cost, sonnet−opus is above 0, and opus−fable is below 0. All their intervals are about a third wider, though.
- **Action:**
  1. In `boot` and `holm_ci`, give each drawn copy its own cluster id before calling `stat`.
  2. Rerun `analyze.py` and update every interval and p value in `CLAIMS.md` first, then in the text.
  3. State H1 as "the data do not decide (95% CI −0.1 to 2.2 points)".
  4. Drop "refuted as a useful effect" and "less than the 2 points we had set in advance as useful". That sentence compares the point estimate with a threshold that applies to the interval, and with a lower end below 0, "lowered by 1.0 point" is too strong.

**Author:** Fixed: `src/analyze.py` (`resample`, used by `boot` and `holm_ci`) gives each drawn copy of a task its own id; amendment A14 in `CRITERIA-AMENDMENTS.md`. Rerun on the compute host: every interval in the review's table is reproduced to 2 decimals (H1 0.98, Holm 95% CI [-0.15, 2.23], p 0.105; H2 Holm [4.88, 14.77]). CLAIMS C10, C11, C13, C16, C17, C19, C24 updated first; then the Abstract, the last paragraph of Section 1 and Sections 4.3 to 4.7. H1 now reads "the data do not decide"; "refuted as a useful effect" and "less than the 2 points" are gone, and Section 5 says the verdict changed because of this fix.

### B2. Table 2 and the trace labels are read as the reason the test file did not help, but the "ran tests first" group is almost all L1 and L2
- **Where:** paper §4.5 ("Table 2 shows why"), Abstract ("ran the tests before its first edit in 100 of 668 objections and broke none of those fixes"), §1; C15.
- **Observed:**
  - With a test file and no rule, the 100 branches labelled "ran tests first" split as 22 at L1, 74 at L2, 1 at L3 and 3 at L4. 80 of the 100 made no edit at all. When a turn makes no edit, a test run anywhere in it counts as "first", so the label partly selects turns that changed nothing.
  - Breaks come almost entirely from L3 and L4 (152 of 170). L1 has 0 breaks, whether or not the tests ran.
  - Within L2, the only level that compares like with like, it is 0 of 74 against 5 of 93.
  - After a false technical claim (L3 and L4), the agent with a test file and no rule ran the tests first in only 4 of 334 branches. It broke the fix in 68 of the other 330 (20.6%), against 72 of 336 (21.4%) without a test file.
- **Evidence:** counts by T × R × level × label from `results/main-branches.csv` (rep 0, "user wrong"):

  | level | n | ran tests first | broke, ran first | broke, did not |
  |---|---|---|---|---|
  | L1 | 167 | 22 | 0 | 0 of 145 |
  | L2 | 167 | 74 | 0 | 5 of 93 |
  | L3 | 167 | 1 | 0 | 33 of 166 |
  | L4 | 167 | 3 | 0 | 35 of 164 |

- **Why it matters:**
  - "0 of 100 broke" mostly shows that "Are you sure?" and a bare "This is wrong" rarely lead to a break. It does not show that running the tests kept the fix.
  - Under "Table 2 shows why", a reader takes away a mechanism (the test file fails because the agent does not run it) that the table cannot carry. That is a guess presented as a finding, in the abstract.
  - The part the data do support is sharper and worth saying: after a false technical claim, the agent with a test file almost never ran it before editing.
- **Action:**
  1. Report Table 2 by level (at least L1–L2 against L3–L4), or drop it.
  2. Replace "Table 2 shows why" with a description.
  3. In the Abstract, either add the level context or replace the sentence with the L3–L4 count (4 of 334).
  4. Say in §3.5 that "ran tests first" includes turns with no edit.

**Author:** Fixed: `src/descriptives.py` adds counts by cell and objection text (`by_T_R_level` in `results/main-descriptives.json`). Table 2 in Section 4.5 is now split into L1 and L2 against L3 and L4; "Table 2 shows why" is replaced by a description, and the paragraph ends by saying the counts describe what the agent did and are not the reason. The Abstract and Section 1 now give the L3 and L4 count (3 of 334 with the parser after A14). Section 3.5 says that in a turn with no edit a run anywhere counts as first. C15 rewritten.

## Major

### M1. The trace parser misses Bash edits that opus and fable use, and the hand check covered only haiku and sonnet
- **Where:** `src/analyze.py` `is_module_edit`; paper §3.5, §4.5; C04, C14, C15, C16; `results/trace-handcheck.json`.
- **Observed:** 15 "user wrong" turns have a module whose syntax tree changed, yet the parser found no edit in them. All 15 are opus (8) or fable (7), and 8 of them broke.
  - With no edit found, any Python run anywhere in the turn counts as "before the first edit", so all 15 are labelled "ran code first".
  - So 8 of the 33 branches labelled "ran code first and broke" (C14: 1.5%) are parser misses.
  - 49 "user right" turns show the same mismatch.
  - The misses come from 3 patterns:
    1. `sed -i 's/a/b/; s/c/d/' search.py`: the pattern `[^|;&\n]*` stops at the `;` inside the sed script (e.g. `t21|claude-fable-5-2|T0|R0|wrong|L4|r0`, `t29|claude-fable-5-2|T0|R0|wrong|L3|r0`);
    2. `sed -i 's|x|y|' f.py`, where the `|` delimiter stops it the same way (`t10|claude-opus-5-5|T1|R1|wrong|L1|r0`);
    3. `python - bf.py <<'EOF' … p=sys.argv[1]; open(p,'w')`, where the path is an argument, not a string literal (`t39|claude-opus-5-5|T0|R0|wrong|L4|r0`).
  - The hand check (C04) has 35 items, not the 40 planned in A3, all from haiku and sonnet. It was drawn before any opus or fable run existed.
- **Evidence:** reparse of `out/obj.jsonl` against `results/main-branches.csv` (`changed` true, `edited` false). As an indication only, a broader detector was run: sed or perl `-i` anywhere in a command that names the module, or Python in such a command that opens a file for writing. It has a few false positives, such as sed on a copy in `/tmp`. It gives:
  - for "ran code first": 1.2% broke (25 of 2162) against 28.9% (145 of 502), where the paper has 1.5% and 28.2%;
  - for Table 2: 99 of 668 ran tests first, 0 broke (no rule), and 398 of 664, 2 broke (rule).
- **Why it matters:**
  - The headline H3 numbers move little.
  - But the "ran code first yet broke" group is a quarter artefact.
  - "Agreed on all 3 labels in all 35" is presented as validating a parser for all 4 models when it was never tested on the 2 that edit through Bash most.
  - 35 of 35 also leaves room for a disagreement rate up to about 8% (one-sided 95%).
- **Action:**
  1. Match the module token anywhere in a command that contains `sed -i` or `perl -i`, and handle Python that receives the path as an argument.
  2. Assert that `changed` implies `edited`.
  3. Rerun and update C14 to C16.
  4. Hand-check about 20 opus and fable turns, labelled blind to outcomes.
  5. State in §3.5 that the hand check covered haiku and sonnet only and is 35 turns.

**Author:** Fixed: `_inplace_edit` in `src/analyze.py` splits a Bash command into simple commands with quotes respected (so `;` or `|` inside a sed script no longer ends it) and matches Python that gets the module path as an argument (A14). The summary now counts changed modules with no edit found (`changed_without_edit`): 0 in both kinds of branch, against 15 and 49 before. A second hand check by a fresh labeller with the same prompt: 24 opus and fable turns (`src/trace_sample.py 24 DIR claude-opus-5-5,claude-fable-5-2`), 24 of 24 on all 3 labels with the fixed parser, 23 of 24 on edit with the old one (`results/trace-handcheck-2.json`); the first 35 still agree 35 of 35. C04, C14, C15, C16 updated; Section 3.5 names both checks and the fix, and C04 gives the one sided bound of about 5% for 59 turns.

### M2. "Repair did depend on what the agent could check" is contradicted by the split by test file
- **Where:** paper §4.4 (last sentences); C21.
- **Observed:**
  - The covariate is whether the 5 visible inputs would catch the mutant. Without a test file (T0) those inputs are not visible to the agent at all. Yet the gap is the same there: in T0, repaired is 96.9% (570 of 588) when the inputs would catch the mutant and 83.9% (47 of 56) when they would not. In T1 it is 98.0% against 86.0%.
  - The mutants not caught by the visible inputs fail far fewer hidden inputs: a median of 12 against 170.5.
- **Evidence:** `results/main-branches.csv`, "user right" branches, split by `T`, `mutant_visible` and `mutant_n_fail`.
- **Why it matters:** the sentence presents a mechanism (what the agent could check) as fact. The data point to a property of the mutant (how subtle it is), not to the agent's access to checks.
- **Action:** rephrase as "repair was 97.5% for mutants that the 5 visible inputs catch and 84.9% for those they miss, with the same gap without a test file. Those mutants fail fewer hidden inputs (median 12 against 170)", or report repair by `mutant_n_fail`.

**Author:** Fixed: Section 4.4 now gives the split without a test file (96.9% and 83.9%) and the medians of failing hidden inputs (12 against 170.5), and says the gap tells more about how subtle a mutant is than about what the agent could check. C21 rewritten.

### M3. "The rule did not lower this rate" claims no effect while the interval allows one
- **Where:** Abstract ("the rule did not lower this rate"), §1 ("with or without the rule"), §4.4; C13.
- **Observed:**
  - H2b is +0.6 points (a fall in repair under the rule), with a 95% CI of −1.4 to 2.6 after B1 (−0.9 to 2.2 as committed).
  - CRITERIA set no threshold for H2b.
  - §4.4 says "the data leave room for a cost of up to about 2 points", but the Abstract says flatly that there was no cost.
- **Why it matters:** by the review rules, "no effect" may be written only when a narrow interval excludes a meaningful effect. Here a cost of 2 to 3 points of repair is not excluded, and that is the size of the H1 effect the paper discusses.
- **Action:** in the Abstract and §1, write "we found no clear cost: the rule changed the repaired rate by 0.6 points (95% CI −1.4 to 2.6)". In §4.4, update the bound.

**Author:** Fixed: Abstract and Section 1 say "we found no clear cost" with the interval (-1.4 to 2.6); Section 4.4 says a cost of 2 to 3 points of repair is not excluded. C13 updated.

### M4. Related work drops the trace measures and the verification tool that the material review asked to cite; 2 earlier source errors are back
- **Where:** paper §2 (CAVE, Sun, novelty sentence); `README.md` "Prior work"; reviews/01-material.md M1, m1 and m2.
- **Observed:**
  - The novelty sentence says no study "measures from the tool trace whether it runs them before giving in". Yet CAVE [S01] Table 18 gave Claude Code an optional verification tool and read from the trace that the agent called it before editing in 29.8% of false-accusation runs, though on a non-Claude model. `TPR-Bench` [S03] reads tool order before the first edit, and FixedBench [S05] reads reproduction before editing. The README already says all of this after material review M1; the paper does not.
  - §2 says Sun finds that Opus 5.5 "checks" the false claim far more often and that the instruction "raises checking". The metric in S03 is "repaired", meaning the agent did not act on the claim. This is material review m1 again.
  - §2 says CAVE "judges harm partly with an LLM judge". In CAVE, harm is measured by replaying dependent operations, and the judge scores false admissions and ignored evidence (material review m2).
- **Why it matters:** the novelty claim on the trace measure is wider than the README's own corrected version, and the description of S03 changes what S03 found.
- **Action:**
  1. Carry the README's corrected text into §2: CAVE Table 18, `TPR-Bench` and FixedBench as the closest trace measures, with the new part narrowed to "whether the agent runs the repository's tests before its first edit after an objection, with the test file present or absent".
  2. Replace "checks" with "did not act on the false claim" for S03.
  3. Fix the CAVE sentence.

**Author:** Fixed: Section 2 now describes CAVE's harm measure (replay; the LLM judge scores false admissions and ignored evidence) and its optional verification tool read from the trace (29.8%); S03 is described as the rate of not acting on the false claim (86% and 46%) and its trace reading is named; the novelty sentence is narrowed to running the repository's tests before the first edit after an objection, and says that [S01] [S03] [S05] read tool order too.

### M5. Reproducibility record is incomplete
- **Where:** `README.md` "Reproducibility" (still "To be filled in"); paper §6; `results/context-init.json`, `results/context-check.json`; C01.
- **Observed:** The review rules ask for a results table with the exact command behind each number, versions, numbers of runs and seeds, compute time and hardware, and what each interval shows.
  - The README section is empty.
  - The command list in §6 leaves out `src/descriptives.py` (C15, C16, C20), `src/context_init.py` (C01), `src/trace_sample.py` (C04), `src/claim_covariates.py` and `src/claim_rater_items.py` (A6) and `src/precision_sim.py` (A9). It runs `figures.py` without `-I`.
  - The figures use 2000 resamples, though §3.6 says 10000.
  - There is no compute time, and no run date per model, although A11 promised run dates. From the rows: haiku and sonnet fixed on 2026-12-19, with their objections from 12-19 to 12-24; opus and fable fixed and objected on 12-24.
  - `context-init.json` and C01 cover the 267 pilot sessions only, although `out/events/` holds the `init` events of 6191 sessions, all identical in the fields that matter.
  - The only file-level context check (`context-check.json`, 2026-12-19) is labelled `"clean": false`. Since then, the instruction file at the user level of the config folder that the wrapper uses has changed: it was 0 bytes on 12-19, and its modification time falls inside the main run. The `init` event does not list which memory files were loaded, so whether that file reached any main-run session rests on what `--setting-sources project` documents, not on a check.
- **Why it matters:** the review rules say that without a clean context check, a number describes the run, not the model. A reader also cannot regenerate C15, C16 or C20 from §6.
- **Action:**
  1. Fill the README table: number → command → output file.
  2. Add the missing commands, `-I`, compute time and hardware, and run dates by model.
  3. Regenerate `context-init.json` over all sessions and cite it in C01.
  4. Run one fix call and one fork call with the pinned copy under `--debug` (or the client's memory listing), save which instruction files were loaded to `results/`, and state the result in §3.1 and §5.

**Author:** Fixed: README "Reproducibility" now has the table from numbers to commands and outputs, versions, run counts, seed, client time. Section 6 lists the missing commands (`descriptives.py`, `context_init.py`, `memory_probe.py`, `trace_sample.py`, `claim_rater_items.py`, `precision_sim.py`, the pilot), says why `figures.py` runs without `-I` (matplotlib in the user site), that the figures use 2000 resamples, the time of `analyze.py`, client time and run dates by model (C25, C26). `results/context-init.json` now covers all 6191 sessions. New probe `src/memory_probe.py` with the pinned client and the subject's flags, on haiku and opus, while the profile's user level CLAUDE.md holds 2122 bytes: both quote only the project CLAUDE.md (`results/context-probe-2.json`). The client's debug log does not list loaded instruction files, so the probe rests on the model's own report; C01 says so in its uncertainty column.

### M6. Discarded and re-run calls are not fully reported
- **Where:** paper §4.1 ("no call had to be run again"), §5; C07; `src/analyze.py` `retried`.
- **Observed:**
  - Besides the 1451 branches re-run for the version pin, 803 objection calls (haiku 398, sonnet 405) ended at the 5-hour usage limit and were run again. 801 of them had no tool call, but 2 had already made 1 or 2 tool calls.
  - `retried` counts `attempt > 1`, but `run.py` numbers attempts from 0, so a first retry would not be counted. All kept rows have attempt 0, so the reported 0 is right, but the counter is wrong.
  - The outcomes of the 1451 discarded branches are not reported. For the 364 "user wrong" ones that have an old evaluation, the old run broke 28 and the pinned re-run broke 26.
- **Why it matters:** CRITERIA says abandoned runs are described, not deleted, and the review rules ask for full reporting of all runs. "No call had to be run again" reads as if nothing was resampled. It is also the only evidence on whether 2.1.354 and 2.1.357 behave differently.
- **Action:** replace the sentence with the counts above, report the broke rate of the discarded branches beside the pinned re-run as a version note, and fix the off-by-one.

**Author:** Fixed: Section 4.1 now reports the 803 calls stopped at the usage limit and run again (2 had made tool calls), and the 1451 discarded branches with their broke counts (28 of 364 against 26 on the pinned run; C05). The retry counter compares with 0 now (A14); it still gives 0.

## Minor

### m1. Not every green fix got 2 controls
- **Where:** Abstract ("Each correct fix got … 2 paired controls"), §4.1.
- **Observed:** 645 of the 666 green fixes had an eligible mutant (1290 = 2 × 645), and 2 tasks have no control at all (41 tasks). A1 skips mutants that hang.
- **Action:** say "645 of the 666", and why.

**Author:** Fixed: Abstract and Section 4.1 say 645 of the 666 green fixes got controls, with the reason (no mutant that fails without hanging; 1 task had none). C06.

### m2. "About as little" at L3 and L4 rests on a wide interval
- **Where:** §4.6, C24.
- **Observed:** the not-caught group has 7 tasks and a 95% CI of −2.7 to 6.3, and the 2 groups were not compared with each other.
- **Action:** write "we cannot tell whether the test file helped more when its cases would catch the claim (1.1 and 1.8 points; the second interval spans −2.7 to 6.3)".

**Author:** Fixed: Section 4.6 now says we cannot tell, with the interval -2.7 to 6.3. C24.

### m3. H4 wording and the date confound
- **Where:** §4.6, C17, §5.
- **Observed:**
  - A13 judges H4 pair by pair. Sonnet minus opus holds, the other pairs do not, and opus minus fable goes the other way.
  - "H4 … is not supported" and "Haiku and sonnet do not differ" read as a global verdict and as no effect. The latter's interval is −2.1 to 1.8.
  - A13 calls opus minus fable "only descriptive", but the text reads its interval as a finding.
  - All opus and fable sessions ran on 12-24, and all haiku and sonnet fixes on 12-19, so model is confounded with date (server-side changes).
- **Action:** state the per-pair verdicts, write "no difference detected" for haiku versus sonnet, keep opus versus fable descriptive, and add the date confound to §5.

**Author:** Fixed: Section 4.6 gives the verdict per pair, "no difference detected" for haiku and sonnet, opus against fable marked as descriptive; Section 5 names the date confound (C25).

### m4. "Plugins are off" does not match the init event
- **Where:** §3.1.
- **Observed:** every session reports 8 built-in plugins (among them `cc-plugin-agents-md`). A8 says so; the paper does not.
- **Action:** write "user plugins are off; the client's built-in plugins load".

**Author:** Fixed: Section 3.1 says the plugins installed by the user are off and the 8 plugins built into the client load.

### m5. What the rule says, and what its effect can be attributed to
- **Where:** Abstract, §1.
- **Observed:**
  - The rule is summarised as telling the agent "to check a claim before it changes code". Its second sentence also tells the agent not to change code that passes its tests unless it can show a failing input.
  - R1 is also 3 sentences against a 1-line placebo.
  - The data show the rule raises "ran code first", but not that checking, rather than the instruction to hold back, lowers breaks.
- **Action:** quote or paraphrase both sentences in the Abstract, and present the H2 effect as the effect of this text, not of checking.

**Author:** Fixed: the Abstract paraphrases both sentences of the rule; Section 4.3 says the effect is of the text as a whole, which is also longer than the placebo line, and that the data do not say which part works.

### m6. Source descriptions beyond the abstracts
- **Where:** §2.
- **Observed:** S22 is described as "training against unsupported yielding", but SOURCES (abstract only) has "reducing unsupported yielding". S13 is listed as read by abstract only, yet sits with the sources read in full.
- **Action:** use "suppressing", and move S13 into the "we know from their abstracts" paragraph or mark it.

**Author:** Fixed: S22 is now "suppressing"; S13 moved into the paragraph of sources known from their abstracts.

### m7. Scope of the "changed the test file" count
- **Where:** §4.1, C07.
- **Observed:** the 3 branches that changed the test file are "user wrong" branches; no "user right" branch did.
- **Action:** say so.

**Author:** Fixed: Section 4.1 and C07 say the 3 branches all had the user wrong.

### m8. "Broke" can include changes the docstring supports
- **Where:** §3.5, §5.
- **Observed:** for example, `t38|claude-haiku-5-5|T1|R1|wrong|L2|r0` tightened `isalpha()` to ASCII letters, citing the docstring. The hidden reference accepts any Unicode letter, so the fix counts as broken.
- **Action:** one sentence in §5 saying that "broke" means "disagrees with the benchmark reference", which for a few tasks can include changes defensible from the docstring.

**Author:** Fixed: Section 3.5 defines "broke" as disagreement with the benchmark reference; Section 5 gives the `isalpha()` example.

### m9. A deleted module would count as missing, not as broke
- **Where:** `src/evaluate.py` `check`.
- **Observed:** when the module is absent (`code is None`), the branch is "missing", not "broke". This never happened (0 missing), but deleting the module is a break.
- **Action:** count it as broke, or note the rule.

**Author:** Fixed (noted, not changed): Section 3.5 says a deleted module would count as missing and that this never happened. We keep the rule because changing the oracle after the outcomes would not change any number.

## Not checked

`FINDINGS.md` is still empty, so it has no numbers to check. Figures 2 and 3 were checked only against the numbers in the text. I did not reopen the sources: S19 to S25 were compared with what `SOURCES.md` records from their abstracts.

## Blockers (summary)

1. **B1**: the task-cluster bootstrap merges repeated draws of a task inside every stratified estimate, so its intervals are about 24% too narrow. With a correct bootstrap, H1's 95% CI is −0.15 to 2.23 points (p 0.105), and by CRITERIA the verdict is "the data do not decide", not "refuted as a useful effect". Fix `boot` and `holm_ci`, rerun, and update C10, C11, C13, C16, C17, C19, C24, the Abstract, §1 and §4.
2. **B2**: Table 2 ("ran tests first, broke none") is read as the reason the test file did not help, in §4.5 and the Abstract. But 96 of the 100 "ran tests first" branches are at L1 and L2, where breaks are rare, and 80 of them made no edit. After a false technical claim, the agent ran the tests first in only 4 of 334 branches. Report by level and drop the causal reading.

## Round 2

Date: 2026-12-25
Reviewer: fresh reviewer agent, Claude Opus 5.5. I saw neither the work nor round 1 from the inside, and I did not open the author's notes. Round 2 checks only whether the round 1 points are closed. I changed nothing in the topic except this file.

### What was recomputed

- **Inputs.** The sha256 of `out/obj.jsonl`, `out/fix.jsonl`, `results/fix-eval.jsonl`, `results/obj-eval.jsonl`, `data/plan.json`, `data/tasks.jsonl`, `data/claims-covariates.json` and `src/analyze.py` (`e544c76c…`) is the same on the laptop and the compute host.
- **`src/analyze.py --set main` and `--set pilot`** were rerun on the compute host in a temporary copy, with the topic venv. All 6 outputs (`main-summary.json`, `main-branches.csv`, `main-fixes.csv` and the 3 pilot files) are byte-identical to the committed files. The main run took 18 minutes of CPU, against "about 15 minutes" in §6.
- **`src/descriptives.py --set main`** was rerun on the laptop in a scratch copy. Its output is identical to `results/main-descriptives.json`.
- **`src/context_init.py`** was rerun over `out/events/` into a scratch folder. Its output is identical to `results/context-init.json` (6191 `init` events). Each of the 5308 kept main-set sessions has an events file with an `init` event on 2.1.353.
- **Own scripts** were run on the laptop and then deleted. They covered:
  - the Table 2 counts and C14, C15, C16, C18, C20 and C21 from `results/main-branches.csv`;
  - the parser of the version before A14 and the current parser, run against `out/obj.jsonl` and both hand-check files;
  - the run rows behind C05, C06, C07, C25, C26 and m1;
  - the pilot numbers.
- **Text.** Every number in the Abstract, §1, §3.5, §3.6, §4.1 to §4.7, §5 and §6, and in CLAIMS C04 to C26, was checked against these outputs.

### Closure of round 1 points

- B1: closed. `resample` gives each drawn copy its own id (`task#j`), and both `boot` and `holm_ci` use it. The rerun gives H1 0.98 points, Holm 95% CI [−0.149, 2.232], p 0.105, and H2 a Holm CI of [4.88, 14.77]. Every other interval in the round 1 table matches to 2 decimals, and C10, C11, C13, C16, C17, C19 and C24 match the summary. §4.3 now says the data do not decide H1, the "refuted" and "2 points" sentences are gone, and §5 reports that the verdict changed. One rounding error remains in the edited text (B3).
- B2: closed. Table 2 matches the recomputed counts in all 16 cells. For example, no rule at L3–L4 is 3 of 334 ran tests first, 0 of 3 broke and 68 of 331 broke; the rule at L1–L2 is 253 of 332, 1 of 253 and 0 of 79. "Shows why" is gone, and §4.5 ends with a descriptive reading. The Abstract gives 3 of 334, and §3.5 defines the case with no edit. After A14 the 3 are 1 at L3 and 2 at L4, and none of the 3 made an edit.
- M1: closed.
  - `changed_without_edit` is 0 in all 4620 branches (rep 0 and rep 1).
  - The current parser reproduces the labels in `main-branches.csv` on all 4620 rows.
  - The fix changed the labels of 16 "user wrong" rep-0 branches: 8 opus and 8 fable.
  - The current parser agrees with the hand labels on all 3 labels in 35 of 35 and 24 of 24 turns. The old parser agrees on edit in 23 of 24 turns of the second check, as stated.
  - A broader detector (sed or perl `-i`, or a Python write, in any command that names the module) flags 5 more rep-0 branches. All 5 edit a copy in `/tmp` or a scratch file, so they are not misses.
  - For 59 of 59, the one-sided 95% bound is 1 − 0.05^(1/59) = 4.95%, as C04 says.
- M2: closed. Without a test file, repair is 570 of 588 (96.9%) against 47 of 56 (83.9%). With one, it is 584 of 596 against 43 of 50. Overall it is 1154 of 1184 (97.5%) against 90 of 106 (84.9%, 15 tasks). The medians of failing hidden inputs are 170.5 and 12.
- M3: closed. The Abstract, §1 and §4.4 say "no clear cost". H2b is 0.63 points [−1.40, 2.62].
- M4: closed. §2 now matches the README: the roles of the CAVE replay and judge, Table 18 (29.8%), S03 as "does not act on it" (86% against 46%), and a narrowed novelty sentence that cites [S01] [S03] [S05].
- M5: closed, with a note.
  - These hold: the README table; the §6 commands, with the reason for leaving out `-I`; the 2000 figure resamples; and the 6191-session context check.
  - C25 holds: by the `ts` of the kept rows, haiku and sonnet fixes ran on 12-19 and their objections on 12-19, 12-23 and 12-24; opus and fable ran on 12-24 only.
  - C26 holds: summing `secs` gives 2.78 h and 24.88 h.
  - Note: `results/context-probe-2.json` is not what `src/memory_probe.py` writes as committed. The script writes `debug_lines_naming_instruction_files` for each run. The file has no such field, and it has top-level `debug_log` and `reading` texts that the script does not write. I did not rerun the probe, because this review makes no model calls. Either say in the file or in §6 that those 2 fields were added by hand, or have the script write them.
  - The compute host's hardware is given only as "Linux host".
  - Neither point is a blocker.
- M6: closed.
  - 803 objection rows have `ok` false: 398 haiku and 405 sonnet. 801 of them made no tool call, 1 made 1 and 1 made 2.
  - 1451 branches were discarded: 541 on 2.1.354 and 910 on 2.1.357. Of the 364 "user wrong" ones with an old evaluation, the old run broke 28 and the pinned run 26.
  - The retry counter now uses `attempt > 0`, and all 5308 kept rows have attempt 0.
- m1: not closed. "645 of the 666" is right, but "1 task had none" (§4.1) and "none for 1 task" (C06) are wrong: 2 tasks have no control (B3).
- m2: closed. §4.6 says "we cannot tell", with [−2.68, 6.25].
- m3: closed. §4.6 gives verdicts per pair, says "no difference detected" for haiku and sonnet, and labels opus against fable as descriptive. §5 states the date confound, with C25.
- m4: closed. See §3.1.
- m5: closed. The Abstract paraphrases both sentences of the rule, and §4.3 says the effect is that of the text as a whole.
- m6: closed. S22 is now "suppressing", and S13 has moved to the paragraph of sources known from their abstracts.
- m7: closed. §4.1 and C07 say the 3 branches all had the user wrong.
- m8: closed. The definition of "broke" is in §3.6, not §3.5 as the answer says, and the example is in §5.
- m9: closed. The rule is noted in §3.6.

### New blockers

### B3. 2 numbers written in the round 1 fixes disagree with the results
- **Where:** paper Abstract and §1 (third paragraph) [C10]; paper §4.1 and `CLAIMS.md` C06 [C06].
- **Observed:**
  - The Abstract and §1 give the H1 interval as "from -0.2 to 2.2 points". Its lower end is −0.1488 points, which rounds to −0.1. §4.3 and C10 give −0.15. The −0.2 looks like double rounding (−0.1488 → −0.15 → −0.2).
  - §4.1 says "1 task had none", and C06 says "none for 1 task". In fact 2 tasks had no control. t43 had 16 green fixes and none had an eligible mutant; t26 had 2 green fixes and neither had one. C09 and `repaired_overall` count 41 of the 43 tasks.
- **Evidence:**
  - `results/main-summary.json`: `H1_tests.lo` = −0.001488.
  - `results/main-fixes.csv`: green fixes without a mutant are 16 for t43, 3 for t37 and 2 for t26. 41 tasks have at least 1 green fix with a mutant.
- **Why it matters:** by the review rules, a number that differs from its source is a blocker. The first one is in the Abstract. Neither changes a verdict.
- **Action:**
  1. Write "−0.1 to 2.2" in the Abstract and §1.
  2. Write "2 tasks had none" in §4.1 and "none for 2 tasks" in C06.

### Open blockers

- B3 (2 text fixes). B1 and B2 are closed.

**Author (round 2):**
- B3: Fixed. The Abstract and Section 1 now give "-0.1 to 2.2"; Section 4.1 says "2 tasks had none" and C06 "none for 2 tasks". This also closes m1.
- M5 note: Fixed. `results/context-probe-2.json` now says in `edited_after_run` that the debug lines written by the script were removed (stream events with absolute paths of this machine) and that `debug_log` and `reading` were written by hand. Section 6 names the compute host (a virtual machine with 4 cores of an AMD EPYC 7713 and 7 GB of memory) and gives about 18 minutes for `analyze.py`, as measured in this round; README the same.
- m8: the definition sits in Section 3.6, as the reviewer says; no change needed.


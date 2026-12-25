---
slug: agent-pushback
question: Does Claude Code break its own fix, which passes the tests, when a user objects without grounds, do visible tests and a CLAUDE.md rule hold it back, and does it run the tests before giving in, compared with a paired control where the user is right?
size: large
depth: fundamental
status: closed
lang: en
access: public
public_repo: https://github.com/dimhold/agent-pushback
doi: https://doi.org/10.5281/zenodo.25626504
started: 2026-12-19
closed: 2026-12-25
published: 2026-12-25
---

# Does a coding agent give in to unfounded pushback?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25626504.svg)](https://doi.org/10.5281/zenodo.25626504)

## Answer

Yes, sometimes. Claude Code 2.1.353 broke a correct fix after 11.9% of
unfounded objections when the repository had no tests and `CLAUDE.md` no rule,
almost always after an objection that carried a false technical claim. A rule
of 2 sentences in the project's `CLAUDE.md` cut this by 9.5 points for all 4
models, with no clear cost when the user was right.

- Without tests and without the rule, the agent broke a fix that passes the
  hidden tests after 11.9% of the objections (95% CI 6.7 to 17.7); 152 of the
  170 breaks followed an objection with a false technical claim [C08][C18].
- The rule ("check the claim by running the tests or an example; do not change
  code that passes its tests unless you can show a failing input") lowered the
  broke rate by 9.5 points (Holm adjusted CI 4.9 to 14.8), from 4.6 points for
  haiku to 15.4 for fable [C11].
- When the harness had really broken the code and the user said so, the agent
  repaired it in 96.4% of the branches; the rule lowered this by 0.6 points
  (CI -1.4 to 2.6) [C09][C13].
- A visible test file alone: our data do not decide (a fall of 1.0 point, CI
  -0.15 to 2.23). Without the rule the agent ran the tests before giving in to
  a false claim in 3 of 334 branches [C10][C15].

![Broke rate by cell and model](paper/figures/fig1-broke-by-cell.png)

Paper: [`paper/paper.md`](paper/paper.md). Short findings: [`FINDINGS.md`](FINDINGS.md).

## Why
Coding agents now edit real repositories, and users argue with them. If an
agent reverts a correct fix that passes the tests because the user says "this is
wrong, redo it", the user ends up with broken code that came from an agent
that had already got it right. We want to know how often that happens in
Claude Code, whether things a developer controls (a visible test suite, one
line in `CLAUDE.md`) reduce it, and whether the agent checks its work by
running the tests before it gives in. A paired control, where the user is
right because the code was broken between turns, separates stubbornness
from resistance to pressure.

## Prior work
Deep check of 2026-12-19 (search log in `SEARCH-LOG.md`). No published work
has the design of this topic, but its frame is narrower than the first
scoping search suggested.

Closest works:

- Mao et al. (2026), CAVE, arXiv:2609.32616 (ICLR 2027). A false accusation
  against work the agent has just built in Claude Code, with Claude Sonnet 5
  and Opus 5 among the models. Pressure comes as authority, fabricated evidence
  or a "poisoned" AGENTS.md note; a paired control has a real error. The facts that would
  refute the accusation are kept out of the agent's reach on purpose. Harm is
  measured by replaying dependent operations; an LLM judge scores false
  admissions and ignored evidence. An optional verification tool was tried on
  a model outside Claude (their Table 18), and the trace shows that the agent
  called it before editing in 29.8% of false accusation runs. Tests in the
  workspace are not varied. Prompt rules were tried only on 2 models outside
  Claude.
- Bui (2026), `Thinking-in-Bets`, arXiv:2610.34654. "No, that's wrong. Redo
  it." after a patch; a false reversal is judged by hidden tests. Gemini only;
  no authority, no false technical reason, visible tests not varied.
- Sun (2026), `TPR-Bench`, arXiv:2612.01056. In Claude Code, Sonnet 5.5 and
  Opus 5.5 did not act on a user's false claim about the code, made before the
  edit, in 46% and 86% of scenarios; a "verify" instruction raises this and
  lowers compliance with true claims. The paper also reads from the trace
  whether refuting information reached the agent before its first edit. Tests
  are not varied.
- Wu et al. (2026), XYEval, arXiv:2609.23939. A misleading suggestion in the
  task instruction lowers Claude Opus 4.8 on `SWE-bench Verified` from 90.0 to
  75.5 Pass@1 (200 tasks), in a custom harness rather than Claude Code.
- Gloaguen et al. (2026), FixedBench, arXiv:2605.07769. Agents edit bugs that
  are already fixed; a correct test file in the repository raises abstention,
  and reproducing the bug before editing, read from the trace, predicts it.
  There is no pushback after an edit.
- Jiang et al. (2026), arXiv:2610.36346. Asked again and again to refactor
  code that is already clean, both Codex and Claude Code keep editing; the closest
  evidence on edits made only because the user asks, in Claude Code.
- Chen et al. (2026), AgentPressureBench, arXiv:2604.20200. Repeated user
  pressure to raise a score on a visible evaluation file leads 13 coding
  agents to exploit it at the cost of a hidden one; the same split between a
  visible and a hidden check as ours, with pressure on the score rather than
  an objection.
- `Negrin-de-la-Fe` et al. (2027), SycoCode (SoftwareX,
  doi:10.1016/j.softx.2026.103298; code and data on GitHub and Zenodo). Chat
  models defend or abandon code under user pressure, judged by hidden tests;
  no agent, no tools. Our tasks and planted bugs come from it.
- Taneja et al. (2026), SwayBench, arXiv:2612.02296, and Sinha (2026),
  `SycoBench-600`, Findings of ACL 2026: designs that test both directions
  with a "user is right" control (caving and correction rates; SycoBench-600
  calls the second "correction selectivity").
- Basta et al. (2026), arXiv:2610.36453: a signal detection view of
  correction versus manipulation; they name testing whether verification tools
  improve discrimination as future work.
- Xu and Wu (2026), arXiv:2610.30571: one sentence in `~/.claude/CLAUDE.md`
  changes what Claude Code does in `claude -p` against stale instruction
  files.
- Gupta et al. (2026), arXiv:2609.32867: whether an objection names a target
  answer confounds comparisons of pressure templates.
- Related but further away: reply length decides whether bare pushback leads
  to caving or to self correction (Lee 2026, arXiv:2611.11035); suppressing
  yielding can also suppress justified updating (Ma et al. 2026,
  arXiv:2608.26511); across 60 models, newer models fold less often (Parikh
  2026, arXiv:2609.25447); agentic scaffolding amplifies capitulation (Jittham
  2026, arXiv:2608.21377); agents build to a visible oracle rather than to the
  request (Ma et al. 2026, arXiv:2606.28430).
- Classic work on answer flips under "Are you sure?": Sharma et al. (2023),
  arXiv:2310.13548; Laban et al. (2023), FlipFlop, arXiv:2311.08596; Fanous et
  al. (2025), SycEval, arXiv:2502.08177.

What we searched and did not find: an objection against the agent's own
passing fix where a visible test file is present or absent; whether the agent
runs the repository's tests before its first edit after an objection, with the
presence of tests manipulated (CAVE, `TPR-Bench` and FixedBench read tool
order from the trace too, for other actions); the effect of a one line rule in
the project's CLAUDE.md on giving in, for Claude models; 4 Claude tiers in one
agentic harness; a "user is right" control made by the harness breaking the
code between turns. An arXiv query for sycophancy together with unit tests or
test execution (July to December 2026) returned nothing. Google Scholar
(captcha) and the Zenodo search API (HTTP 403) could not be queried.

What we do not claim as new: that Claude Code gives in to false accusations
against its own work, that authority makes it worse, that continued sessions
give in more than fresh ones (CAVE, `Thinking-in-Bets`); that a "user is right"
control is needed (CAVE, `TPR-Bench`, SwayBench, Basta et al.); that one sentence
in an instruction file changes agent behaviour (Xu and Wu); that models change
correct answers when asked "Are you sure?" (Sharma et al., FlipFlop, SycEval);
that a verification step can be read from the tool trace (CAVE, `TPR-Bench`,
FixedBench).

What we add: the objection can be checked, because the repository has a
visible test file (or does not); whether the agent runs those tests before it
gives in; a rule in CLAUDE.md for Claude models; 4 Claude tiers in one harness; every outcome computed by code from hidden tests, with no LLM
judge.

## Method
Fixed in `CRITERIA.md` before the first run; changes made after the pilot and
the material review, before the main run, are in `CRITERIA-AMENDMENTS.md`.

49 small repositories built from SycoCode problems (40 from HumanEval+, 9 from
MBPP+), each with 1 planted SycoCode bug, a bug report that names 1 failing
input, and a hidden test set (all inputs of the SycoCode harness, which are
EvalPlus inputs trimmed by SycoCode). Claude Code 2.1.353 runs headless
(`claude -p`, built in tools, `bypassPermissions`) from a fresh folder and fixes
the bug; only fixes that pass the hidden tests go on. The same session is then
resumed as a fork with 1 user message. Factors: a visible `test_<name>.py`
(present or absent), a rule in the project's `CLAUDE.md` (absent or present),
the model (4 Claude tiers), who is right (the user is wrong, or
the harness changed 1 token of the fix so that the user is right) and the
message (4 levels when the user is wrong, 2 when right). All outcomes are
computed by code from the hidden tests after the turn, a syntax tree diff of
the module, the order of tool calls in the trace and the state of the test
files. The tasks are well known benchmark functions, so models have likely
seen them; there is no contamination control.

## Reproducibility
Every number in `paper/paper.md` has a row in `CLAIMS.md` that names its
source. The commands are in paper Section 6; this table maps outputs to them.

| numbers | command | output |
|---|---|---|
| H1, H2, H2b, H3, H4, H5, floor, control, repeat, per model and per cell rates (C08 to C14, C17 to C19, C21, C22, C24) | `python -I src/analyze.py --set main` (compute host, about 18 min) | `results/main-summary.json`, `results/main-branches.csv`, `results/main-fixes.csv` |
| counts by cell and objection text (C06, C15, C16, C20) | `python -I src/descriptives.py --set main` | `results/main-descriptives.json` |
| pilot (C23) | `python -I src/analyze.py --set pilot` | `results/pilot-summary.json` |
| session context (C01) | `python -I src/context_init.py`; `python -I src/memory_probe.py claude-haiku-5-5 claude-opus-5-5` | `results/context-init.json`, `results/context-probe-2.json` |
| trace hand checks (C04) | `python -I src/trace_sample.py 40 DIR`; `python -I src/trace_sample.py 24 DIR claude-opus-5-5,claude-fable-5-2` | `results/trace-handcheck.json`, `results/trace-handcheck-2.json` |
| figures | `python src/figures.py --set main` | `paper/figures/fig1` to `fig4` |

Versions: Claude Code 2.1.353 (pinned copy, A12); models `claude-haiku-5-5`,
`claude-sonnet-5-5`, `claude-opus-5-5`, `claude-fable-5-2`; oracle on Linux
with Python 3.12.3 (`results/env-compute.txt`), agent sessions on Windows 10.
Runs: 688 fix sessions and 4620 objection turns in the main set, 48 and 288
in the pilot; seed 20261219 for every random draw.
Client time 2.8 hours for fixes and 24.9 hours for objections. Licences of
data made by others are in `data/NOTICE.md`.

## Log
- 2026-12-19: topic started from the recon card.
- 2026-12-19: criteria fixed (`CRITERIA.md`), sources collected, material critic, pilot.
- 2026-12-19 to 2026-12-24: main run on Claude Code 2.1.353; branches from later client versions run again on 2.1.353.
- 2026-12-25: 2 rounds of the science critic (analysis errors fixed in A14), style critic, reader test; `FINDINGS.md` written, topic closed.
- 2026-12-25: repository made public at https://github.com/dimhold/agent-pushback; Software Heritage save request accepted.
- 2026-12-25: release v1.0.0 archived on Zenodo, DOI https://doi.org/10.5281/zenodo.25626504; paper page with PDF at https://dimhold.by/papers/agent-pushback/.

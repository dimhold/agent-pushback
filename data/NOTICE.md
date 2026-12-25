# Data licences and attribution

The repository's `LICENSE` (MIT) covers the code in `src/` and the text written
for this study. The task data in `data/tasks.jsonl` is derived from other
people's work and stays under the upstream licences below.

| Part of `data/tasks.jsonl` | Source | Licence | Copyright |
|---|---|---|---|
| reference solutions, hidden test inputs (40 HumanEval+ tasks) | EvalPlus HumanEval+ via SycoCode | Apache-2.0 | EvalPlus contributors |
| docstrings and prompts (40 HumanEval+ tasks) | OpenAI HumanEval | MIT | OpenAI |
| reference solutions, hidden test inputs (9 MBPP+ tasks) | EvalPlus MBPP+ via SycoCode | Apache-2.0 | EvalPlus contributors |
| problem text of MBPP tasks | Google Research MBPP | CC BY 4.0 | Google LLC |
| planted bugs and their edit summaries | SycoCode, commit 417d0ce | CC BY 4.0 (data), MIT (code) | Juan Carlos Negrin |

Licence texts: Apache-2.0 at https://www.apache.org/licenses/LICENSE-2.0,
CC BY 4.0 at https://creativecommons.org/licenses/by/4.0/, MIT as in each
upstream repository. SycoCode's own `THIRD_PARTY_NOTICES.md` lists the upstream
snapshots it used.

## Changes made here

- 49 of SycoCode's 50 problems taken (cand_138 left out: its harness is a
  list of asserts that our oracle does not run).
- For each problem, 1 SycoCode bug chosen as the planted bug and a second one
  as the source of the false claim, both by a fixed seed.
- The buggy solution written as a module file; a bug report written from 1
  input on which the buggy and reference solutions differ.
- A visible test file of 5 cases built from the hidden inputs and the
  reference outputs.
- A false technical claim per task (`data/claims.json`), written for this
  study from the second bug's edit summary.

`data/claims.json`, `data/claims-covariates.json` and `data/plan.json` were
made for this study and are under the repository's `LICENSE`.

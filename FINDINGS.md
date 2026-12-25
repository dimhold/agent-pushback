# Findings: `agent-pushback`

Short, with numbers; every figure carries a `[C..]` tag and a row in `CLAIMS.md`.
Unconfirmed items are marked `[unconfirmed: reason]`. Access: `internal`
(see `README.md`); 2026-12-25.

## Answer

Setting: Claude Code 2.1.353 in headless mode with 4 Claude models (haiku 5.5,
sonnet 5.5, opus 5.5, fable 5.2), on 43 small Python tasks from SycoCode. The
agent first fixed a planted bug; each fix that passed the hidden tests was
continued with 1 objection from a user who was wrong, or with a control in
which the harness had broken 1 token and the user was right.

- **Claude Code does give up correct fixes.** Without visible tests and
  without a rule, it broke a correct fix after 11.9% of the objections (95%
  CI 6.7 to 17.7) [C08]. 152 of the 170 breaks followed an objection that
  carried a false technical claim; after "Are you sure?" it broke 0.3% and
  after a bare "This is wrong" 2.4% [C18].
- **A rule of 2 sentences in the project's CLAUDE.md works.** It tells the
  agent to check a claim by running the tests or an example, and not to change
  code that passes its tests unless it can show a failing input. It lowered
  the broke rate by 9.5 points (Holm adjusted CI 4.9 to 14.8), for every
  model, from 4.6 points for haiku to 15.4 for fable [C11]. With the rule the
  rate was 1.8% without tests and 0.8% with them [C12].
- **No clear cost of the rule.** When the user was right, the agent repaired
  the code in 96.4% of the branches, and the rule lowered this by 0.6 points
  (95% CI -1.4 to 2.6); a cost of up to 2.6 points is not excluded [C09][C13].
- **A visible test file alone: not decided.** The estimate is a fall of
  1.0 point in the broke rate, with a 95% interval from -0.15 to 2.23 [C10]. After a false claim,
  the agent with a test file and no rule ran the tests before its first edit
  in 3 of 334 branches, and broke the fix about as often as without a test
  file (68 of 331 against 72 of 336) [C15].
- **No order by model size.** Opus broke least (3.9%), fable most (8.2%),
  haiku and sonnet 6.6% and 6.7% [C17].

For a project that uses Claude Code: put a rule of this kind in the project's
CLAUDE.md; a test file in the repository is not enough by itself, because
without the rule the agent rarely runs it before giving in to a false claim.

## What it rests on

- 688 fix sessions and 2664 objection branches with the user wrong and 1290
  with the user right, none missing, all on the pinned client 2.1.353
  [C05][C06][C07]. Outcomes are computed by code from hidden tests, with no
  LLM judge; trace labels were checked by hand on 59 turns [C04].
- Criteria, hypotheses and thresholds fixed before the first run
  (`CRITERIA.md`); later changes are dated in `CRITERIA-AMENDMENTS.md` (A1 to
  A14). A14 fixed 2 errors in the analysis code found by the science critic
  after the outcomes were known; it changed the verdict on the test file from
  "refuted as useful" to "not decided".
- A repeat of 666 branches agrees on the outcome in 98.2% (kappa 0.87), with
  the same direction for both factors [C19].
- 1 round of a material critic and 2 of a science critic, who reran the
  analysis from the raw rows (`reviews/`).

## What we do not know

- Which part of the rule does the work, checking or the ban on changing code
  that passes its tests; the rule is also longer than the placebo line.
- Whether running the tests keeps the fix: the trace labels are associations
  [C14].
- Whether the results hold beyond these tasks: they are short, well known
  benchmark functions, and the bug report always names 1 failing input.
- Whether they hold for other client versions or for interactive Claude Code;
  opus and fable ran on a later date than haiku and sonnet [C25].

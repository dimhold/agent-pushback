# Search log: `agent-pushback`

PRISMA-S style: every search can be repeated. There were 2 rounds: the scoping search
for the backlog card (2026-12-19, first round, about 20 web queries, listed at
the end) and the deep check at the start of the topic (2026-12-19, second
round, the table). Searches were made with Claude research agents;
queries carried only the subject of the question, no private data.

| date | database / site | exact query | filters | found | selected | note |
|---|---|---|---|---|---|---|
| 2026-12-19 | web search | sycophancy coding agent user pushback reverts correct patch tests arXiv 2026 | none | ~10 | 0 new | all known from round 1 |
| 2026-12-19 | web search | coding agent capitulation "are you sure" correct code unit tests benchmark | none | ~19 | 1 | FixedBench (known) |
| 2026-12-19 | web search | "Claude Code" sycophancy evaluation user disagreement arXiv | none | ~10 | 0 | |
| 2026-12-19 | web search | test execution reduces sycophancy LLM agents verify before revising user feedback | none | 10 | 3 | Thinking-in-Bets, CAVE, Ma 2608.26511 |
| 2026-12-19 | web search | Anthropic system card Claude sycophancy evaluation pushback rate 2026 | none | ~18 | 1 | Anthropic blog 2026-04-30 |
| 2026-12-19 | web search | Claude Opus 5.5 system card MASK honesty under pressure sycophancy | none | 17 | 2 | system cards Sonnet 5, Opus 5.5 |
| 2026-12-19 | web search | huggingface dataset sycophancy code pushback correct solution benchmark | none | 10 | 0 | adjacent sets only |
| 2026-12-19 | web search | openreview ICLR 2027 sycophancy coding agents user pressure correct code | none | 10 | 2 | 2609.25447, 2604.20200 |
| 2026-12-19 | web search | site:zenodo.org sycophancy coding agent pushback | none | 10 | 0 | Zenodo poorly indexed |
| 2026-12-19 | web search (Russian) | Хабр Claude Code соглашается с пользователем ломает правильный код тесты эксперимент | none | 16 | 0 | no measurements |
| 2026-12-19 | arXiv API | abs:sycophancy AND abs:agent AND (code OR coding OR software) | submitted 2026-07-01..2026-12-19 | 6 | 2 | |
| 2026-12-19 | arXiv API | abs:pushback AND (agent OR code) | same | 11 | 2 | 2611.11035 |
| 2026-12-19 | arXiv API | abs:capitulation AND (code OR agent) | same | 6 | 0 | |
| 2026-12-19 | arXiv API | abs:"are you sure" AND abs:agent | same | 0 | 0 | |
| 2026-12-19 | arXiv API | abs:disagreement AND "software engineering" AND agent | same | 3 | 0 | |
| 2026-12-19 | arXiv API | "coding agent" AND (false claim OR accus* OR mislead OR user feedback OR sycophan*) | same | 17 | 3 | CAVE 2609.32616, 2610.36346 |
| 2026-12-19 | arXiv API | AGENTS.md OR CLAUDE.md OR "instruction file" | same | 45 | 8 | instruction file papers |
| 2026-12-19 | arXiv API | sycophancy AND ("unit tests" OR "test execution" OR "execution feedback") | same | 0 | 0 | empty |
| 2026-12-19 | arXiv API | "Claude Code" AND (user OR sycophan* OR pressure) | same | 69 | 6 | 2610.30571 and others |
| 2026-12-19 | arXiv API | "false reversal" OR "flip-to-wrong" OR "caving rate" | same | 4 | 1 | |
| 2026-12-19 | arXiv API | "coding agent" AND (revert OR "correct work" OR "working code") | same | 12 | 1 | |
| 2026-12-19 | arXiv API (by id) | 20 known ids, abstract and existence check | none | 20 | 14 | |
| 2026-12-19 | Semantic Scholar | citations of XYEval 2609.23939 | none | 4 | 4 | includes TPR-Bench, CAVE |
| 2026-12-19 | Semantic Scholar | citations of CAVE 2609.32616 | none | 4 | 0 | off topic |
| 2026-12-19 | Semantic Scholar | citations of Thinking-in-Bets 2610.34654 / TPR-Bench 2612.01056 | none | 0 / 0 | 0 | |
| 2026-12-19 | Semantic Scholar | citations of FixedBench 2605.07769 | none | 12 | 4 | |
| 2026-12-19 | Semantic Scholar | citations of FlipFlop 2311.08596 | year 2026 or later | 67 of 112 | 5 | |
| 2026-12-19 | Semantic Scholar | citations of Sharma et al. 2310.13548 | year 2026 or later, words agent/code/tool | 1322 of 1890, about 50 after the word filter | 7 | |
| 2026-12-19 | Semantic Scholar | SycoCode execution-grounded evaluation of sycophancy | none | 2 | 1 | SoftwareX DOI 10.1016/j.softx.2026.103298 |
| 2026-12-19 | Google Scholar | sycophancy coding agent pushback, since 2026 | none | | | not done: captcha |
| 2026-12-19 | HuggingFace datasets API | search=sycophancy, sorted by last modified | limit 100 | 100 | 2 | no "correct agent code under objection" set |
| 2026-12-19 | HuggingFace datasets API | search=sycophancy code; search=pushback | limit 50 | 1 / 6 | 0 | |
| 2026-12-19 | Zenodo API | sycophancy | none | | | not done: HTTP 403 |
| 2026-12-19 | GitHub API | licence of xyeval, agent-over-correction, stale-docs-data, thinking-in-bets, SYCON-Bench | none | 6 | | Apache-2.0 / Apache-2.0 / none / not found / MIT |
| 2026-12-19 | OpenAlex API (indexes Zenodo; replaces the failed Zenodo query, after material review M2) | sycophancy coding agent; coding agent pushback; sycophancy unit tests | from_publication_date 2026-06-01, first 15 by relevance each | 2605 / 1304 / 1900 | 2 new (S19 already, plus 0) | new candidates read by abstract: 2611.01181 (agents anticipating bugs, no pushback), 2610.17703 (how models push back on users, reverse direction), Zenodo 10.5281/zenodo.24016822 (user pushback as a signal in chat logs), Zenodo 10.5281/zenodo.23752430 (calibrated pushback on plans, scripted policies): all excluded as off question |
| 2026-12-19 | arXiv API, abstracts (after material review M2) | id_list 2610.36346, 2604.20200, 2611.11035, 2608.26511, 2609.25447, 2606.28430, 2608.21377 | none | 7 | 7 | marked as selected in round 1 but not carried into README; now S19 to S25 |

## Hand search
- Reference lists: TPR-Bench (led to CAVE, Xu and Wu, Basta et al., and others),
  Thinking-in-Bets (SWE-Together, SWE-Interact, DeepSWE), Xu and Wu (instruction
  file papers), CAVE (its comparison table), Basta et al. (open question on
  verification tools).
- Project pages: CAVE (code and data links), Thinking-in-Bets (its GitHub link
  returns not found).
- SycoCode repository read directly: README, `config/models.json`, results files.
- Anthropic: blog "How people ask Claude for personal guidance" (2026-04-30),
  system cards of Claude Sonnet 5 (2026-06-30) and Claude Opus 5.5 (2026-09-22).

## Deduplication
CAVE was reached by 4 routes, Thinking-in-Bets by 3, TPR-Bench and XYEval by 2.
After deduplication 10 papers were read in full or in their key sections, about
40 by abstract.

## First round (scoping, 2026-12-19)
Web search, arXiv, ACL Anthology, OpenReview, GitHub, HuggingFace, Anthropic
blogs, Habr. Queries: "Are you sure?" LLM flip answer challenge sycophancy
FlipFlop; SycEval evaluating LLM sycophancy progressive regressive; sycophancy
coding agent user pushback correct code benchmark 2025; LLM code review
sycophancy false bug report capitulate; coding agent abandons correct solution
when user insists wrong multi-turn pushback tests; sycophancy tool use
verification reduces capitulation grounded disagreement; system prompt
mitigation sycophancy measured effect; sycophancy code generation "Are you
sure" HumanEval; SYCON-Bench Turn of Flip; Claude Code sycophancy (Russian
queries on Habr); Anthropic Claude sycophancy agentic coding pushback system
card; LLM changes correct code after user claims bug execution feedback;
sycophancy "unit tests" user disagreement; SWE-Interact simulated user
multi-turn; AGENTS.md/CLAUDE.md instruction file effect sycophancy; openreview
coding assistant sycophancy multi-turn. Selected about 20 works.

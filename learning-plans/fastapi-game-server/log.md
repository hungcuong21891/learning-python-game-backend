# Activity Log: Production FastAPI Game Backend

**Tracker:** ./tracker.md
**Plan:** ./plan.md
**Started:** 2026-04-26

## Format

Each entry is one line:

```
YYYY-MM-DD HH:MM | Day N | <action> | <detail>
```

Schema and full action-type list: see `.claude/skills/teaching-from-scratch/references/log-format.md`.

## Log

<!--
Append-only chronological audit trail. Newest entries at the BOTTOM.
Save the file after every entry. Pair every tracker save with a log append for the same event.
Never edit or delete past entries — to correct a mistake, append a new `correction` entry.

Entries with "(backfilled)" in the detail were reconstructed from tracker state when log.md was added on 2026-04-27. Times before that point are approximate.
-->

- 2026-04-26 00:00 | Day 1 | session-start | plan flow initialized (backfilled)
- 2026-04-26 00:00 | Day 1 | plan-adjusted | restructured plan into per-day files under ./days/ — learner asked for browsable single-day-at-a-time format (backfilled, see tracker Adjustments)
- 2026-04-26 00:00 | Day 1 | day-started | Python Setup and Syntax for the Experienced OOP Dev (backfilled)
- 2026-04-26 00:00 | Day 1 | theory-section-cleared | tooling/venv/pip (backfilled, per Day 1 Notes)
- 2026-04-27 00:00 | Day 1 | plan-adjusted | collapsed per-day theory tasks into ONE umbrella Theory entry — learner feedback that long theory checklists were boring (backfilled, see tracker Adjustments)
- 2026-04-27 22:17 | Day 1 | note | log.md created and seeded from tracker state; future entries will carry real timestamps
- 2026-04-27 22:25 | Day 1 | session-start | continue flow, resume at Theory section "Names vs Variables" (tooling/venv/pip already cleared per Day 1 Notes)
- 2026-04-28 22:48 | Day 1 | session-start | continue flow, resume at Exercise 1 (Theory umbrella task already cleared)
- 2026-04-28 23:02 | Day 1 | exercise-submitted | Exercise 1 — project state inspected: .venv ok, requirements.txt pins pytest==8.3.3 (note: Python 3.13.3 not 3.12 — accepted)
- 2026-04-28 23:02 | Day 1 | exercise-ac-result | Exercise 1 AC1 pass, AC2 pass, AC3 pending learner explanation
- 2026-04-28 23:07 | Day 1 | hint-given | Exercise 1 AC3 — learner answered "what" not "why"; nudged with project-A/project-B version-conflict scenario
- 2026-04-28 23:08 | Day 1 | exercise-ac-result | Exercise 1 AC3 pass — learner identified version conflict and ambiguity over which project owns which version
- 2026-04-28 23:08 | Day 1 | exercise-cleared | Exercise 1 — Project bootstrap (venv + requirements.txt)
- 2026-04-28 23:14 | Day 1 | plan-adjusted | skill rule added: ACs must be project-state verifiable, no theory-recall ACs (Principle 6.5 rule 3); legacy day files in this plan handled lazily — recall ACs skipped at grading time. Files updated: SKILL.md, references/plan-design-guide.md, assets/day-template.md.
- 2026-04-28 23:43 | Day 1 | exercise-submitted | Exercise 2 — temperature.py + test_temperature.py created; pytest -q reports "1 passed"
- 2026-04-28 23:43 | Day 1 | exercise-ac-result | Exercise 2 AC4 pass (type hints); AC1/2/3 partial — three assertions bundled in ONE test function, pytest sees 1 test not 3 (Self-Check expects "3 passed"); learner asked to reason through short-circuit failure mode then split
- 2026-04-28 23:48 | Day 1 | plan-adjusted | skill rule reinforced: NEVER force learner to verbalize/explain/answer during exercise grading. Teacher states flaw + why + requested change in teacher voice; learner produces fixed artifact, no quizzes. SKILL.md step 3 updated.
- 2026-04-28 23:49 | Day 1 | exercise-submitted | Exercise 2 resubmit — three separate test functions, pytest -q reports "3 passed"
- 2026-04-28 23:49 | Day 1 | exercise-cleared | Exercise 2 — temperature_celsius_to_fahrenheit + 3 tests (AC1/2/3/4 all pass)
- 2026-04-28 23:55 | Day 1 | plan-adjusted | skill rule added (Principle 6.6): exercises must produce real engineering artifacts toward the goal; learning-journal write-ups forbidden. SKILL.md, plan-design-guide.md, day-template.md updated.
- 2026-04-28 23:55 | Day 1 | exercise-cleared | Exercise 3 — Names vs C# write-up SKIPPED as legacy write-up violation (Principle 6.6); auto-ticked, no work assigned to learner
- 2026-04-28 23:55 | Day 1 | measurable-goal-verified | Day 1 goal MET via project state — venv + Python 3.13.3 + pytest 8.3.3 + 3 passing tests for temperature_celsius_to_fahrenheit. Theory-recall clause of goal ("explain variable binding") skipped under Principle 6.6.
- 2026-04-28 23:55 | Day 1 | day-completed | Day 1 — Python Setup and Syntax for the Experienced OOP Dev. Current day advanced to 2.
- 2026-04-29 22:30 | Day 2 | session-start | continue flow, resume at Theory section "Functions, args/kwargs, and Defaults" (Notes empty, start from first section)
- 2026-04-29 22:30 | Day 2 | day-started | Functions, Modules, Packages
- 2026-04-29 22:45 | Day 2 | theory-section-cleared | Functions, args/kwargs, and Defaults — learner correctly identified shared-list output and pinned cause to def-time evaluation stored on function object
- 2026-04-29 22:50 | Day 2 | hint-given | Closures comprehension — learner first guessed "10,11,12 / captured at creation"; hinted that capture is by-name and lookup happens at call time
- 2026-04-29 22:52 | Day 2 | theory-section-cleared | First-class Functions and Closures — learner correctly answered 12,12,12 with by-name lookup at call time
- 2026-04-29 22:55 | Day 2 | hint-given | Modules/packages comprehension — learner had mechanism right but botched -m syntax ("python -m gameutil/cli.py"); nudged that -m takes dotted path, no slash, no .py
- 2026-04-29 22:57 | Day 2 | theory-section-cleared | Modules, Packages, __init__.py, and Imports — learner produced correct fix "python -m gameutil.cli"; minor filename slip (said scores.py instead of cli.py for the failing import) noted but underlying mechanism understood
- 2026-04-29 23:55 | Day 2 | note | learner clarifying question — what happens running "python -m gameutil.cli" if no main() defined; answered: top-level code runs, def creates the function object, no magic main lookup
- 2026-04-30 00:00 | Day 2 | theory-section-cleared | __name__ == "__main__" idiom — learner correctly named both side effects of unguarded cli.py imported by pytest: stray "cli loaded" print pollutes collection output, and bare main() call at bottom crashes on sys.argv[1] IndexError, breaking test collection entirely
- 2026-04-30 00:00 | Day 2 | theory-task-cleared | Theory umbrella ticked — all 4 sections cleared
- 2026-04-30 00:15 | Day 2 | exercise-submitted | Exercise 1 — gameutil/{__init__,scores,strings}.py + tests/test_gameutil.py created; pytest -q reports "5 passed" (3 clamp + 1 slugify + 1 leftover temperature)
- 2026-04-30 00:15 | Day 2 | exercise-ac-result | Exercise 1 AC1/AC2/AC3 all pass — absolute imports clean, slugify lowers+hyphenates, smoke "from gameutil.scores import clamp_score; print(clamp_score(150,0,100))" prints 100
- 2026-04-30 00:15 | Day 2 | exercise-cleared | Exercise 1 — Package layout (gameutil with scores + strings)
- 2026-04-30 00:18 | Day 2 | exercise-submitted | Exercise 2 — gameutil/cli.py created with sys.argv[1] read, clamp call, and __name__ guard
- 2026-04-30 00:18 | Day 2 | exercise-ac-result | Exercise 2 AC1 pass ("python -m gameutil.cli 250" → 100); AC2 pass ("import gameutil.cli" prints only sentinel, no main() side effect)
- 2026-04-30 00:18 | Day 2 | exercise-cleared | Exercise 2 — CLI entrypoint with python -m
- 2026-04-30 00:20 | Day 2 | measurable-goal-verified | Day 2 goal MET — 2 modules in package, cross-package relative import, no sys.path hacks (grepped clean), __name__ guard verified on both branches (python -m fires main; import does not)
- 2026-04-30 00:20 | Day 2 | day-completed | Day 2 — Functions, Modules, Packages. Current day advanced to 3.
- 2026-04-30 00:25 | Day 3 | evaluation-rendered | scope=Days 1..2; hint=1.5/day; first-submit-AC=67%; surrenders=0; comp-acc=N/A
- 2026-04-30 10:46 | Day 3 | session-start | continue flow, resume at Theory section "Python Classes vs C# Classes" (Notes empty, start from first section)
- 2026-04-30 10:46 | Day 3 | day-started | Classes, Dataclasses, Type Hints
- 2026-04-30 11:22 | Day 3 | theory-section-cleared | Python Classes vs C# Classes — learner correctly predicted print(100), identified attribute typo creates new attribute silently, and named the C# compile-time check that Python lacks
- 2026-04-30 15:05 | Day 3 | theory-section-cleared | @dataclass and frozen — learner correctly stated both == compare field-wise via synthesized __eq__, and identified that mutable dataclass instances are unhashable so {a1,a2} raises (named one of two error lines; teacher completed the table for b1.x=99 FrozenInstanceError and {b1,b2} working)
- 2026-04-30 15:32 | Day 3 | theory-section-cleared | Type Hints in Depth — learner produced all 5 annotations correctly (str, int, str|None=None, Literal[...], list[str]); added idiomatic =None default on Optional
- 2026-04-30 17:00 | Day 3 | theory-section-cleared | Protocol and Structural Typing — learner correctly identified Formal/Casual satisfy and Broken rejected by mypy due to signature mismatch; on runtime question got outcome right (crash) but named mechanism as "protocol not followed" — teacher clarified Protocol does not exist at runtime, crash comes from actual call signature mismatch (TypeError missing positional arg), Protocol safety lives entirely at type-check time
- 2026-04-30 17:00 | Day 3 | theory-task-cleared | Theory umbrella ticked — all 4 sections cleared
- 2026-04-30 21:39 | Day 3 | exercise-submitted | Exercise 1 — gameutil/models.py + tests/test_models.py created; pytest reports 1 failed (FrozenInstanceError uncaught in assertion)
- 2026-04-30 21:39 | Day 3 | exercise-ac-result | Exercise 1 AC1 fail (test asserts setattr return value instead of using pytest.raises; submitted_at=int instead of datetime), AC2 fail (Player wrongly frozen=True; level_up wrongly @classmethod; no test for increment), AC3 pass (all fields type-hinted)
- 2026-04-30 21:43 | Day 3 | exercise-submitted | Exercise 1 resubmit — Player no longer frozen, pytest.raises wired; pytest reports 1 passed
- 2026-04-30 21:43 | Day 3 | exercise-ac-result | Exercise 1 AC1 pass (immutability test correct; submitted_at=int still suboptimal but not blocking), AC2 still fail (level_up still @classmethod so self=class → AttributeError on self.level; still no level_up test), AC3 pass
- 2026-04-30 21:46 | Day 3 | exercise-submitted | Exercise 1 resubmit 2 — @classmethod removed, submitted_at now datetime.now(); pytest reports 1 passed (level_up test still missing)
- 2026-04-30 21:46 | Day 3 | exercise-submitted | Exercise 1 resubmit 3 — test_player_level_up added; pytest reports 2 passed
- 2026-04-30 21:46 | Day 3 | exercise-ac-result | Exercise 1 AC1/AC2/AC3 all pass
- 2026-04-30 21:46 | Day 3 | exercise-cleared | Exercise 1 — Player and Score dataclasses
- 2026-04-30 22:08 | Day 3 | exercise-submitted | Exercise 2 — gameutil/scoring.py created with Scorer Protocol + KillScorer/TimeScorer + calculate_score; tests/test_scoring.py empty, pytest reports no tests ran
- 2026-04-30 22:08 | Day 3 | exercise-ac-result | Exercise 2 AC1 pass (calculate_score signature uses Scorer), AC2 pass (neither concrete class inherits Scorer), AC3 fail (test file empty)
- 2026-04-30 22:10 | Day 3 | exercise-submitted | Exercise 2 resubmit — test_kill_scorer + test_time_scorer added; pytest reports 2 passed
- 2026-04-30 22:10 | Day 3 | exercise-ac-result | Exercise 2 AC1/AC2/AC3 all pass
- 2026-04-30 22:10 | Day 3 | exercise-cleared | Exercise 2 — Protocol-based scorer
- 2026-04-30 22:10 | Day 3 | measurable-goal-verified | Day 3 goal MET — Player mutable dataclass with level_up, Score frozen dataclass, FrozenInstanceError verified via pytest.raises; 4/4 tests pass; dataclass introspection confirms is_dataclass + frozen=True on Score
- 2026-04-30 22:10 | Day 3 | day-completed | Day 3 — Classes, Dataclasses, Type Hints. Current day advanced to 4.
- 2026-04-30 22:14 | Day 4 | day-started | Iterables, Comprehensions, Exceptions, File I/O
- 2026-04-30 22:41 | Day 4 | theory-section-cleared | Comprehensions and Generator Expressions — learner correctly chose generator expression for sum (no intermediate list); on dict comprehension got shape right (filter + projection) but used attribute access (player.name) on dict data; teacher clarified dict[] vs obj. distinction
- 2026-04-30 23:20 | Day 4 | theory-section-cleared | Iterating with for/enumerate/zip — learner correctly nested enumerate(zip(...)) with tuple unpacking and named strict=True for mismatch enforcement (raises ValueError); missed start=1 for 1-indexed output (off-by-one nit, mechanism solid)

# Evaluate Flow (argument: `evaluate`)

Read-only debrief. NEVER advances `Current day`, ticks tasks, modifies tracker state, or grades the learner-as-person. The output is metric-driven; metrics describe the work product, not the human.

## Step E1 - Locate the Active Tracker

Same as Continue Flow Step C1 (0 active -> apologize and offer `plan`; 1 -> use; 2+ -> ask which). See `continue-flow.md`.

## Step E2 - Determine the Completed-Days Set

Read tracker. Collect every Day `N` where `Status: done`. Call this set `C`. If `|C| == 0`, apologize: "Need at least one completed day to evaluate. Finish Day 1 first." Stop. If `|C| >= 1`, proceed; mention the scope explicitly: "Evaluating Days 1 through `max(C)` (`|C|` days)."

## Step E3 - Parse Tracker and Log

Read both files end-to-end. Extract for each day in `C`:
- From tracker: `Time spent`, `Completed` date, `Struggles`, `Breakthroughs`, `Notes`, the day's `Tasks` checklist (count of exercises, count of theory sections inferable from Notes / day file).
- From log: every entry whose `Day N` matches a day in `C`. Group by action type: `theory-section-cleared`, `theory-task-cleared`, `hint-given`, `exercise-submitted`, `exercise-ac-result`, `exercise-cleared`, `surrender-requested`, `surrender-walkthrough-delivered`, `measurable-goal-verified`, `day-completed`.

Also read top-level tracker `Started` and use today's date for elapsed-calendar-days.

## Step E4 - Compute Metrics

**Pace (speed):**
- `elapsed_calendar_days` = today − `Started` (whole days).
- `days_completed` = `|C|`.
- `pace_ratio` = `days_completed / elapsed_calendar_days` (clamp `elapsed` to `>=1`). Label: `>=1.0` ahead-or-on-pace, `0.7-1.0` slightly behind, `<0.7` behind.
- `avg_minutes_per_day` = average of tracker `Time spent` fields where parseable; else `(day-completed time − day-started time)` from log per day.

**Quality (4 sub-metrics):**
1. **Hint frequency** = total `hint-given` entries across `C` divided by `days_completed`. Label: `<=0.5/day` strong, `0.5-1.5` normal, `>1.5` heavy.
2. **First-submit AC pass rate** — for each exercise in `C`, find its `exercise-submitted` entries; the FIRST one is "first submit". Read its paired `exercise-ac-result` entry, count ACs marked `pass` vs `partial`/`fail`. Aggregate across all exercises: `total_first_submit_passes / total_first_submit_ACs`. Label: `>=80%` strong, `60-80%` normal, `<60%` needs attention.
3. **Surrender rate** = count of `surrender-walkthrough-delivered` / `days_completed`. Label: `0` clean, `>0` flag the surrendered tasks explicitly.
4. **Comprehension-check accuracy** — for each `theory-section-cleared` event, look at the log entries between it and the previous `theory-section-cleared` (or `day-started`). If a `hint-given` appears in that window AND its detail mentions "comprehension" / "theory" / a section name, the section was cleared with a hint (not first-try). Accuracy = `sections_cleared_first_try / total_sections_cleared`. Label: `>=80%` strong, `60-80%` normal, `<60%` needs attention.

**Concept hotspots:** group `hint-given` entries by the concept named in their detail. List the top 3 (or fewer if there are fewer than 3) concepts by hint count.

## Step E5 - Render to Chat

Print, in this order — keep total under ~40 lines:

1. **Header:** `Learner Evaluation: <slug> — Days 1..<max(C)> (<|C|> completed, started <YYYY-MM-DD>)`
2. **Pace block (3 lines):** elapsed calendar days, days completed, avg minutes/day, pace label.
3. **Quality scorecard (table):** 4 rows (Hint frequency / First-submit AC pass rate / Surrender rate / Comprehension accuracy), columns `metric | value | label`.
4. **Concept hotspots:** bullet list, max 3, format `<concept> — N hint(s) on Day(s) X[, Y]`. If zero hints across `C`, say so explicitly.
5. **Surrender register:** if any surrenders, list them as `Day N — <task> (comprehension <pass|partial|fail>)`. Else: "No surrenders."
6. **Recommendation (1-3 sentences):** describe ONE concrete adjustment IF a metric label is `needs attention` or `behind`, OR confirm "no adjustments needed" if all labels are normal/strong. Tie the recommendation to the data (e.g. "Closures cost 1 hint on Day 2; consider re-doing the loop-capture exercise on Day 3 if it surfaces again.").

NEVER print: lecture-tone praise, fluff sentences ("you're doing great"), references to learner files outside the plan, or the raw log lines.

## Step E6 - Log the Evaluation

Append ONE entry to `log.md`:
```
YYYY-MM-DD HH:MM | Day <current_day> | evaluation-rendered | scope=Days 1..<max(C)>; hint=<n>/day; first-submit-AC=<pct>%; surrenders=<n>; comp-acc=<pct>%
```
Do NOT modify the tracker. Do NOT write any other file.

## Step E7 - Continuation Prompt

Ask the learner: "Continue from where you left off (`continue`), or stop here?" Default to stop if no answer.

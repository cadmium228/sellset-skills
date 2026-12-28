# Retention after publication

Use a local table of **absolute audience retention over elapsed playback time** for one published cut and one audience. Keep analytics and reports in private project storage, outside `public/`. Leave the published project intact. For overall metrics and platform-specific limits see `platforms.md`.

## Match the evidence

1. Identify the post, exact export version, platform, viewing surface, reporting period and audience or traffic filter where available. Confirm the timeline belongs to that export, including any trim or inserted intro on the platform. Equal file lengths alone cannot establish this.
2. Check the axis definitions. Select elapsed video position and absolute retention. Relative performance versus other videos, cumulative watch time, daily views and average percentage viewed answer different questions. If only totals are available, discuss those and leave the location of any dip unknown.
3. Work with one series at a time. Select a single audience column or extract the relevant rows to a separate local copy. Keep missing observations missing. With a screenshot, quote only legible values and label approximate readings. Never manufacture a curve from a description.

## Read a local export

From the matching project root, use the skill directory `S` defined in `SKILL.md`. The script uses the Python standard library. It prints JSON by default. For a saved report, choose a new path.

```bash
python -I -X utf8 "$S/scripts/retention.py" curve.csv --timing src/timing.json --version workshop-v03 --out work/retention-v03.json
```

- CSV or TSV with a header. Comma, semicolon and tab are detected from the header. For ambiguous headers, set `--delimiter comma`, `semicolon` or `tab`. For metadata above the header, set `--skip-rows 2` to skip two lines. UTF-8 with or without BOM and UTF-16 with BOM are supported. Use `--encoding cp1251` for older Windows exports when applicable.
- Common Russian and English labels are recognized. Use `--time-column "Позиция"` and `--value-column "Все зрители"` for other headers or to resolve several series. Supply exact header names. Remove footer totals in a working copy. Duplicate, unordered, blank or invalid observations require resolving the source first.
- Time defaults to elapsed seconds, including `MM:SS` and `HH:MM:SS` with optional decimal seconds. Use `--time-unit percent` for 0–100 positions or `--time-unit ratio` for 0–1 positions. A relative axis requires `--timing` or the published `--duration`, in seconds or clock form. If both are supplied, duration is checked within one frame. Mapping uses the exact project length. Omit `--timing` for time-only analysis when the matching markers are unavailable.
- Decimal dots and commas are supported. Quote decimal commas in comma-delimited files. A percent header or percent suffixes identify percentages. The paired fields `elapsedVideoTimeRatio` and `audienceWatchRatio` are ratios. For unlabelled retention numbers, set `--value-unit percent` or `--value-unit ratio` from the metric definition. In auto mode bare values all at or below one require clarification. Larger bare values default to percent with a warning. A loop can raise a ratio above one, so specify its unit. Values over 100% remain intact.

For example, this command reads a localized export without marker mapping when the published clip lasts 12 seconds and positions are percentages.

```bash
python -I -X utf8 "$S/scripts/retention.py" clip.tsv --time-column "Позиция" --time-unit percent --value-column "Все зрители" --value-unit percent --duration 12
```

## Interpret the report

- `version` is the supplied label. Input file names and SHA-256 digests identify the exact data used. The script cannot verify which cut was uploaded. Review the selected columns, units, coverage and warnings first.
- `markers` converts frames at the actual frame rate, including ratios such as `30000/1001`. Events at the same frame share one observation. Only exact matches get a retention value. Otherwise read the actual samples on either side, with null for missing coverage. Do not infer an exact percentage at a cut between samples.
- `largest_drops` ranks declines between adjacent measurements by **percentage points**. `sustained_drops` ranks uninterrupted falls over two or more intervals. One fall may appear in both lists. Never add overlapping losses. `--top 3` is the default per list. `--min-drop 2.5` would restrict both to differences of at least 2.5 points. This is a filter chosen for the task, with no claim of statistical significance.
- Compare intervals of similar duration. Steps longer than twice the median spacing are listed separately in `sampling_gaps` and break runs. A negative `drop_pp` there means the curve rose. With very sparse sampling a large interval may still rank first. No measurement identifies an exact exit instant, viewer count or cause.
- `active_at_start` contains the latest marker group at or before the first sample. `markers_reached` lists events after that sample through the second one, including the right boundary. Locate those names in the matching `src/hook-plan.md`, then inspect the passage and its lead-in in the actual cut. A loss ending at the reveal may belong to the preceding wait. Inspect peaks and replay context in the original curve too.

## Choose one change

Separate **measured change**, **what was actually visible or audible**, and **possible explanation**. Pick the first consequential passage supported by both the curve and the cut. If the file is missing, give the observed interval and one thing to inspect there. If the data show no meaningful loss, say so. Avoid forcing a recut.

Illustrative semicolon CSV for a fictional edit with a demonstration beginning at 4 s and a result at 6 s:

```text
Время;Удержание аудитории (%)
00:02;86,0%
00:03;85,0%
00:04;74,5%
00:05;74,0%
00:06;73,0%
```

The 3–4 s interval loses 10.5 percentage points. Suppose playback shows a second title over the hand just before the demonstration. A testable revision is to remove only that overlay, keeping the shot, timing, narration and result fixed. Compare retention at the first visible action and again at the result. A gain that disappears by the result weakens the case that removing the title helped viewers reach the answer.

Report one hypothesis in that form. If an edit shifts timing, align versions by corresponding events. Check for differences in audience, traffic source and time since publication. Treat comparisons across posts as observational. Record real outcomes in the matching plan only when maintaining that project. Keep critique-only work in the reply.

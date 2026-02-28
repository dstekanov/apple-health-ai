---
description: Monthly Health Review — sync Apple Health data, analyze all categories, generate monthly report
---

# Monthly Health Review

Orchestrates health analysis into one review. Run on the last Friday of each month.
Skill reference: `.windsurf/skills/health-advisor/SKILL.md`

## Pre-requisites

- Apple Health export ZIP placed in `exports/`
- If no fresh ZIP: remind user to export from iPhone → Health → Profile → Export All Health Data → AirDrop

## Step 1: Sync Health Data

// turbo
Run the parser to generate fresh reports:

```bash
python -m healthkit_to_md --days 30
```

Validate output:
- All 6 categories should show records > 0
- All 6 report files should be created in `output/`
- If any category has 0 records — flag to user

## Step 2: Sleep Analysis

Read `output/sleep/<latest>.md` and analyze:
- How many nights 🔴 (<6h)? List dates
- How many nights ✅ (≥7.5h)?
- Average sleep duration
- Bedtime consistency (std dev of bedtime hour)
- Pattern: are bad nights on specific weekdays? Before/after stressful days?
- Correlation with daily notes/journal (check for those dates)

Output a **Sleep** section with findings + 1 recommendation.

## Step 3: Training Analysis

Read `output/workouts/<latest>.md` and analyze:
- Weekly session count vs target (default: 6/week)
- Which weeks missed target? Why? (cross-reference with daily notes)
- Workout type distribution (too much "Other"? Missing strength/cardio balance?)
- Total training volume trend (increasing/stable/decreasing)

Output a **Training** section with findings + 1 recommendation.

## Step 4: Heart & Recovery

Read `output/heart/<latest>.md` and analyze:
- Resting HR trend (7-day moving average direction)
- Resting HR anomalies (spikes > 5bpm above personal baseline)
- HRV trend if available (higher = better recovery)
- Correlation: bad sleep nights → next-day HR spike?

Output a **Heart & Recovery** section with findings.

## Step 5: Activity Overview

Read `output/activity/<latest>.md` and analyze:
- Average steps/day
- Days below 5,000 steps (sedentary flag)
- Weekend vs weekday activity pattern
- Exercise minutes trend

Output an **Activity** section with key numbers.

## Step 6: Body Measurements

Read `output/body/<latest>.md`:
- Weight trend (if data available)
- Any significant changes

Output a **Body** section (may be brief if no data).

## Step 7: Generate Monthly Report

Compile all sections into `output/monthly/YYYY-MM.md`:

```markdown
# Health Review — YYYY-MM

## Sleep
[findings from Step 2]

## Training
[findings from Step 3]

## Heart & Recovery
[findings from Step 4]

## Activity
[findings from Step 5]

## Body
[findings from Step 6]

## Action Items (next month)
1. [most impactful action]
2. [second action]
3. [third action if needed]
```

## Step 8: Daily Summary Line

Generate a one-liner summary:

```bash
python -m healthkit_to_md --summary --days 1
```

## Post-Review

- Ask user if action items look right
- If any action item is a task — it goes into next month's planning, NOT into this file
- If any urgent signal (resting HR spike, consecutive bad sleep, injury) — flag for immediate attention

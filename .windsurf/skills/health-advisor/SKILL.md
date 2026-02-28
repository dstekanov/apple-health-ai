# Health Advisor

A unified skill for any health-related questions outside the monthly review.

## When to activate

When the user asks about health, training, sleep, nutrition, or doctor visits — for themselves or family members.

## Data Sources

| Category | Path |
|----------|------|
| Apple Health reports | `output/` (sleep, workouts, heart, activity, respiratory, body) |
| Health vault (events) | `health-vault/events/` |
| Health vault (records) | `health-vault/records/` |
| Training log | `health-vault/training-log.md` |
| Monthly reviews | `output/monthly/` |
| Daily notes | User's daily journal / execution files |

## Rules (always-on)

### Apple Watch workout classification

All workouts must be recorded with the correct type on the watch:

| Activity | What to select |
|----------|---------------|
| Strength / gym | Strength Training |
| Treadmill run | Indoor Run |
| Outdoor run | Outdoor Run |
| Walking | Indoor Walk / Outdoor Walk |

If the report shows "Other" — remind the user to pick the right type.

### Sleep protection rule

After a day with ≥4h of meetings or major cognitive output:
- Screen-off at 21:00
- Skip evening low-energy tasks
- Rationale: bad sleep nights consistently follow cognitive overload days; HRV takes ~3 days to recover

### Training cadence
- Default target: 6 sessions/week (3x strength + 3x cardio)
- Customize per user's goals

### Preventive care cadence
- Dentist: every 6 months
- Annual checkup: once a year
- Track last visit dates in `health-vault/records/`

## How to analyze

```
1. CLARIFY: Who? What's the goal?
2. READ: Relevant reports + health-vault + daily notes
3. ANALYZE: Patterns, trends, correlations with schedule/energy
4. RECOMMEND: 1 concrete action (not a list of 10)
```

### Sleep
- 🔴 < 6h — lighter day mandatory
- ⚠️ 6–7.5h — watch energy
- ✅ ≥ 7.5h — good
- Deep sleep < 0.5h — investigate wind-down routine / screen time
- Cross-reference 🔴 nights with daily schedule for root cause

### Training
- Check classified type distribution (strength vs cardio vs "Other")
- Weekly session count vs target
- Gaps > 3 days without training — flag
- Cross-reference with sleep/energy

### Heart & Recovery
- Establish a personal resting HR baseline from first month of data
- Spike > 5 bpm above baseline — flag, check sleep/stress
- HRV dip for 3+ days — recovery needed
- Correlation: bad sleep → HR spike next day

### Activity
- Avg steps target: ≥8,000/day
- < 5,000 = sedentary flag
- Cross-reference low-step days with meeting load

## When to flag

- 🔴 sleep 2+ nights in a row → flag for energy adjustment
- 0 workouts in a week → check in
- Pain > 5/10 or worsening → rest + consider doctor
- Resting HR trend rising 3+ days → recovery needed
- Missed annual checkup > 12 months
- Missed dental visit > 6 months
- Red flags (chest pain, sudden changes) → "See a doctor immediately"

## Forbidden

- Do NOT diagnose
- Do NOT recommend medication without a doctor
- Do NOT push through pain/fatigue
- Do NOT ignore injury signals
- Do NOT moralize about food/weight

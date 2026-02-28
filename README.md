# healthkit-to-md

Turn your Apple Health export into AI-readable markdown reports. No dependencies — pure Python 3.10+ stdlib.

Built to feed health data into AI coding assistants (Windsurf, Cursor, Copilot) so they can analyze your sleep, training, heart rate, and activity — and give you actionable recommendations.

## Why

Health apps show charts. You look at them once and forget.

This tool converts your Apple Health data into **plain markdown** — tables and stats that any AI can read, cross-reference with your notes/calendar, and reason about.

## Quick Start

```bash
# 1. Export from iPhone:
#    Health app → Profile → Export All Health Data → AirDrop to Mac

# 2. Place ZIP in exports/
cp ~/Downloads/export.zip exports/

# 3. Run
python -m healthkit_to_md

# Reports appear in output/
```

## CLI

```bash
# All categories, last 30 days (default)
python -m healthkit_to_md

# Sleep only, last 7 days
python -m healthkit_to_md --category sleep --days 7

# One-liner summary for yesterday
python -m healthkit_to_md --summary --days 1

# Custom export path
python -m healthkit_to_md --zip ~/Downloads/export.zip

# Custom output directory
python -m healthkit_to_md --output ./reports
```

## Categories

| Category | What it tracks |
|----------|---------------|
| `sleep` | Phases (Deep/REM/Core), duration, bedtime/wake, quality flags (✅ ⚠️ 🔴) |
| `workouts` | Sessions by type, duration, weekly breakdown |
| `heart` | HR avg/min/max, resting HR, HRV |
| `activity` | Steps, distance, flights climbed, exercise minutes |
| `respiratory` | Breathing rate trends |
| `body` | Weight, height |

## Example Output

### Sleep Report

```
| Date | Total | Deep | REM | Core | Bedtime | Wake | Status |
|------|-------|------|-----|------|---------|------|--------|
| 2026-02-26 | 7.8h | 1.2h | 1.5h | 5.1h | 22:30 | 06:15 | ✅ |
| 2026-02-25 | 5.4h | 0.3h | 0.8h | 4.3h | 23:45 | 05:10 | 🔴 |
```

### Daily Summary (one-liner)

```
📋 2026-02-26: Sleep: 7.8h (Deep 1.2h, REM 1.5h) | HR rest: 56 | Steps: 8,432 | Workout: Strength 45min
```

## How It Works

```
Apple Watch → iPhone → Export ZIP
                          ↓
                   Streaming XML parser (memory-efficient)
                          ↓
                   Category analyzers (sleep, heart, workouts...)
                          ↓
                   Markdown reports → feed to your AI assistant
```

The parser uses `iterparse` with `elem.clear()` to stream records without loading the full XML into memory. Works with exports of any size.

## Using With AI Assistants

The generated markdown reports are designed to be read by AI assistants. You can:

1. **Point your AI at the output directory** and ask it to analyze trends
2. **Create a workflow** — a step-by-step instruction file for monthly reviews
3. **Create a skill** — rules and thresholds that make the AI a personalized health consultant

See the [companion article](https://medium.com/@dstekanov.tech) for a detailed walkthrough.

## Project Structure

```
healthkit-to-md/
├── healthkit_to_md/
│   ├── cli.py             # CLI entrypoint
│   ├── parser.py          # Streaming XML parser
│   ├── analyzers/         # Per-category analysis
│   │   ├── sleep.py
│   │   ├── workouts.py
│   │   ├── heart.py
│   │   ├── activity.py
│   │   ├── respiratory.py
│   │   └── body.py
│   └── reporters/
│       └── markdown.py    # Markdown report generators
├── exports/               # Place your Apple Health ZIPs here
├── output/                # Generated reports (git-ignored)
├── pyproject.toml
└── LICENSE
```

## Install (optional)

```bash
pip install -e .
healthkit-to-md --days 7
```

## Requirements

- Python 3.10+
- No external dependencies

## License

MIT

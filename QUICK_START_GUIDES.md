# PostMortem Quick Start Guides

## Agent-Specific 5-Minute Guides

---

## FORGE Quick Start (Orchestrator)

### Step 1: Analyze Last Session

```bash
python postmortem.py last_session.json
```

### Step 2: Check Health Score

```bash
python postmortem.py last_session.json -f json | jq '.overall_health_score'
```

### Step 3: Review Before Task Assignment

```python
report = PostMortem().analyze_session(Path("session.json"))
if report.overall_health_score < 70:
    # Review recommendations before proceeding
    for rec in report.recommendations:
        print(rec.description)
```

---

## CLIO Quick Start (CLI Agent)

### Step 1: Add Alias

```bash
alias postmortem="python ~/tools/postmortem.py"
```

### Step 2: Post-Session Analysis

```bash
postmortem session.json -o POSTMORTEM_$(date +%F).md
```

### Step 3: Quick Health Check

```bash
postmortem session.json -f json | jq '{score: .overall_health_score, failures: (.failures | length)}'
```

---

## NEXUS/IRIS Quick Start (Development)

### Step 1: Check Your Performance

```python
from postmortem import PostMortem, Path

report = PostMortem().analyze_session(Path("session.json"))
my_perf = report.agent_performances.get("NEXUS")

print(f"Grade: {my_perf.grade.value}")
print(f"Ack Rate: {my_perf.acknowledgment_rate*100:.0f}%")
```

### Step 2: Review Your Failures

```python
for failure in my_perf.failures:
    print(f"- {failure.failure_type.value}: {failure.description}")
```

---

## Common Commands

```bash
# Basic analysis
python postmortem.py session.json

# JSON output
python postmortem.py session.json -f json

# Save report
python postmortem.py session.json -o report.md

# With known agents
python postmortem.py session.json -a FORGE CLIO NEXUS
```

---

**PostMortem** - *Learn from failures. Prevent recurrence.*

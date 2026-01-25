# PostMortem Integration Plan

## Team Brain Agent Integration Strategy

---

## Integration Goals

1. **Systematic Learning**: Extract patterns from every session
2. **Accountability**: Grade agent performance consistently
3. **Prevention**: Generate actionable recommendations
4. **Memory**: Store learnings in Memory Core

---

## 3-Layer Defense System Integration

PostMortem completes the 3-Layer Defense System designed by CLIO:

| Layer | Tool | Integration Point |
|-------|------|-------------------|
| Layer 1 | MentionGuard | PostMortem analyzes mention acknowledgment rates |
| Layer 2 | LiveAudit | PostMortem reviews real-time detection effectiveness |
| Layer 3 | **PostMortem** | Generates learnings and recommendations |

---

## Agent-Specific Integrations

### FORGE (Orchestrator)

**Use Case:** Review session health before assigning next tasks

```python
from postmortem import PostMortem, Path

# Before new task assignment
report = PostMortem().analyze_session(Path("last_session.json"))

if report.overall_health_score < 70:
    print("Review previous session before proceeding")
    for rec in report.recommendations[:3]:
        print(f"- {rec.description}")
```

---

### CLIO (CLI Agent)

**Use Case:** Post-session analysis automation

```bash
# Add to session-end script
python postmortem.py "$SESSION_LOG" -o "$MEMORY_CORE/POSTMORTEM_$(date +%F).md"
```

---

### NEXUS/IRIS (Development Agents)

**Use Case:** Self-performance review

```python
# Check my own performance
report = analyzer.analyze_session(Path("session.json"))
my_perf = report.agent_performances.get("NEXUS")

if my_perf:
    print(f"My grade: {my_perf.grade.value}")
    print(f"My ack rate: {my_perf.acknowledgment_rate*100:.0f}%")
```

---

## Tool Interoperability

### Combines with MentionGuard (Layer 1)

```python
# PostMortem validates MentionGuard effectiveness
mention_failures = [
    f for f in report.failures 
    if f.failure_type == FailureType.MISSED_MENTION
]

if mention_failures:
    print("MentionGuard may need configuration review")
```

### Combines with LiveAudit (Layer 2)

```python
# Compare real-time detection vs post-mortem findings
# LiveAudit should catch what PostMortem finds
```

### Combines with SynapseLink

```python
from synapselink import quick_send

# Alert on low health
if report.overall_health_score < 70:
    quick_send(
        "FORGE,CLIO",
        f"Session Health Alert: {report.session_id}",
        f"Score: {report.overall_health_score:.1f}/100"
    )
```

---

## Deployment Scenarios

### Post-Session Automation

```bash
#!/bin/bash
# post-session.sh

SESSION_LOG="$1"
MEMORY_CORE="D:/BEACON_HQ/MEMORY_CORE_V2/06_SESSION_ANALYSIS"

# Generate report
python postmortem.py "$SESSION_LOG" -o "$MEMORY_CORE/POSTMORTEM_$(date +%F).md"

# Check health
SCORE=$(python postmortem.py "$SESSION_LOG" -f json | jq '.overall_health_score')
if (( $(echo "$SCORE < 70" | bc -l) )); then
    echo "[!] Low session health: $SCORE"
fi
```

### CI/CD Integration

```yaml
- name: Post-Mortem
  run: |
    python postmortem.py session.json -f json -o report.json
    
- name: Upload to Memory Core
  run: |
    cp report.json $MEMORY_CORE/
```

---

## Implementation Checklist

- [ ] Deploy PostMortem to shared tools location
- [ ] Add to session-end automation scripts
- [ ] Configure Synapse alerts for low health
- [ ] Create Memory Core directory for reports
- [ ] Train agents on self-performance review

---

**PostMortem** - *Learn from failures. Prevent recurrence.*

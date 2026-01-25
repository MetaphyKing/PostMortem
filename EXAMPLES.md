# PostMortem Examples

## Comprehensive Usage Examples

---

## Example 1: Basic Session Analysis

```bash
python postmortem.py session.json
```

**Output:**
```markdown
# Post-Mortem Report: session

**Session Duration:** 32.5 minutes
**Total Messages:** 78
**Total Agents:** 5
**Overall Health Score:** 85.2/100

## Summary
Session analysis complete. 3 failure(s) detected.
Agent grades: 3 A, 1 B, 1 C
```

---

## Example 2: JSON Export for Automation

```bash
python postmortem.py session.json --format json -o report.json
```

**Output (report.json):**
```json
{
  "session_id": "session",
  "overall_health_score": 85.2,
  "failures": [
    {
      "failure_type": "missed_mention",
      "agent": "NEXUS",
      "severity": "high"
    }
  ],
  "agent_performances": {
    "FORGE": {"grade": "A", "acknowledgment_rate": 100}
  }
}
```

---

## Example 3: Analyze with Known Agents

```bash
python postmortem.py log.json --agents FORGE CLIO NEXUS GROK BOLT
```

This ensures all specified agents are tracked even if they don't appear in the log.

---

## Example 4: Python API - Full Workflow

```python
from pathlib import Path
from postmortem import PostMortem

# Initialize
analyzer = PostMortem(known_agents=["FORGE", "CLIO", "NEXUS"])

# Analyze
report = analyzer.analyze_session(Path("session.json"))

# Check overall health
print(f"Health Score: {report.overall_health_score:.1f}/100")

# Review failures
for failure in report.failures:
    print(f"- {failure.failure_type.value}: {failure.agent}")
    print(f"  Fix: {failure.suggested_fix}")

# Check agent grades
for agent, perf in report.agent_performances.items():
    print(f"{agent}: Grade {perf.grade.value}")
```

---

## Example 5: Performance Threshold Check

```python
def check_session_health(log_path: str, threshold: float = 70.0) -> bool:
    """Check if session health meets threshold."""
    analyzer = PostMortem()
    report = analyzer.analyze_session(Path(log_path))
    
    if report.overall_health_score < threshold:
        print(f"[!] Health {report.overall_health_score:.1f} below {threshold}")
        return False
    
    print(f"[OK] Health {report.overall_health_score:.1f} meets threshold")
    return True

# Usage
if not check_session_health("session.json"):
    print("Review required before next session!")
```

---

## Example 6: Extract Low-Performing Agents

```python
from postmortem import PostMortem, PerformanceGrade, Path

analyzer = PostMortem()
report = analyzer.analyze_session(Path("session.json"))

low_performers = [
    (agent, perf)
    for agent, perf in report.agent_performances.items()
    if perf.grade in [PerformanceGrade.NEEDS_IMPROVEMENT, PerformanceGrade.POOR]
]

if low_performers:
    print("Agents needing improvement:")
    for agent, perf in low_performers:
        print(f"  - {agent}: Grade {perf.grade.value}")
        print(f"    Ack Rate: {perf.acknowledgment_rate*100:.0f}%")
        print(f"    Failures: {len(perf.failures)}")
```

---

## Example 7: Generate Recommendations Report

```python
def generate_recommendations_report(log_path: str) -> str:
    """Generate focused recommendations report."""
    analyzer = PostMortem()
    report = analyzer.analyze_session(Path(log_path))
    
    lines = ["# Session Recommendations\n"]
    
    for rec in report.recommendations:
        lines.append(f"## Priority {rec.priority}")
        lines.append(f"**{rec.category}**: {rec.description}")
        if rec.tool_suggestion:
            lines.append(f"- Tool: {rec.tool_suggestion}")
        if rec.protocol_change:
            lines.append(f"- Protocol: {rec.protocol_change}")
        lines.append("")
    
    return "\n".join(lines)

# Usage
recommendations = generate_recommendations_report("session.json")
print(recommendations)
```

---

## Example 8: Pattern Analysis

```python
from postmortem import PostMortem, Path

analyzer = PostMortem()
report = analyzer.analyze_session(Path("session.json"))

print("Correlation Patterns Detected:")
for pattern in report.correlation_patterns:
    print(f"\n{pattern.pattern_type}:")
    print(f"  Description: {pattern.description}")
    print(f"  Strength: {pattern.correlation_strength*100:.0f}%")
    print(f"  Recommendation: {pattern.recommendation}")
```

---

## Example 9: Memory Core Integration

```python
from pathlib import Path
from datetime import datetime
from postmortem import PostMortem

def save_to_memory_core(log_path: str):
    """Save post-mortem report to Memory Core."""
    analyzer = PostMortem()
    report = analyzer.analyze_session(Path(log_path))
    
    # Format filename
    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"POSTMORTEM_{report.session_id}_{date_str}.md"
    
    # Save to Memory Core
    memory_core = Path("D:/BEACON_HQ/MEMORY_CORE_V2/06_SESSION_ANALYSIS")
    memory_core.mkdir(exist_ok=True)
    
    output_path = memory_core / filename
    output_path.write_text(analyzer.format_markdown(report))
    
    print(f"Report saved to {output_path}")
    return output_path

# Usage
save_to_memory_core("session.json")
```

---

## Example 10: Synapse Alert on Failures

```python
from postmortem import PostMortem, Path, Severity
# from synapselink import quick_send

def alert_on_critical_failures(log_path: str):
    """Alert team via Synapse if critical failures found."""
    analyzer = PostMortem()
    report = analyzer.analyze_session(Path(log_path))
    
    critical = [
        f for f in report.failures 
        if f.severity in [Severity.CRITICAL, Severity.HIGH]
    ]
    
    if critical:
        message = f"""CRITICAL FAILURES DETECTED

Session: {report.session_id}
Health: {report.overall_health_score:.1f}/100
Critical Failures: {len(critical)}

Failures:
"""
        for f in critical:
            message += f"\n- {f.failure_type.value}: {f.agent}"
            message += f"\n  {f.description[:100]}"
        
        # quick_send("FORGE,CLIO", "Post-Mortem Alert", message)
        print(message)

# Usage
alert_on_critical_failures("session.json")
```

---

## Example 11: Compare Sessions

```python
from postmortem import PostMortem, Path

def compare_sessions(log1: str, log2: str):
    """Compare two session post-mortems."""
    analyzer = PostMortem()
    
    r1 = analyzer.analyze_session(Path(log1))
    r2 = analyzer.analyze_session(Path(log2))
    
    print(f"{'Metric':<25} {'Session 1':<15} {'Session 2':<15}")
    print("-" * 55)
    print(f"{'Health Score':<25} {r1.overall_health_score:<15.1f} {r2.overall_health_score:<15.1f}")
    print(f"{'Total Failures':<25} {len(r1.failures):<15} {len(r2.failures):<15}")
    print(f"{'Total Messages':<25} {r1.total_messages:<15} {r2.total_messages:<15}")
    
    # Improvement check
    if r2.overall_health_score > r1.overall_health_score:
        diff = r2.overall_health_score - r1.overall_health_score
        print(f"\n[+] Session 2 improved by {diff:.1f} points!")
    elif r2.overall_health_score < r1.overall_health_score:
        diff = r1.overall_health_score - r2.overall_health_score
        print(f"\n[-] Session 2 degraded by {diff:.1f} points")

# Usage
compare_sessions("session_old.json", "session_new.json")
```

---

## Example 12: CI/CD Pipeline Integration

```yaml
# .github/workflows/post-mortem.yml
name: Post-Mortem Analysis

on:
  workflow_dispatch:
    inputs:
      session_log:
        description: 'Path to session log'
        required: true

jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Run Post-Mortem
        run: |
          python postmortem.py ${{ inputs.session_log }} -f json -o report.json
          
      - name: Check Health Score
        run: |
          SCORE=$(jq '.overall_health_score' report.json)
          echo "Health Score: $SCORE"
          if (( $(echo "$SCORE < 70" | bc -l) )); then
            echo "::error::Session health below threshold!"
            exit 1
          fi
          
      - name: Upload Report
        uses: actions/upload-artifact@v3
        with:
          name: postmortem-report
          path: report.json
```

---

**PostMortem** - *Learn from failures. Prevent recurrence.*

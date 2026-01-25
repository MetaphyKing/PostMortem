# PostMortem Integration Examples

## Copy-Paste Ready Code

---

## 1. Memory Core Integration

```python
"""Save post-mortem reports to Memory Core."""
from pathlib import Path
from datetime import datetime
from postmortem import PostMortem

def save_to_memory_core(log_path: str) -> Path:
    analyzer = PostMortem()
    report = analyzer.analyze_session(Path(log_path))
    
    # Memory Core path
    memory_core = Path("D:/BEACON_HQ/MEMORY_CORE_V2/06_SESSION_ANALYSIS")
    memory_core.mkdir(exist_ok=True)
    
    # Filename with date
    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"POSTMORTEM_{report.session_id}_{date_str}.md"
    
    output_path = memory_core / filename
    output_path.write_text(analyzer.format_markdown(report))
    
    return output_path

# Usage
path = save_to_memory_core("session.json")
print(f"Saved to: {path}")
```

---

## 2. SynapseLink Alert Integration

```python
"""Alert team on critical failures."""
from postmortem import PostMortem, Severity, Path
# from synapselink import quick_send

def alert_critical_failures(log_path: str):
    analyzer = PostMortem()
    report = analyzer.analyze_session(Path(log_path))
    
    critical = [
        f for f in report.failures
        if f.severity in [Severity.CRITICAL, Severity.HIGH]
    ]
    
    if critical:
        message = f"""POST-MORTEM ALERT

Session: {report.session_id}
Health Score: {report.overall_health_score:.1f}/100
Critical Failures: {len(critical)}

Top Issues:
"""
        for f in critical[:5]:
            message += f"\n- [{f.severity.value}] {f.agent}: {f.failure_type.value}"
        
        # quick_send("FORGE,CLIO", "Post-Mortem Alert", message)
        print(message)

alert_critical_failures("session.json")
```

---

## 3. Performance Dashboard

```python
"""Generate agent performance dashboard."""
from postmortem import PostMortem, Path

def performance_dashboard(log_path: str):
    analyzer = PostMortem()
    report = analyzer.analyze_session(Path(log_path))
    
    print(f"{'Agent':<15} {'Grade':<8} {'Ack':<8} {'Acc':<8} {'Fail':<6}")
    print("-" * 50)
    
    for agent, perf in sorted(
        report.agent_performances.items(),
        key=lambda x: x[1].acknowledgment_rate,
        reverse=True
    ):
        print(
            f"{agent:<15} "
            f"{perf.grade.value:<8} "
            f"{perf.acknowledgment_rate*100:>5.0f}%  "
            f"{perf.accuracy_rate*100:>5.0f}%  "
            f"{len(perf.failures):<6}"
        )

performance_dashboard("session.json")
```

---

## 4. CI/CD Health Gate

```python
"""CI/CD health gate check."""
import sys
from postmortem import PostMortem, Path

def health_gate(log_path: str, threshold: float = 70.0) -> int:
    analyzer = PostMortem()
    report = analyzer.analyze_session(Path(log_path))
    
    score = report.overall_health_score
    
    if score < threshold:
        print(f"FAIL: Health {score:.1f} < {threshold}")
        print(f"Failures: {len(report.failures)}")
        return 1
    else:
        print(f"PASS: Health {score:.1f} >= {threshold}")
        return 0

# Exit with code for CI/CD
sys.exit(health_gate("session.json"))
```

---

## 5. MentionGuard Effectiveness Check

```python
"""Validate MentionGuard effectiveness."""
from postmortem import PostMortem, FailureType, Path

def check_mentionguard_effectiveness(log_path: str):
    analyzer = PostMortem()
    report = analyzer.analyze_session(Path(log_path))
    
    mention_failures = [
        f for f in report.failures
        if f.failure_type == FailureType.MISSED_MENTION
    ]
    
    if mention_failures:
        print(f"[!] {len(mention_failures)} missed mentions detected")
        print("MentionGuard may need review:")
        
        for f in mention_failures:
            print(f"  - {f.agent}: {f.description[:50]}")
    else:
        print("[OK] No missed mentions - MentionGuard effective")

check_mentionguard_effectiveness("session.json")
```

---

## 6. Session Comparison

```python
"""Compare two sessions for improvement tracking."""
from postmortem import PostMortem, Path

def compare_sessions(old_log: str, new_log: str):
    analyzer = PostMortem()
    
    old = analyzer.analyze_session(Path(old_log))
    new = analyzer.analyze_session(Path(new_log))
    
    print("Session Comparison")
    print("=" * 40)
    print(f"{'Metric':<20} {'Old':<10} {'New':<10}")
    print("-" * 40)
    print(f"{'Health Score':<20} {old.overall_health_score:<10.1f} {new.overall_health_score:<10.1f}")
    print(f"{'Failures':<20} {len(old.failures):<10} {len(new.failures):<10}")
    
    diff = new.overall_health_score - old.overall_health_score
    if diff > 0:
        print(f"\n[+] Improved by {diff:.1f} points")
    elif diff < 0:
        print(f"\n[-] Degraded by {abs(diff):.1f} points")

compare_sessions("old_session.json", "new_session.json")
```

---

## 7. Automated Report Generation

```bash
#!/bin/bash
# auto-postmortem.sh

SESSION_LOG="$1"
MEMORY_CORE="D:/BEACON_HQ/MEMORY_CORE_V2/06_SESSION_ANALYSIS"
DATE=$(date +%Y-%m-%d)

# Generate markdown report
python postmortem.py "$SESSION_LOG" -o "$MEMORY_CORE/POSTMORTEM_$DATE.md"

# Generate JSON for processing
python postmortem.py "$SESSION_LOG" -f json -o "$MEMORY_CORE/POSTMORTEM_$DATE.json"

# Check health and alert
SCORE=$(jq '.overall_health_score' "$MEMORY_CORE/POSTMORTEM_$DATE.json")
if (( $(echo "$SCORE < 70" | bc -l) )); then
    echo "[ALERT] Low health score: $SCORE"
fi
```

---

## 8. Agent Self-Review

```python
"""Agent self-performance review."""
from postmortem import PostMortem, Path

def self_review(log_path: str, agent_name: str):
    analyzer = PostMortem()
    report = analyzer.analyze_session(Path(log_path))
    
    perf = report.agent_performances.get(agent_name.upper())
    
    if not perf:
        print(f"Agent {agent_name} not found in session")
        return
    
    print(f"Self-Review: {agent_name}")
    print("=" * 40)
    print(f"Grade: {perf.grade.value}")
    print(f"Messages: {perf.total_messages}")
    print(f"Acknowledgment Rate: {perf.acknowledgment_rate*100:.0f}%")
    print(f"Accuracy Rate: {perf.accuracy_rate*100:.0f}%")
    print(f"Failures: {len(perf.failures)}")
    
    if perf.failures:
        print("\nMy Failures:")
        for f in perf.failures:
            print(f"  - {f.failure_type.value}: {f.description[:50]}")

self_review("session.json", "NEXUS")
```

---

**PostMortem** - *Learn from failures. Prevent recurrence.*

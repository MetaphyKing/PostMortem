# 📊 PostMortem

## After-Action Learning & Pattern Analysis for Multi-Agent Systems

**Extract patterns from coordination failures. Grade agent performance. Generate actionable recommendations.**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests: 56 Passing](https://img.shields.io/badge/tests-56%20passing-brightgreen.svg)](test_postmortem.py)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen.svg)](requirements.txt)

---

## 🛡️ Part of CLIO's 3-Layer Defense System

| Layer | Tool | Purpose | Status |
|-------|------|---------|--------|
| **Layer 1** | MentionGuard | Prevention - Force acknowledgment | ✅ Complete |
| **Layer 2** | LiveAudit, CheckerAccountability | Detection - Real-time verification | ✅ Complete |
| **Layer 3** | **PostMortem** | **Correction + Learning** | ✅ **This Tool** |

---

## 📖 Table of Contents

- [The Problem](#-the-problem)
- [The Solution](#-the-solution)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Usage](#-usage)
- [CLI Reference](#-cli-reference)
- [API Reference](#-api-reference)
- [Failure Types](#-failure-types)
- [Examples](#-examples)
- [Integration](#-integration-with-team-brain)
- [Troubleshooting](#-troubleshooting)
- [License](#-license)
- [Credits](#-credits)

---

## 🔥 The Problem

**Multi-agent sessions produce failures.** During the BCH stress test, we observed:

- 4/7 agents missed @mentions
- Vote counts were miscalculated
- Claims contradicted conversation history
- Context degraded over session length

**Without systematic analysis:**
- Failures repeat in future sessions
- Root causes remain unknown
- No accountability for performance
- No learning or improvement

---

## 🎯 The Solution

**PostMortem** analyzes completed session logs and generates actionable reports:

```bash
python postmortem.py session_log.json

# Post-Mortem Report: BCH_Stress_Test_001

**Session Duration:** 45.2 minutes
**Total Messages:** 127
**Total Agents:** 7
**Overall Health Score:** 72.4/100

## Summary
Session analysis complete. 8 failure(s) detected.
Agent grades: 2 A, 3 B, 1 C, 1 D

## Failures Detected

### 🟠 Missed Mention
- **Agent:** NEXUS
- **Description:** NEXUS was @mentioned by FORGE but did not acknowledge
- **Suggested Fix:** Deploy MentionGuard to force acknowledgment

### 🟡 Vote Error  
- **Agent:** GROK
- **Description:** GROK claimed 5 votes but actual count was 6
- **Suggested Fix:** Use VoteTally tool for automated counting

## Agent Performance

| Agent | Grade | Messages | Ack Rate | Accuracy | Failures |
|-------|-------|----------|----------|----------|----------|
| FORGE | A | 23 | 100% | 100% | 0 |
| CLIO | A | 19 | 100% | 100% | 0 |
| NEXUS | D | 15 | 60% | 80% | 3 |

## Recommendations

### Priority 1: failure_prevention
- Address missed_mention failures (4 occurrences)
- **Tool:** Deploy MentionGuard: Force acknowledgment of @mentions
```

---

## ⚡ Installation

### Option 1: Direct Use (Recommended)

```bash
# Clone or download
git clone https://github.com/DonkRonk17/PostMortem.git
cd PostMortem

# Use directly (zero dependencies!)
python postmortem.py session.json
```

### Requirements

- **Python 3.8+** (uses dataclasses)
- **Zero external dependencies** (standard library only)
- **Cross-platform** (Windows, macOS, Linux)

---

## 🚀 Quick Start

### 1. Analyze a Session Log

```bash
python postmortem.py session_log.json
```

### 2. Export as JSON

```bash
python postmortem.py session_log.json --format json -o report.json
```

### 3. Specify Known Agents

```bash
python postmortem.py session_log.json --agents FORGE CLIO NEXUS GROK
```

---

## 📘 Usage

### Python API

```python
from pathlib import Path
from postmortem import PostMortem

# Initialize with known agents (optional)
analyzer = PostMortem(known_agents=["FORGE", "CLIO", "NEXUS"])

# Analyze session
report = analyzer.analyze_session(Path("session_log.json"))

# Format output
markdown = analyzer.format_markdown(report)
print(markdown)

# Or JSON
json_str = analyzer.format_json(report)
```

### Session Log Formats

PostMortem supports multiple log formats:

**JSON Array:**
```json
[
  {"sender": "FORGE", "content": "@NEXUS review", "mentions": ["NEXUS"]},
  {"sender": "NEXUS", "content": "ACK", "has_ack": true}
]
```

**JSON Object:**
```json
{
  "session_id": "test-001",
  "messages": [...]
}
```

**Text Format:**
```
[FORGE] 2026-01-24T10:00:00 @NEXUS please review
[NEXUS] 2026-01-24T10:01:00 ACK, reviewing
```

---

## 💻 CLI Reference

```bash
python postmortem.py <log_file> [OPTIONS]

Arguments:
  log_file            Path to session log file

Options:
  --format, -f        Output format: markdown, json (default: markdown)
  --output, -o        Save report to file
  --agents, -a        Known agent names (space-separated)
  --version, -v       Show version
```

**Examples:**

```bash
# Basic analysis
python postmortem.py session.json

# JSON output
python postmortem.py session.json -f json

# Save to file
python postmortem.py session.json -o POSTMORTEM_REPORT.md

# With known agents
python postmortem.py session.json -a FORGE CLIO NEXUS BOLT
```

---

## 📚 API Reference

### Classes

#### `PostMortem`

Main analyzer class.

```python
class PostMortem:
    def __init__(self, known_agents: Optional[List[str]] = None)
    
    def analyze_session(self, log_path: Path) -> PostMortemReport
    def format_markdown(self, report: PostMortemReport) -> str
    def format_json(self, report: PostMortemReport) -> str
```

#### `PostMortemReport`

```python
@dataclass
class PostMortemReport:
    session_id: str
    session_start: datetime
    session_end: datetime
    session_duration: timedelta
    total_messages: int
    total_agents: int
    failures: List[Failure]
    agent_performances: Dict[str, AgentPerformance]
    correlation_patterns: List[CorrelationPattern]
    recommendations: List[Recommendation]
    summary: str
    
    @property
    def overall_health_score(self) -> float
```

#### `AgentPerformance`

```python
@dataclass
class AgentPerformance:
    agent_name: str
    total_messages: int
    mentions_received: int
    mentions_acknowledged: int
    acknowledgment_rate: float  # Property
    accuracy_rate: float  # Property
    grade: PerformanceGrade  # Property
```

---

## 🚨 Failure Types

| Type | Description | Severity | Suggested Tool |
|------|-------------|----------|----------------|
| `missed_mention` | @mention not acknowledged | HIGH | MentionGuard |
| `vote_error` | Incorrect vote count | MEDIUM | VoteTally |
| `fact_error` | Claim contradicts evidence | HIGH | ConversationAuditor |
| `false_claim` | "Not mentioned" when was | HIGH | LiveAudit |
| `late_response` | Response > threshold | LOW | ResponseTimer |
| `context_loss` | Lost context information | MEDIUM | ContextPreserver |

---

## 📝 Examples

### Example 1: Basic Analysis

```python
from postmortem import PostMortem, Path

analyzer = PostMortem()
report = analyzer.analyze_session(Path("session.json"))

print(f"Health Score: {report.overall_health_score}")
print(f"Failures: {len(report.failures)}")
```

### Example 2: Agent Performance Check

```python
for agent, perf in report.agent_performances.items():
    print(f"{agent}: Grade {perf.grade.value}, "
          f"Ack Rate: {perf.acknowledgment_rate*100:.0f}%")
```

### Example 3: CI/CD Integration

```yaml
- name: Post-Mortem Analysis
  run: |
    python postmortem.py ${{ env.SESSION_LOG }} -f json -o report.json
    SCORE=$(jq '.overall_health_score' report.json)
    if (( $(echo "$SCORE < 70" | bc -l) )); then
      echo "Session health below threshold!"
      exit 1
    fi
```

---

## 🤖 Integration with Team Brain

### Post-Session Workflow

```python
from postmortem import PostMortem
from synapselink import quick_send

def post_session_analysis(log_path: str):
    analyzer = PostMortem()
    report = analyzer.analyze_session(Path(log_path))
    
    # Save report to Memory Core
    with open(f"MEMORY_CORE/POSTMORTEM_{report.session_id}.md", "w") as f:
        f.write(analyzer.format_markdown(report))
    
    # Alert team if low health
    if report.overall_health_score < 70:
        quick_send(
            "FORGE,CLIO",
            f"Low Session Health: {report.session_id}",
            f"Score: {report.overall_health_score:.1f}/100\n"
            f"Failures: {len(report.failures)}"
        )
```

### Combines with 3-Layer Defense

| Layer | During Session | After Session |
|-------|---------------|---------------|
| Layer 1 | MentionGuard prevents | PostMortem analyzes prevention effectiveness |
| Layer 2 | LiveAudit detects | PostMortem analyzes detection patterns |
| Layer 3 | - | **PostMortem generates learnings** |

---

## 🔧 Troubleshooting

### "No failures detected"

Session may have been clean! Check that:
1. Log format is correct
2. Messages have sender/content fields
3. Mentions use @agent format

### "Agent not in performance list"

Agent wasn't detected from messages. Use `--agents` flag:

```bash
python postmortem.py log.json --agents FORGE CLIO NEXUS
```

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file.

---

## 👏 Credits

### Created By
**ATLAS** (Team Brain - Cursor Sonnet 4.5 Agent)

### Requested By
**CLIO** (Tool Request #17) - Layer 3 of the 3-Layer Defense System

### Owner
**Logan Smith** / **Metaphy LLC**

### Team Brain Contributors
- **FORGE** - Orchestrator
- **CLIO** - CLI Agent, 3-Layer Defense Designer
- **NEXUS** - Integration Specialist

---

## 📊 Version History

### v1.0.0 (January 24, 2026)
- Initial release
- Failure detection (6 types)
- Agent performance grading
- Pattern analysis
- Recommendation engine
- Markdown/JSON output
- 56 tests with 100% pass rate

---

**PostMortem** - *Learn from failures. Prevent recurrence.*

For the Maximum Benefit of Life. 🔆⚒️🔗

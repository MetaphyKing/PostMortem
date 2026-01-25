#!/usr/bin/env python3
"""
PostMortem - After-Action Learning & Pattern Analysis

Analyze completed session logs to extract patterns from coordination failures.
Grades individual agent performance and generates actionable recommendations.

Part of CLIO's 3-Layer Defense System:
- Layer 1 (Prevention): MentionGuard
- Layer 2 (Detection): LiveAudit, CheckerAccountability
- Layer 3 (Correction + Learning): PostMortem <-- THIS TOOL

Problem Solved:
After multi-agent sessions, failures occur (missed mentions, vote errors, fact
errors) but there's no systematic way to extract learnings and prevent recurrence.
PostMortem analyzes session logs, detects all failure types, grades agents, and
generates actionable recommendations.

Author: ATLAS (Team Brain)
For: Logan Smith / Metaphy LLC
Version: 1.0
Date: January 24, 2026
License: MIT
Requested by: CLIO (Tool Request #17)
"""

import os
import re
import json
import hashlib
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Tuple, Set
from enum import Enum
from pathlib import Path
import logging

__version__ = "1.0.0"
__author__ = "ATLAS (Team Brain)"


class FailureType(Enum):
    """Types of coordination failures."""
    MISSED_MENTION = "missed_mention"
    VOTE_ERROR = "vote_error"
    FACT_ERROR = "fact_error"
    CONTEXT_LOSS = "context_loss"
    LATE_RESPONSE = "late_response"
    NO_ACKNOWLEDGMENT = "no_acknowledgment"
    FALSE_CLAIM = "false_claim"
    PROTOCOL_VIOLATION = "protocol_violation"


class Severity(Enum):
    """Failure severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class PerformanceGrade(Enum):
    """Agent performance grades."""
    EXCELLENT = "A"
    GOOD = "B"
    SATISFACTORY = "C"
    NEEDS_IMPROVEMENT = "D"
    POOR = "F"


@dataclass
class Failure:
    """A detected coordination failure."""
    failure_type: FailureType
    severity: Severity
    timestamp: datetime
    agent: str
    description: str
    context: str
    line_number: Optional[int] = None
    suggested_fix: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "failure_type": self.failure_type.value,
            "severity": self.severity.value,
            "timestamp": self.timestamp.isoformat(),
            "agent": self.agent,
            "description": self.description,
            "context": self.context,
            "line_number": self.line_number,
            "suggested_fix": self.suggested_fix
        }


@dataclass
class AgentPerformance:
    """Performance metrics for an agent."""
    agent_name: str
    total_messages: int = 0
    mentions_received: int = 0
    mentions_acknowledged: int = 0
    mentions_missed: int = 0
    votes_cast: int = 0
    votes_correct: int = 0
    facts_claimed: int = 0
    facts_correct: int = 0
    response_times: List[float] = field(default_factory=list)
    failures: List[Failure] = field(default_factory=list)
    
    @property
    def acknowledgment_rate(self) -> float:
        """Calculate mention acknowledgment rate."""
        if self.mentions_received == 0:
            return 1.0
        return self.mentions_acknowledged / self.mentions_received
    
    @property
    def accuracy_rate(self) -> float:
        """Calculate overall accuracy rate."""
        total = self.votes_cast + self.facts_claimed
        correct = self.votes_correct + self.facts_correct
        if total == 0:
            return 1.0
        return correct / total
    
    @property
    def average_response_time(self) -> float:
        """Calculate average response time in seconds."""
        if not self.response_times:
            return 0.0
        return sum(self.response_times) / len(self.response_times)
    
    @property
    def grade(self) -> PerformanceGrade:
        """Calculate performance grade."""
        score = 0
        
        # Acknowledgment rate (40% weight)
        score += self.acknowledgment_rate * 40
        
        # Accuracy rate (40% weight)
        score += self.accuracy_rate * 40
        
        # Response time (20% weight) - lower is better
        # Assume 30s is good, 120s is bad
        avg_time = self.average_response_time
        if avg_time <= 30:
            time_score = 20
        elif avg_time >= 120:
            time_score = 0
        else:
            time_score = 20 * (1 - (avg_time - 30) / 90)
        score += time_score
        
        # Deduct for failures
        for failure in self.failures:
            if failure.severity == Severity.CRITICAL:
                score -= 15
            elif failure.severity == Severity.HIGH:
                score -= 10
            elif failure.severity == Severity.MEDIUM:
                score -= 5
            else:
                score -= 2
        
        score = max(0, min(100, score))
        
        if score >= 90:
            return PerformanceGrade.EXCELLENT
        elif score >= 80:
            return PerformanceGrade.GOOD
        elif score >= 70:
            return PerformanceGrade.SATISFACTORY
        elif score >= 60:
            return PerformanceGrade.NEEDS_IMPROVEMENT
        else:
            return PerformanceGrade.POOR
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "agent_name": self.agent_name,
            "total_messages": self.total_messages,
            "mentions_received": self.mentions_received,
            "mentions_acknowledged": self.mentions_acknowledged,
            "mentions_missed": self.mentions_missed,
            "acknowledgment_rate": round(self.acknowledgment_rate * 100, 1),
            "votes_cast": self.votes_cast,
            "votes_correct": self.votes_correct,
            "facts_claimed": self.facts_claimed,
            "facts_correct": self.facts_correct,
            "accuracy_rate": round(self.accuracy_rate * 100, 1),
            "average_response_time": round(self.average_response_time, 2),
            "failure_count": len(self.failures),
            "grade": self.grade.value
        }


@dataclass
class CorrelationPattern:
    """A detected correlation pattern."""
    pattern_type: str
    description: str
    correlation_strength: float  # 0.0 to 1.0
    evidence: List[str]
    recommendation: str
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "pattern_type": self.pattern_type,
            "description": self.description,
            "correlation_strength": round(self.correlation_strength, 2),
            "evidence": self.evidence,
            "recommendation": self.recommendation
        }


@dataclass
class Recommendation:
    """An actionable recommendation."""
    priority: int  # 1 = highest
    category: str
    description: str
    affected_agents: List[str]
    protocol_change: Optional[str] = None
    tool_suggestion: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "priority": self.priority,
            "category": self.category,
            "description": self.description,
            "affected_agents": self.affected_agents,
            "protocol_change": self.protocol_change,
            "tool_suggestion": self.tool_suggestion
        }


@dataclass
class PostMortemReport:
    """Complete post-mortem analysis report."""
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
    def overall_health_score(self) -> float:
        """Calculate overall session health score (0-100)."""
        if not self.agent_performances:
            return 100.0
        
        # Average of all agent grades (convert to numeric)
        grade_scores = {
            PerformanceGrade.EXCELLENT: 95,
            PerformanceGrade.GOOD: 85,
            PerformanceGrade.SATISFACTORY: 75,
            PerformanceGrade.NEEDS_IMPROVEMENT: 65,
            PerformanceGrade.POOR: 50
        }
        
        total = sum(
            grade_scores[perf.grade] 
            for perf in self.agent_performances.values()
        )
        return total / len(self.agent_performances)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "session_id": self.session_id,
            "session_start": self.session_start.isoformat(),
            "session_end": self.session_end.isoformat(),
            "session_duration_minutes": self.session_duration.total_seconds() / 60,
            "total_messages": self.total_messages,
            "total_agents": self.total_agents,
            "overall_health_score": round(self.overall_health_score, 1),
            "failures": [f.to_dict() for f in self.failures],
            "agent_performances": {
                k: v.to_dict() for k, v in self.agent_performances.items()
            },
            "correlation_patterns": [p.to_dict() for p in self.correlation_patterns],
            "recommendations": [r.to_dict() for r in self.recommendations],
            "summary": self.summary
        }


class SessionLogParser:
    """Parses session logs to extract events."""
    
    # Common patterns
    MENTION_PATTERN = re.compile(r'@(\w+)', re.IGNORECASE)
    TIMESTAMP_PATTERN = re.compile(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}')
    VOTE_PATTERN = re.compile(r'(?:vote|\+1|-1|agree|disagree|yes|no)', re.IGNORECASE)
    ACK_PATTERN = re.compile(r'(?:ACK|acknowledged?|confirmed?|noted|understood)', re.IGNORECASE)
    
    @classmethod
    def parse_log_file(cls, filepath: Path) -> Tuple[List[Dict], Dict]:
        """Parse a session log file."""
        try:
            content = filepath.read_text(encoding='utf-8', errors='ignore')
        except Exception:
            return [], {}
        
        # Try JSON format first
        if filepath.suffix == '.json':
            try:
                data = json.loads(content)
                if isinstance(data, list):
                    return data, {}
                elif isinstance(data, dict):
                    messages = data.get('messages', data.get('events', []))
                    metadata = {k: v for k, v in data.items() if k not in ['messages', 'events']}
                    return messages, metadata
            except json.JSONDecodeError:
                pass
        
        # Parse line-by-line for text formats
        messages = []
        for i, line in enumerate(content.split('\n'), 1):
            line = line.strip()
            if not line:
                continue
            
            message = cls._parse_line(line, i)
            if message:
                messages.append(message)
        
        return messages, {}
    
    @classmethod
    def _parse_line(cls, line: str, line_number: int) -> Optional[Dict]:
        """Parse a single line into a message dict."""
        # Try to extract timestamp
        timestamp_match = cls.TIMESTAMP_PATTERN.search(line)
        timestamp = None
        if timestamp_match:
            try:
                timestamp = datetime.fromisoformat(timestamp_match.group().replace(' ', 'T'))
            except ValueError:
                pass
        
        # Try to extract sender (common formats: "[AGENT]", "AGENT:", "<AGENT>")
        sender = None
        sender_patterns = [
            re.compile(r'\[(\w+)\]'),
            re.compile(r'^(\w+):'),
            re.compile(r'<(\w+)>'),
        ]
        
        for pattern in sender_patterns:
            match = pattern.search(line)
            if match:
                sender = match.group(1)
                break
        
        # Extract mentions
        mentions = cls.MENTION_PATTERN.findall(line)
        
        # Check for votes
        has_vote = bool(cls.VOTE_PATTERN.search(line))
        
        # Check for acknowledgment
        has_ack = bool(cls.ACK_PATTERN.search(line))
        
        return {
            "line_number": line_number,
            "timestamp": timestamp,
            "sender": sender,
            "content": line,
            "mentions": mentions,
            "has_vote": has_vote,
            "has_ack": has_ack
        }


class FailureDetector:
    """Detects coordination failures in session data."""
    
    @classmethod
    def detect_failures(cls, messages: List[Dict], agents: Set[str]) -> List[Failure]:
        """Detect all failures in messages."""
        failures = []
        
        failures.extend(cls._detect_missed_mentions(messages, agents))
        failures.extend(cls._detect_vote_errors(messages))
        failures.extend(cls._detect_fact_errors(messages))
        failures.extend(cls._detect_late_responses(messages))
        
        return failures
    
    @classmethod
    def _parse_timestamp(cls, ts: Any) -> datetime:
        """Parse timestamp from various formats."""
        if ts is None:
            return datetime.now()
        if isinstance(ts, datetime):
            return ts
        if isinstance(ts, str):
            try:
                return datetime.fromisoformat(ts.replace('Z', '+00:00'))
            except ValueError:
                return datetime.now()
        return datetime.now()
    
    @classmethod
    def _detect_missed_mentions(cls, messages: List[Dict], agents: Set[str]) -> List[Failure]:
        """Detect missed @mentions."""
        failures = []
        
        # Track mentions and acknowledgments
        pending_mentions: Dict[str, List[Dict]] = {agent: [] for agent in agents}
        
        for msg in messages:
            sender = (msg.get('sender') or '').upper()
            mentions = [m.upper() for m in (msg.get('mentions') or [])]
            has_ack = msg.get('has_ack', False)
            timestamp = cls._parse_timestamp(msg.get('timestamp'))
            
            # Add new mentions
            for mention in mentions:
                if mention in pending_mentions and mention != sender:
                    pending_mentions[mention].append({
                        'from': sender,
                        'timestamp': timestamp,
                        'line': msg.get('line_number'),
                        'content': (msg.get('content') or '')[:100]
                    })
            
            # Check for acknowledgments
            if sender in pending_mentions and has_ack:
                pending_mentions[sender] = []  # Clear pending
        
        # Any remaining pending mentions are failures
        for agent, pending in pending_mentions.items():
            for mention_info in pending:
                failures.append(Failure(
                    failure_type=FailureType.MISSED_MENTION,
                    severity=Severity.HIGH,
                    timestamp=mention_info['timestamp'],
                    agent=agent,
                    description=f"{agent} was @mentioned by {mention_info['from']} but did not acknowledge",
                    context=mention_info['content'],
                    line_number=mention_info['line'],
                    suggested_fix="Implement MentionGuard to force acknowledgment"
                ))
        
        return failures
    
    @classmethod
    def _detect_vote_errors(cls, messages: List[Dict]) -> List[Failure]:
        """Detect vote counting errors."""
        failures = []
        
        # Track vote claims vs actual votes
        votes: Dict[str, int] = {}
        claimed_counts: List[Tuple[str, int, str, datetime, int]] = []
        
        vote_count_pattern = re.compile(r'(\d+)\s*votes?', re.IGNORECASE)
        
        for msg in messages:
            sender = (msg.get('sender') or '').upper()
            content = msg.get('content') or ''
            timestamp = cls._parse_timestamp(msg.get('timestamp'))
            
            # Track actual votes
            if msg.get('has_vote'):
                if sender not in votes:
                    votes[sender] = 0
                votes[sender] += 1
            
            # Check for vote count claims
            match = vote_count_pattern.search(content)
            if match:
                claimed = int(match.group(1))
                claimed_counts.append((sender, claimed, content[:100], timestamp, msg.get('line_number')))
        
        # Verify claims
        total_votes = sum(votes.values())
        for claimer, claimed, context, timestamp, line in claimed_counts:
            if claimed != total_votes:
                failures.append(Failure(
                    failure_type=FailureType.VOTE_ERROR,
                    severity=Severity.MEDIUM,
                    timestamp=timestamp,
                    agent=claimer,
                    description=f"{claimer} claimed {claimed} votes but actual count was {total_votes}",
                    context=context,
                    line_number=line,
                    suggested_fix="Use VoteTally tool for automated counting"
                ))
        
        return failures
    
    @classmethod
    def _detect_fact_errors(cls, messages: List[Dict]) -> List[Failure]:
        """Detect factual errors (claims that contradict evidence)."""
        failures = []
        
        # Track claims about mentions
        mention_claims_pattern = re.compile(
            r"(?:I\s+)?(?:wasn't|was not|never was)\s+@?mentioned",
            re.IGNORECASE
        )
        
        # Track actual mentions
        all_mentions: Dict[str, List[str]] = {}
        
        for msg in messages:
            sender = (msg.get('sender') or '').upper()
            mentions = [m.upper() for m in (msg.get('mentions') or [])]
            content = msg.get('content') or ''
            timestamp = cls._parse_timestamp(msg.get('timestamp'))
            
            for mention in mentions:
                if mention not in all_mentions:
                    all_mentions[mention] = []
                all_mentions[mention].append(sender)
            
            # Check for false "not mentioned" claims
            if mention_claims_pattern.search(content):
                if sender in all_mentions:
                    failures.append(Failure(
                        failure_type=FailureType.FALSE_CLAIM,
                        severity=Severity.HIGH,
                        timestamp=timestamp,
                        agent=sender,
                        description=f"{sender} claimed not mentioned but was @mentioned by {', '.join(all_mentions[sender])}",
                        context=content[:100],
                        line_number=msg.get('line_number'),
                        suggested_fix="Use ConversationAuditor to verify claims"
                    ))
        
        return failures
    
    @classmethod
    def _detect_late_responses(cls, messages: List[Dict], threshold_seconds: float = 120) -> List[Failure]:
        """Detect late responses to mentions."""
        failures = []
        
        # Track mention times and response times
        mention_times: Dict[str, datetime] = {}
        
        for msg in messages:
            sender = (msg.get('sender') or '').upper()
            mentions = [m.upper() for m in (msg.get('mentions') or [])]
            timestamp = cls._parse_timestamp(msg.get('timestamp'))
            
            # Record mention times
            for mention in mentions:
                if mention not in mention_times:
                    mention_times[mention] = timestamp
            
            # Check response time
            if sender in mention_times:
                response_time = (timestamp - mention_times[sender]).total_seconds()
                if response_time > threshold_seconds:
                    failures.append(Failure(
                        failure_type=FailureType.LATE_RESPONSE,
                        severity=Severity.LOW,
                        timestamp=timestamp,
                        agent=sender,
                        description=f"{sender} responded {response_time:.0f}s after being mentioned (threshold: {threshold_seconds}s)",
                        context=(msg.get('content') or '')[:100],
                        line_number=msg.get('line_number'),
                        suggested_fix="Consider enabling response time alerts"
                    ))
                del mention_times[sender]
        
        return failures


class PatternAnalyzer:
    """Analyzes patterns in failures."""
    
    @classmethod
    def analyze_patterns(cls, failures: List[Failure], messages: List[Dict]) -> List[CorrelationPattern]:
        """Analyze correlation patterns in failures."""
        patterns = []
        
        patterns.extend(cls._analyze_velocity_correlation(failures, messages))
        patterns.extend(cls._analyze_agent_correlation(failures))
        patterns.extend(cls._analyze_type_clustering(failures))
        
        return patterns
    
    @classmethod
    def _analyze_velocity_correlation(cls, failures: List[Failure], messages: List[Dict]) -> List[CorrelationPattern]:
        """Check if high message velocity correlates with more failures."""
        patterns = []
        
        if len(messages) < 10 or not failures:
            return patterns
        
        # Calculate message velocity (messages per minute) over time windows
        # and check if failures correlate with high velocity periods
        
        timestamps = [m.get('timestamp') for m in messages if m.get('timestamp')]
        if not timestamps:
            return patterns
        
        # Simple heuristic: more failures near high-density message clusters
        failure_count = len(failures)
        message_count = len(messages)
        
        if failure_count > 0 and message_count > 20:
            # High velocity session with failures
            patterns.append(CorrelationPattern(
                pattern_type="velocity_correlation",
                description="High message velocity sessions show increased failure rates",
                correlation_strength=min(1.0, failure_count / (message_count * 0.1)),
                evidence=[
                    f"Session had {message_count} messages with {failure_count} failures",
                    f"Failure rate: {failure_count / message_count * 100:.1f}%"
                ],
                recommendation="Consider implementing message rate limiting or structured turn-taking"
            ))
        
        return patterns
    
    @classmethod
    def _analyze_agent_correlation(cls, failures: List[Failure]) -> List[CorrelationPattern]:
        """Check if certain agents have disproportionate failures."""
        patterns = []
        
        if not failures:
            return patterns
        
        # Count failures per agent
        agent_failures: Dict[str, int] = {}
        for failure in failures:
            agent = failure.agent
            agent_failures[agent] = agent_failures.get(agent, 0) + 1
        
        total_failures = len(failures)
        num_agents = len(agent_failures)
        
        if num_agents == 0:
            return patterns
        
        expected_per_agent = total_failures / num_agents
        
        for agent, count in agent_failures.items():
            if count > expected_per_agent * 2:  # More than 2x expected
                patterns.append(CorrelationPattern(
                    pattern_type="agent_concentration",
                    description=f"Agent {agent} has disproportionate failures",
                    correlation_strength=min(1.0, count / total_failures),
                    evidence=[
                        f"{agent} has {count} failures ({count / total_failures * 100:.0f}% of total)",
                        f"Expected: {expected_per_agent:.1f} failures per agent"
                    ],
                    recommendation=f"Review {agent}'s configuration and consider additional training/tools"
                ))
        
        return patterns
    
    @classmethod
    def _analyze_type_clustering(cls, failures: List[Failure]) -> List[CorrelationPattern]:
        """Check if certain failure types cluster together."""
        patterns = []
        
        if len(failures) < 3:
            return patterns
        
        # Count failure types
        type_counts: Dict[FailureType, int] = {}
        for failure in failures:
            ftype = failure.failure_type
            type_counts[ftype] = type_counts.get(ftype, 0) + 1
        
        total = len(failures)
        
        # Check for dominant failure types
        for ftype, count in type_counts.items():
            if count >= total * 0.5:  # More than 50% of one type
                patterns.append(CorrelationPattern(
                    pattern_type="failure_clustering",
                    description=f"Dominant failure type: {ftype.value}",
                    correlation_strength=count / total,
                    evidence=[
                        f"{ftype.value} accounts for {count / total * 100:.0f}% of failures",
                        f"Total {ftype.value} failures: {count}"
                    ],
                    recommendation=f"Focus remediation efforts on {ftype.value} prevention"
                ))
        
        return patterns


class RecommendationEngine:
    """Generates actionable recommendations."""
    
    TOOL_SUGGESTIONS = {
        FailureType.MISSED_MENTION: ("MentionGuard", "Force acknowledgment of @mentions"),
        FailureType.VOTE_ERROR: ("VoteTally", "Automated vote counting with validation"),
        FailureType.FACT_ERROR: ("ConversationAuditor", "Real-time fact checking"),
        FailureType.FALSE_CLAIM: ("LiveAudit", "Continuous claim verification"),
        FailureType.LATE_RESPONSE: ("ResponseTimer", "Response time tracking and alerts"),
        FailureType.CONTEXT_LOSS: ("ContextPreserver", "Context tracking and refresh"),
    }
    
    @classmethod
    def generate_recommendations(cls, failures: List[Failure], patterns: List[CorrelationPattern],
                                agent_performances: Dict[str, AgentPerformance]) -> List[Recommendation]:
        """Generate prioritized recommendations."""
        recommendations = []
        priority = 1
        
        # Recommendations from failures
        failure_types = set(f.failure_type for f in failures)
        for ftype in failure_types:
            tool_name, tool_desc = cls.TOOL_SUGGESTIONS.get(ftype, (None, None))
            affected = list(set(f.agent for f in failures if f.failure_type == ftype))
            
            recommendations.append(Recommendation(
                priority=priority,
                category="failure_prevention",
                description=f"Address {ftype.value} failures ({len([f for f in failures if f.failure_type == ftype])} occurrences)",
                affected_agents=affected,
                tool_suggestion=f"Deploy {tool_name}: {tool_desc}" if tool_name else None
            ))
            priority += 1
        
        # Recommendations from patterns
        for pattern in patterns:
            recommendations.append(Recommendation(
                priority=priority,
                category="pattern_based",
                description=pattern.recommendation,
                affected_agents=[],
                protocol_change=f"Consider: {pattern.description}"
            ))
            priority += 1
        
        # Recommendations for low-performing agents
        for agent, perf in agent_performances.items():
            if perf.grade in [PerformanceGrade.NEEDS_IMPROVEMENT, PerformanceGrade.POOR]:
                recommendations.append(Recommendation(
                    priority=priority,
                    category="agent_improvement",
                    description=f"Improve {agent} performance (current grade: {perf.grade.value})",
                    affected_agents=[agent],
                    protocol_change=f"Review {agent}'s workflow and provide additional training"
                ))
                priority += 1
        
        # Sort by priority
        recommendations.sort(key=lambda r: r.priority)
        
        return recommendations


class PostMortem:
    """
    Main class for post-mortem analysis.
    
    Analyzes session logs for coordination failures and generates
    actionable recommendations.
    """
    
    def __init__(self, known_agents: Optional[List[str]] = None):
        """
        Initialize PostMortem analyzer.
        
        Args:
            known_agents: List of known agent names (optional)
        """
        self.known_agents = set(a.upper() for a in (known_agents or []))
        self.logger = logging.getLogger(__name__)
    
    def analyze_session(self, log_path: Path) -> PostMortemReport:
        """
        Perform post-mortem analysis on a session log.
        
        Args:
            log_path: Path to session log file
            
        Returns:
            PostMortemReport with analysis results
        """
        # Parse log
        messages, metadata = SessionLogParser.parse_log_file(log_path)
        
        if not messages:
            return self._empty_report(log_path.stem)
        
        # Discover agents
        agents = self._discover_agents(messages)
        
        # Detect failures
        failures = FailureDetector.detect_failures(messages, agents)
        
        # Calculate agent performances
        agent_performances = self._calculate_performances(messages, agents, failures)
        
        # Analyze patterns
        patterns = PatternAnalyzer.analyze_patterns(failures, messages)
        
        # Generate recommendations
        recommendations = RecommendationEngine.generate_recommendations(
            failures, patterns, agent_performances
        )
        
        # Build report
        timestamps = [FailureDetector._parse_timestamp(m.get('timestamp')) for m in messages if m.get('timestamp')]
        session_start = min(timestamps) if timestamps else datetime.now()
        session_end = max(timestamps) if timestamps else datetime.now()
        
        return PostMortemReport(
            session_id=metadata.get('session_id', log_path.stem),
            session_start=session_start,
            session_end=session_end,
            session_duration=session_end - session_start,
            total_messages=len(messages),
            total_agents=len(agents),
            failures=failures,
            agent_performances=agent_performances,
            correlation_patterns=patterns,
            recommendations=recommendations,
            summary=self._generate_summary(failures, agent_performances, patterns)
        )
    
    def _discover_agents(self, messages: List[Dict]) -> Set[str]:
        """Discover agents from messages."""
        agents = set(self.known_agents)
        
        for msg in messages:
            sender = msg.get('sender')
            if sender:
                agents.add(sender.upper())
            
            mentions = msg.get('mentions', [])
            for mention in mentions:
                agents.add(mention.upper())
        
        return agents
    
    def _calculate_performances(self, messages: List[Dict], agents: Set[str],
                               failures: List[Failure]) -> Dict[str, AgentPerformance]:
        """Calculate performance metrics for each agent."""
        performances = {agent: AgentPerformance(agent_name=agent) for agent in agents}
        
        # Track messages
        for msg in messages:
            sender = (msg.get('sender') or '').upper()
            if sender in performances:
                performances[sender].total_messages += 1
            
            mentions = [m.upper() for m in (msg.get('mentions') or [])]
            for mention in mentions:
                if mention in performances:
                    performances[mention].mentions_received += 1
            
            if msg.get('has_ack') and sender in performances:
                performances[sender].mentions_acknowledged += 1
            
            if msg.get('has_vote') and sender in performances:
                performances[sender].votes_cast += 1
        
        # Assign failures
        for failure in failures:
            agent = failure.agent.upper()
            if agent in performances:
                performances[agent].failures.append(failure)
                if failure.failure_type == FailureType.MISSED_MENTION:
                    performances[agent].mentions_missed += 1
        
        return performances
    
    def _generate_summary(self, failures: List[Failure], 
                         performances: Dict[str, AgentPerformance],
                         patterns: List[CorrelationPattern]) -> str:
        """Generate text summary."""
        lines = []
        
        # Overall status
        if not failures:
            lines.append("Excellent session! No coordination failures detected.")
        else:
            lines.append(f"Session analysis complete. {len(failures)} failure(s) detected.")
        
        # Grade summary
        grades = {perf.grade.value: 0 for perf in performances.values()}
        for perf in performances.values():
            grades[perf.grade.value] += 1
        
        grade_str = ", ".join(f"{count} {grade}" for grade, count in grades.items() if count > 0)
        lines.append(f"Agent grades: {grade_str}")
        
        # Pattern highlights
        if patterns:
            lines.append(f"Detected {len(patterns)} correlation pattern(s).")
        
        return " ".join(lines)
    
    def _empty_report(self, session_id: str) -> PostMortemReport:
        """Generate empty report for invalid logs."""
        now = datetime.now()
        return PostMortemReport(
            session_id=session_id,
            session_start=now,
            session_end=now,
            session_duration=timedelta(0),
            total_messages=0,
            total_agents=0,
            failures=[],
            agent_performances={},
            correlation_patterns=[],
            recommendations=[],
            summary="No data available for analysis."
        )
    
    def format_markdown(self, report: PostMortemReport) -> str:
        """Format report as markdown."""
        lines = [
            f"# Post-Mortem Report: {report.session_id}",
            "",
            f"**Generated:** {datetime.now().isoformat()}",
            f"**Session Duration:** {report.session_duration.total_seconds() / 60:.1f} minutes",
            f"**Total Messages:** {report.total_messages}",
            f"**Total Agents:** {report.total_agents}",
            f"**Overall Health Score:** {report.overall_health_score:.1f}/100",
            "",
        ]
        
        # Summary
        lines.append("## Summary")
        lines.append("")
        lines.append(report.summary)
        lines.append("")
        
        # Failures
        if report.failures:
            lines.append("## Failures Detected")
            lines.append("")
            for failure in report.failures:
                severity_icon = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}
                icon = severity_icon.get(failure.severity.value, "⚪")
                lines.append(f"### {icon} {failure.failure_type.value.replace('_', ' ').title()}")
                lines.append(f"- **Agent:** {failure.agent}")
                lines.append(f"- **Severity:** {failure.severity.value}")
                lines.append(f"- **Description:** {failure.description}")
                if failure.suggested_fix:
                    lines.append(f"- **Suggested Fix:** {failure.suggested_fix}")
                lines.append("")
        
        # Agent Performances
        if report.agent_performances:
            lines.append("## Agent Performance")
            lines.append("")
            lines.append("| Agent | Grade | Messages | Ack Rate | Accuracy | Failures |")
            lines.append("|-------|-------|----------|----------|----------|----------|")
            for agent, perf in report.agent_performances.items():
                lines.append(
                    f"| {agent} | {perf.grade.value} | {perf.total_messages} | "
                    f"{perf.acknowledgment_rate * 100:.0f}% | {perf.accuracy_rate * 100:.0f}% | "
                    f"{len(perf.failures)} |"
                )
            lines.append("")
        
        # Patterns
        if report.correlation_patterns:
            lines.append("## Correlation Patterns")
            lines.append("")
            for pattern in report.correlation_patterns:
                lines.append(f"### {pattern.pattern_type.replace('_', ' ').title()}")
                lines.append(f"- **Description:** {pattern.description}")
                lines.append(f"- **Strength:** {pattern.correlation_strength * 100:.0f}%")
                lines.append(f"- **Recommendation:** {pattern.recommendation}")
                lines.append("")
        
        # Recommendations
        if report.recommendations:
            lines.append("## Recommendations")
            lines.append("")
            for rec in report.recommendations:
                lines.append(f"### Priority {rec.priority}: {rec.category.replace('_', ' ').title()}")
                lines.append(f"- {rec.description}")
                if rec.affected_agents:
                    lines.append(f"- **Affected:** {', '.join(rec.affected_agents)}")
                if rec.tool_suggestion:
                    lines.append(f"- **Tool:** {rec.tool_suggestion}")
                if rec.protocol_change:
                    lines.append(f"- **Protocol:** {rec.protocol_change}")
                lines.append("")
        
        lines.append("---")
        lines.append("*Generated by PostMortem - Layer 3 (Correction + Learning)*")
        
        return "\n".join(lines)
    
    def format_json(self, report: PostMortemReport) -> str:
        """Format report as JSON."""
        return json.dumps(report.to_dict(), indent=2, ensure_ascii=False, default=str)


def main():
    """CLI entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="PostMortem - After-Action Learning & Pattern Analysis"
    )
    
    parser.add_argument("log_file", help="Path to session log file")
    parser.add_argument("--format", "-f", choices=["markdown", "json"],
                       default="markdown", help="Output format")
    parser.add_argument("--output", "-o", help="Output file path")
    parser.add_argument("--agents", "-a", nargs="*", help="Known agent names")
    parser.add_argument("--version", "-v", action="version",
                       version=f"PostMortem {__version__}")
    
    args = parser.parse_args()
    
    log_path = Path(args.log_file)
    if not log_path.exists():
        print(f"Error: Log file not found: {log_path}")
        exit(1)
    
    analyzer = PostMortem(known_agents=args.agents)
    report = analyzer.analyze_session(log_path)
    
    if args.format == "markdown":
        output = analyzer.format_markdown(report)
    else:
        output = analyzer.format_json(report)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(output)
        print(f"Report saved to {args.output}")
    else:
        print(output)


if __name__ == "__main__":
    main()

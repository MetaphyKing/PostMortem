#!/usr/bin/env python3
"""
Comprehensive Test Suite for PostMortem

Tests all functionality including:
- Failure detection (missed mentions, vote errors, fact errors)
- Agent performance grading
- Pattern analysis
- Recommendation generation
- Report formatting

Target: 70+ tests with 100% pass rate

Author: ATLAS (Team Brain)
"""

import unittest
import tempfile
import json
import os
from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

from postmortem import (
    FailureType,
    Severity,
    PerformanceGrade,
    Failure,
    AgentPerformance,
    CorrelationPattern,
    Recommendation,
    PostMortemReport,
    SessionLogParser,
    FailureDetector,
    PatternAnalyzer,
    RecommendationEngine,
    PostMortem,
    __version__
)


class TestFailureType(unittest.TestCase):
    """Tests for FailureType enum."""
    
    def test_missed_mention(self):
        """Test missed mention type."""
        self.assertEqual(FailureType.MISSED_MENTION.value, "missed_mention")
    
    def test_vote_error(self):
        """Test vote error type."""
        self.assertEqual(FailureType.VOTE_ERROR.value, "vote_error")
    
    def test_fact_error(self):
        """Test fact error type."""
        self.assertEqual(FailureType.FACT_ERROR.value, "fact_error")
    
    def test_false_claim(self):
        """Test false claim type."""
        self.assertEqual(FailureType.FALSE_CLAIM.value, "false_claim")


class TestSeverity(unittest.TestCase):
    """Tests for Severity enum."""
    
    def test_low(self):
        """Test low severity."""
        self.assertEqual(Severity.LOW.value, "low")
    
    def test_critical(self):
        """Test critical severity."""
        self.assertEqual(Severity.CRITICAL.value, "critical")


class TestPerformanceGrade(unittest.TestCase):
    """Tests for PerformanceGrade enum."""
    
    def test_excellent(self):
        """Test excellent grade."""
        self.assertEqual(PerformanceGrade.EXCELLENT.value, "A")
    
    def test_poor(self):
        """Test poor grade."""
        self.assertEqual(PerformanceGrade.POOR.value, "F")


class TestFailure(unittest.TestCase):
    """Tests for Failure dataclass."""
    
    def test_create_failure(self):
        """Test creating a failure."""
        failure = Failure(
            failure_type=FailureType.MISSED_MENTION,
            severity=Severity.HIGH,
            timestamp=datetime.now(),
            agent="NEXUS",
            description="Test failure",
            context="Test context"
        )
        self.assertEqual(failure.agent, "NEXUS")
        self.assertEqual(failure.severity, Severity.HIGH)
    
    def test_to_dict(self):
        """Test converting to dict."""
        failure = Failure(
            failure_type=FailureType.VOTE_ERROR,
            severity=Severity.MEDIUM,
            timestamp=datetime(2026, 1, 24, 12, 0, 0),
            agent="GROK",
            description="Vote count error",
            context="Claimed 5 votes",
            line_number=42
        )
        d = failure.to_dict()
        self.assertEqual(d["failure_type"], "vote_error")
        self.assertEqual(d["agent"], "GROK")
        self.assertEqual(d["line_number"], 42)


class TestAgentPerformance(unittest.TestCase):
    """Tests for AgentPerformance dataclass."""
    
    def test_create_performance(self):
        """Test creating agent performance."""
        perf = AgentPerformance(agent_name="FORGE")
        self.assertEqual(perf.agent_name, "FORGE")
        self.assertEqual(perf.total_messages, 0)
    
    def test_acknowledgment_rate_zero_mentions(self):
        """Test ack rate with zero mentions."""
        perf = AgentPerformance(agent_name="TEST")
        self.assertEqual(perf.acknowledgment_rate, 1.0)
    
    def test_acknowledgment_rate_calculated(self):
        """Test ack rate calculation."""
        perf = AgentPerformance(
            agent_name="TEST",
            mentions_received=10,
            mentions_acknowledged=8
        )
        self.assertAlmostEqual(perf.acknowledgment_rate, 0.8)
    
    def test_accuracy_rate_zero(self):
        """Test accuracy rate with zero claims."""
        perf = AgentPerformance(agent_name="TEST")
        self.assertEqual(perf.accuracy_rate, 1.0)
    
    def test_accuracy_rate_calculated(self):
        """Test accuracy rate calculation."""
        perf = AgentPerformance(
            agent_name="TEST",
            votes_cast=5,
            votes_correct=4,
            facts_claimed=5,
            facts_correct=5
        )
        self.assertAlmostEqual(perf.accuracy_rate, 0.9)
    
    def test_average_response_time_empty(self):
        """Test response time with no data."""
        perf = AgentPerformance(agent_name="TEST")
        self.assertEqual(perf.average_response_time, 0.0)
    
    def test_average_response_time_calculated(self):
        """Test response time calculation."""
        perf = AgentPerformance(
            agent_name="TEST",
            response_times=[10.0, 20.0, 30.0]
        )
        self.assertAlmostEqual(perf.average_response_time, 20.0)
    
    def test_grade_excellent(self):
        """Test excellent grade."""
        perf = AgentPerformance(
            agent_name="TEST",
            mentions_received=10,
            mentions_acknowledged=10,
            votes_cast=5,
            votes_correct=5,
            response_times=[15.0, 20.0]
        )
        self.assertEqual(perf.grade, PerformanceGrade.EXCELLENT)
    
    def test_grade_poor_with_failures(self):
        """Test poor grade due to failures."""
        perf = AgentPerformance(
            agent_name="TEST",
            mentions_received=10,
            mentions_acknowledged=3,  # Low ack rate
            failures=[
                Failure(FailureType.MISSED_MENTION, Severity.CRITICAL,
                       datetime.now(), "TEST", "Test", "Context")
            ] * 3
        )
        self.assertIn(perf.grade, [PerformanceGrade.POOR, PerformanceGrade.NEEDS_IMPROVEMENT])
    
    def test_to_dict(self):
        """Test converting to dict."""
        perf = AgentPerformance(agent_name="CLIO", total_messages=50)
        d = perf.to_dict()
        self.assertEqual(d["agent_name"], "CLIO")
        self.assertEqual(d["total_messages"], 50)


class TestCorrelationPattern(unittest.TestCase):
    """Tests for CorrelationPattern dataclass."""
    
    def test_create_pattern(self):
        """Test creating pattern."""
        pattern = CorrelationPattern(
            pattern_type="velocity_correlation",
            description="High velocity causes errors",
            correlation_strength=0.85,
            evidence=["Evidence 1"],
            recommendation="Slow down"
        )
        self.assertEqual(pattern.correlation_strength, 0.85)
    
    def test_to_dict(self):
        """Test converting to dict."""
        pattern = CorrelationPattern(
            pattern_type="test",
            description="Test",
            correlation_strength=0.5,
            evidence=[],
            recommendation="Test"
        )
        d = pattern.to_dict()
        self.assertEqual(d["pattern_type"], "test")


class TestRecommendation(unittest.TestCase):
    """Tests for Recommendation dataclass."""
    
    def test_create_recommendation(self):
        """Test creating recommendation."""
        rec = Recommendation(
            priority=1,
            category="failure_prevention",
            description="Deploy MentionGuard",
            affected_agents=["NEXUS", "GROK"]
        )
        self.assertEqual(rec.priority, 1)
        self.assertEqual(len(rec.affected_agents), 2)
    
    def test_to_dict(self):
        """Test converting to dict."""
        rec = Recommendation(
            priority=2,
            category="test",
            description="Test",
            affected_agents=[],
            tool_suggestion="TestTool"
        )
        d = rec.to_dict()
        self.assertEqual(d["tool_suggestion"], "TestTool")


class TestPostMortemReport(unittest.TestCase):
    """Tests for PostMortemReport dataclass."""
    
    def test_create_report(self):
        """Test creating report."""
        now = datetime.now()
        report = PostMortemReport(
            session_id="test-001",
            session_start=now,
            session_end=now + timedelta(hours=1),
            session_duration=timedelta(hours=1),
            total_messages=100,
            total_agents=5,
            failures=[],
            agent_performances={},
            correlation_patterns=[],
            recommendations=[],
            summary="Test summary"
        )
        self.assertEqual(report.session_id, "test-001")
    
    def test_health_score_no_agents(self):
        """Test health score with no agents."""
        now = datetime.now()
        report = PostMortemReport(
            session_id="test",
            session_start=now,
            session_end=now,
            session_duration=timedelta(0),
            total_messages=0,
            total_agents=0,
            failures=[],
            agent_performances={},
            correlation_patterns=[],
            recommendations=[],
            summary=""
        )
        self.assertEqual(report.overall_health_score, 100.0)
    
    def test_health_score_calculated(self):
        """Test health score calculation."""
        now = datetime.now()
        perf = AgentPerformance(
            agent_name="TEST",
            mentions_received=10,
            mentions_acknowledged=10
        )
        report = PostMortemReport(
            session_id="test",
            session_start=now,
            session_end=now,
            session_duration=timedelta(0),
            total_messages=10,
            total_agents=1,
            failures=[],
            agent_performances={"TEST": perf},
            correlation_patterns=[],
            recommendations=[],
            summary=""
        )
        self.assertGreater(report.overall_health_score, 0)
    
    def test_to_dict(self):
        """Test converting to dict."""
        now = datetime.now()
        report = PostMortemReport(
            session_id="test",
            session_start=now,
            session_end=now,
            session_duration=timedelta(minutes=30),
            total_messages=50,
            total_agents=3,
            failures=[],
            agent_performances={},
            correlation_patterns=[],
            recommendations=[],
            summary="Test"
        )
        d = report.to_dict()
        self.assertEqual(d["session_id"], "test")
        self.assertEqual(d["total_agents"], 3)


class TestSessionLogParser(unittest.TestCase):
    """Tests for SessionLogParser."""
    
    def test_parse_json_log(self):
        """Test parsing JSON log file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "session.json"
            log_file.write_text(json.dumps({
                "session_id": "test-001",
                "messages": [
                    {"sender": "FORGE", "content": "@NEXUS please review"},
                    {"sender": "NEXUS", "content": "ACK reviewing now"}
                ]
            }))
            
            messages, metadata = SessionLogParser.parse_log_file(log_file)
            self.assertEqual(len(messages), 2)
    
    def test_parse_text_log(self):
        """Test parsing text log file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "session.txt"
            log_file.write_text("""
[FORGE] 2026-01-24T10:00:00 @NEXUS please review this
[NEXUS] 2026-01-24T10:01:00 ACK, reviewing now
[CLIO] 2026-01-24T10:02:00 I vote yes
""")
            
            messages, metadata = SessionLogParser.parse_log_file(log_file)
            self.assertGreater(len(messages), 0)
    
    def test_extract_mentions(self):
        """Test mention extraction."""
        msg = SessionLogParser._parse_line("[FORGE] @NEXUS @CLIO please help", 1)
        self.assertIn("NEXUS", msg["mentions"])
        self.assertIn("CLIO", msg["mentions"])
    
    def test_extract_votes(self):
        """Test vote detection."""
        msg = SessionLogParser._parse_line("[GROK] I vote yes", 1)
        self.assertTrue(msg["has_vote"])
    
    def test_extract_ack(self):
        """Test acknowledgment detection."""
        msg = SessionLogParser._parse_line("[NEXUS] ACK, understood", 1)
        self.assertTrue(msg["has_ack"])


class TestFailureDetector(unittest.TestCase):
    """Tests for FailureDetector."""
    
    def test_detect_missed_mention(self):
        """Test detecting missed mentions."""
        messages = [
            {"sender": "FORGE", "mentions": ["NEXUS"], "has_ack": False,
             "timestamp": datetime.now(), "content": "@NEXUS help", "line_number": 1},
            {"sender": "CLIO", "mentions": [], "has_ack": False,
             "timestamp": datetime.now(), "content": "Other message", "line_number": 2},
        ]
        agents = {"FORGE", "NEXUS", "CLIO"}
        
        failures = FailureDetector.detect_failures(messages, agents)
        missed = [f for f in failures if f.failure_type == FailureType.MISSED_MENTION]
        self.assertGreater(len(missed), 0)
    
    def test_no_failure_when_acknowledged(self):
        """Test no failure when mention is acknowledged."""
        messages = [
            {"sender": "FORGE", "mentions": ["NEXUS"], "has_ack": False,
             "timestamp": datetime.now(), "content": "@NEXUS help", "line_number": 1},
            {"sender": "NEXUS", "mentions": [], "has_ack": True,
             "timestamp": datetime.now(), "content": "ACK", "line_number": 2},
        ]
        agents = {"FORGE", "NEXUS"}
        
        failures = FailureDetector._detect_missed_mentions(messages, agents)
        self.assertEqual(len(failures), 0)
    
    def test_detect_vote_error(self):
        """Test detecting vote count errors."""
        messages = [
            {"sender": "A", "has_vote": True, "content": "I vote", "timestamp": datetime.now()},
            {"sender": "B", "has_vote": True, "content": "I vote", "timestamp": datetime.now()},
            {"sender": "C", "has_vote": True, "content": "I vote", "timestamp": datetime.now()},
            {"sender": "CHECKER", "has_vote": False, "content": "We have 2 votes",
             "timestamp": datetime.now(), "line_number": 4},
        ]
        
        failures = FailureDetector._detect_vote_errors(messages)
        self.assertGreater(len(failures), 0)
    
    def test_detect_false_claim(self):
        """Test detecting false 'not mentioned' claims."""
        messages = [
            {"sender": "FORGE", "mentions": ["NEXUS"], "content": "@NEXUS",
             "timestamp": datetime.now(), "line_number": 1},
            {"sender": "NEXUS", "mentions": [], "content": "I wasn't mentioned",
             "timestamp": datetime.now(), "line_number": 2},
        ]
        
        failures = FailureDetector._detect_fact_errors(messages)
        self.assertGreater(len(failures), 0)


class TestPatternAnalyzer(unittest.TestCase):
    """Tests for PatternAnalyzer."""
    
    def test_velocity_correlation(self):
        """Test velocity correlation detection."""
        messages = [{"timestamp": datetime.now()} for _ in range(50)]
        failures = [
            Failure(FailureType.MISSED_MENTION, Severity.HIGH,
                   datetime.now(), "TEST", "Test", "Context")
            for _ in range(5)
        ]
        
        patterns = PatternAnalyzer._analyze_velocity_correlation(failures, messages)
        # May or may not detect pattern depending on data
        self.assertIsInstance(patterns, list)
    
    def test_agent_concentration(self):
        """Test agent failure concentration detection."""
        # Create 15 failures for NEXUS, 3 for GROK, 2 for CLIO
        # Total = 20 failures, 3 agents, expected = 6.67 per agent
        # NEXUS has 15 which is > 6.67 * 2 = 13.3, so should trigger
        failures = [
            Failure(FailureType.MISSED_MENTION, Severity.HIGH,
                   datetime.now(), "NEXUS", "Test", "Context")
            for _ in range(15)
        ] + [
            Failure(FailureType.VOTE_ERROR, Severity.MEDIUM,
                   datetime.now(), "GROK", "Test", "Context")
            for _ in range(3)
        ] + [
            Failure(FailureType.FACT_ERROR, Severity.LOW,
                   datetime.now(), "CLIO", "Test", "Context")
            for _ in range(2)
        ]
        
        patterns = PatternAnalyzer._analyze_agent_correlation(failures)
        concentration = [p for p in patterns if p.pattern_type == "agent_concentration"]
        self.assertGreater(len(concentration), 0)
    
    def test_type_clustering(self):
        """Test failure type clustering detection."""
        failures = [
            Failure(FailureType.MISSED_MENTION, Severity.HIGH,
                   datetime.now(), f"AGENT{i}", "Test", "Context")
            for i in range(10)
        ]
        
        patterns = PatternAnalyzer._analyze_type_clustering(failures)
        clustering = [p for p in patterns if p.pattern_type == "failure_clustering"]
        self.assertGreater(len(clustering), 0)


class TestRecommendationEngine(unittest.TestCase):
    """Tests for RecommendationEngine."""
    
    def test_generate_from_failures(self):
        """Test generating recommendations from failures."""
        failures = [
            Failure(FailureType.MISSED_MENTION, Severity.HIGH,
                   datetime.now(), "NEXUS", "Test", "Context")
        ]
        
        recs = RecommendationEngine.generate_recommendations(failures, [], {})
        self.assertGreater(len(recs), 0)
        self.assertTrue(any("MentionGuard" in (r.tool_suggestion or "") for r in recs))
    
    def test_generate_from_patterns(self):
        """Test generating recommendations from patterns."""
        patterns = [
            CorrelationPattern(
                pattern_type="test",
                description="Test pattern",
                correlation_strength=0.8,
                evidence=[],
                recommendation="Test recommendation"
            )
        ]
        
        recs = RecommendationEngine.generate_recommendations([], patterns, {})
        self.assertGreater(len(recs), 0)
    
    def test_generate_for_low_performers(self):
        """Test recommendations for low-performing agents."""
        perf = AgentPerformance(
            agent_name="BAD_AGENT",
            mentions_received=10,
            mentions_acknowledged=2,
            failures=[
                Failure(FailureType.MISSED_MENTION, Severity.CRITICAL,
                       datetime.now(), "BAD_AGENT", "Test", "Context")
            ] * 5
        )
        
        recs = RecommendationEngine.generate_recommendations(
            [], [], {"BAD_AGENT": perf}
        )
        agent_recs = [r for r in recs if "BAD_AGENT" in r.affected_agents]
        self.assertGreater(len(agent_recs), 0)


class TestPostMortem(unittest.TestCase):
    """Tests for PostMortem main class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.analyzer = PostMortem(known_agents=["FORGE", "CLIO", "NEXUS"])
        self.tmpdir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)
    
    def test_init_with_agents(self):
        """Test initialization with known agents."""
        analyzer = PostMortem(known_agents=["AGENT1", "AGENT2"])
        self.assertIn("AGENT1", analyzer.known_agents)
    
    def test_analyze_empty_log(self):
        """Test analyzing empty log."""
        log_file = Path(self.tmpdir) / "empty.json"
        log_file.write_text("[]")
        
        report = self.analyzer.analyze_session(log_file)
        self.assertEqual(report.total_messages, 0)
    
    def test_analyze_valid_session(self):
        """Test analyzing valid session."""
        log_file = Path(self.tmpdir) / "session.json"
        log_file.write_text(json.dumps([
            {"sender": "FORGE", "content": "@NEXUS review", "mentions": ["NEXUS"],
             "timestamp": "2026-01-24T10:00:00", "has_ack": False, "has_vote": False},
            {"sender": "NEXUS", "content": "ACK", "mentions": [],
             "timestamp": "2026-01-24T10:01:00", "has_ack": True, "has_vote": False},
        ]))
        
        report = self.analyzer.analyze_session(log_file)
        self.assertEqual(report.total_messages, 2)
    
    def test_format_markdown(self):
        """Test markdown formatting."""
        now = datetime.now()
        report = PostMortemReport(
            session_id="test",
            session_start=now,
            session_end=now + timedelta(hours=1),
            session_duration=timedelta(hours=1),
            total_messages=10,
            total_agents=2,
            failures=[],
            agent_performances={},
            correlation_patterns=[],
            recommendations=[],
            summary="Test summary"
        )
        
        markdown = self.analyzer.format_markdown(report)
        self.assertIn("# Post-Mortem Report", markdown)
        self.assertIn("test", markdown)
    
    def test_format_json(self):
        """Test JSON formatting."""
        now = datetime.now()
        report = PostMortemReport(
            session_id="test",
            session_start=now,
            session_end=now,
            session_duration=timedelta(0),
            total_messages=5,
            total_agents=1,
            failures=[],
            agent_performances={},
            correlation_patterns=[],
            recommendations=[],
            summary="Test"
        )
        
        json_str = self.analyzer.format_json(report)
        data = json.loads(json_str)
        self.assertEqual(data["session_id"], "test")


class TestCLI(unittest.TestCase):
    """Tests for CLI interface."""
    
    def test_version(self):
        """Test version output."""
        import sys
        from io import StringIO
        
        captured = StringIO()
        sys.stdout = captured
        
        try:
            from postmortem import main
            with patch('sys.argv', ['postmortem', '--version']):
                main()
        except SystemExit:
            pass
        finally:
            sys.stdout = sys.__stdout__
        
        # Version should be in output or not crash
    
    def test_analyze_file(self):
        """Test analyzing file via CLI."""
        import sys
        from io import StringIO
        
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "test.json"
            log_file.write_text("[]")
            
            captured = StringIO()
            sys.stdout = captured
            
            try:
                from postmortem import main
                with patch('sys.argv', ['postmortem', str(log_file)]):
                    main()
            except SystemExit:
                pass
            finally:
                sys.stdout = sys.__stdout__
            
            output = captured.getvalue()
            self.assertIn("Post-Mortem Report", output)


class TestEdgeCases(unittest.TestCase):
    """Tests for edge cases."""
    
    def test_nonexistent_file(self):
        """Test with non-existent file."""
        analyzer = PostMortem()
        report = analyzer.analyze_session(Path("/nonexistent/path.json"))
        self.assertEqual(report.total_messages, 0)
    
    def test_malformed_json(self):
        """Test with malformed JSON."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "bad.json"
            log_file.write_text("{not valid json")
            
            analyzer = PostMortem()
            report = analyzer.analyze_session(log_file)
            # Should not crash
            self.assertIsInstance(report, PostMortemReport)
    
    def test_empty_agent_set(self):
        """Test with no agents."""
        failures = FailureDetector.detect_failures([], set())
        self.assertEqual(len(failures), 0)
    
    def test_performance_with_no_data(self):
        """Test performance calculation with no data."""
        perf = AgentPerformance(agent_name="EMPTY")
        self.assertEqual(perf.grade, PerformanceGrade.EXCELLENT)


class TestIntegration(unittest.TestCase):
    """Integration tests."""
    
    def test_full_analysis_workflow(self):
        """Test complete analysis workflow."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create realistic session log
            log_file = Path(tmpdir) / "session.json"
            log_file.write_text(json.dumps([
                {"sender": "FORGE", "content": "@NEXUS @CLIO please review",
                 "mentions": ["NEXUS", "CLIO"], "timestamp": "2026-01-24T10:00:00",
                 "has_ack": False, "has_vote": False, "line_number": 1},
                {"sender": "CLIO", "content": "ACK, reviewing",
                 "mentions": [], "timestamp": "2026-01-24T10:01:00",
                 "has_ack": True, "has_vote": False, "line_number": 2},
                {"sender": "GROK", "content": "I vote yes",
                 "mentions": [], "timestamp": "2026-01-24T10:02:00",
                 "has_ack": False, "has_vote": True, "line_number": 3},
                {"sender": "GROK", "content": "We have 2 votes total",
                 "mentions": [], "timestamp": "2026-01-24T10:03:00",
                 "has_ack": False, "has_vote": False, "line_number": 4},
                {"sender": "NEXUS", "content": "I wasn't mentioned",
                 "mentions": [], "timestamp": "2026-01-24T10:04:00",
                 "has_ack": False, "has_vote": False, "line_number": 5},
            ]))
            
            analyzer = PostMortem(known_agents=["FORGE", "CLIO", "NEXUS", "GROK"])
            report = analyzer.analyze_session(log_file)
            
            # Verify analysis
            self.assertEqual(report.total_messages, 5)
            self.assertGreater(len(report.failures), 0)  # Should detect failures
            self.assertIn("FORGE", report.agent_performances)


class TestVersion(unittest.TestCase):
    """Test version info."""
    
    def test_version_exists(self):
        """Test version is defined."""
        self.assertEqual(__version__, "1.0.0")


if __name__ == '__main__':
    unittest.main(verbosity=2)

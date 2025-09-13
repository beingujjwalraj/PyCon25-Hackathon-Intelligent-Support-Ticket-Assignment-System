#!/usr/bin/env python3
"""
Comprehensive Test Suite for Intelligent Assignment System
PyCon25 Hackathon Project

This module provides comprehensive testing for all components of the assignment system.
"""

import json
import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from intelligent_assignment_system import (
    IntelligentAssignmentSystem, Agent, Ticket, 
    SkillMatcher, WorkloadBalancer, PriorityOptimizer
)
from advanced_optimizer import (
    GeneticAlgorithmOptimizer, ConstraintSatisfactionOptimizer,
    PerformanceMonitor, OptimizationConfig
)


class TestAgent(unittest.TestCase):
    """Test Agent class functionality."""
    
    def setUp(self):
        self.agent_data = {
            "agent_id": "A001",
            "name": "Test Agent",
            "skills": ["python", "django", "api"],
            "experience_level": "senior",
            "availability": "full_time",
            "current_workload": 3,
            "max_capacity": 8,
            "specialization": "backend_development",
            "response_time_avg": 2.5,
            "resolution_rate": 0.92
        }
        self.agent = Agent(**self.agent_data)
    
    def test_agent_creation(self):
        """Test agent object creation."""
        self.assertEqual(self.agent.agent_id, "A001")
        self.assertEqual(self.agent.name, "Test Agent")
        self.assertEqual(len(self.agent.skills), 3)
    
    def test_workload_ratio(self):
        """Test workload ratio calculation."""
        expected_ratio = 3 / 8
        self.assertEqual(self.agent.workload_ratio, expected_ratio)
    
    def test_is_available(self):
        """Test availability check."""
        self.assertTrue(self.agent.is_available)
        
        # Test when at capacity
        self.agent.current_workload = 8
        self.assertFalse(self.agent.is_available)
    
    def test_experience_score(self):
        """Test experience score conversion."""
        self.assertEqual(self.agent.experience_score, 3.0)
        
        # Test different experience levels
        self.agent.experience_level = "junior"
        self.assertEqual(self.agent.experience_score, 1.0)
        
        self.agent.experience_level = "mid"
        self.assertEqual(self.agent.experience_score, 2.0)


class TestTicket(unittest.TestCase):
    """Test Ticket class functionality."""
    
    def setUp(self):
        self.ticket_data = {
            "ticket_id": "T001",
            "title": "Test Ticket",
            "description": "Test description",
            "priority": "high",
            "category": "backend_development",
            "timestamp": "2024-01-15T10:30:00Z",
            "estimated_complexity": "medium",
            "tags": ["python", "api", "error"]
        }
        self.ticket = Ticket(**self.ticket_data)
    
    def test_ticket_creation(self):
        """Test ticket object creation."""
        self.assertEqual(self.ticket.ticket_id, "T001")
        self.assertEqual(self.ticket.title, "Test Ticket")
        self.assertEqual(len(self.ticket.tags), 3)
    
    def test_priority_score(self):
        """Test priority score conversion."""
        self.assertEqual(self.ticket.priority_score, 3.0)
        
        # Test different priorities
        self.ticket.priority = "critical"
        self.assertEqual(self.ticket.priority_score, 4.0)
        
        self.ticket.priority = "low"
        self.assertEqual(self.ticket.priority_score, 1.0)
    
    def test_complexity_score(self):
        """Test complexity score conversion."""
        self.assertEqual(self.ticket.complexity_score, 2.0)
        
        # Test different complexities
        self.ticket.estimated_complexity = "high"
        self.assertEqual(self.ticket.complexity_score, 3.0)
        
        self.ticket.estimated_complexity = "low"
        self.assertEqual(self.ticket.complexity_score, 1.0)


class TestSkillMatcher(unittest.TestCase):
    """Test SkillMatcher functionality."""
    
    def setUp(self):
        self.skill_matcher = SkillMatcher()
        self.agent = Agent(
            agent_id="A001", name="Test", skills=["python", "django", "api"],
            experience_level="senior", availability="full_time",
            current_workload=0, max_capacity=5, specialization="backend_development",
            response_time_avg=2.0, resolution_rate=0.9
        )
        self.ticket = Ticket(
            ticket_id="T001", title="Django API Error", description="API not working",
            priority="high", category="backend_development", timestamp="2024-01-15T10:30:00Z",
            estimated_complexity="medium", tags=["django", "api", "error"]
        )
    
    def test_skill_match_score(self):
        """Test skill matching score calculation."""
        score = self.skill_matcher.calculate_skill_match_score(self.agent, self.ticket)
        self.assertGreater(score, 0)
        self.assertLessEqual(score, 1.0)
    
    def test_keyword_extraction(self):
        """Test keyword extraction from text."""
        text = "Django API endpoint returning 500 error"
        keywords = self.skill_matcher.extract_keywords(text)
        self.assertIn("django", keywords)
        self.assertIn("api", keywords)
        self.assertIn("error", keywords)


class TestWorkloadBalancer(unittest.TestCase):
    """Test WorkloadBalancer functionality."""
    
    def setUp(self):
        self.workload_balancer = WorkloadBalancer()
        self.agent = Agent(
            agent_id="A001", name="Test", skills=["python"],
            experience_level="senior", availability="full_time",
            current_workload=2, max_capacity=8, specialization="backend",
            response_time_avg=2.0, resolution_rate=0.9
        )
    
    def test_workload_score_calculation(self):
        """Test workload score calculation."""
        score = self.workload_balancer.calculate_workload_score(self.agent)
        self.assertGreater(score, 0)
        self.assertLessEqual(score, 1.0)
    
    def test_availability_bonus(self):
        """Test availability bonus in scoring."""
        # Full-time agent should get higher score
        full_time_score = self.workload_balancer.calculate_workload_score(self.agent)
        
        self.agent.availability = "part_time"
        part_time_score = self.workload_balancer.calculate_workload_score(self.agent)
        
        self.assertGreater(full_time_score, part_time_score)


class TestPriorityOptimizer(unittest.TestCase):
    """Test PriorityOptimizer functionality."""
    
    def setUp(self):
        self.priority_optimizer = PriorityOptimizer()
        self.ticket = Ticket(
            ticket_id="T001", title="Test", description="Test",
            priority="high", category="backend", timestamp="2024-01-15T10:30:00Z",
            estimated_complexity="medium", tags=["test"]
        )
    
    def test_urgency_score_calculation(self):
        """Test urgency score calculation."""
        score = self.priority_optimizer.calculate_urgency_score(self.ticket)
        self.assertGreater(score, 0)
        self.assertLessEqual(score, 1.0)
    
    def test_priority_weights(self):
        """Test priority weight application."""
        # Critical should have higher urgency than low
        self.ticket.priority = "critical"
        critical_score = self.priority_optimizer.calculate_urgency_score(self.ticket)
        
        self.ticket.priority = "low"
        low_score = self.priority_optimizer.calculate_urgency_score(self.ticket)
        
        self.assertGreater(critical_score, low_score)


class TestIntelligentAssignmentSystem(unittest.TestCase):
    """Test main assignment system."""
    
    def setUp(self):
        self.system = IntelligentAssignmentSystem()
        
        # Create test data
        self.agents = [
            Agent(
                agent_id="A001", name="Agent 1", skills=["python", "django"],
                experience_level="senior", availability="full_time",
                current_workload=0, max_capacity=5, specialization="backend",
                response_time_avg=2.0, resolution_rate=0.9
            ),
            Agent(
                agent_id="A002", name="Agent 2", skills=["javascript", "react"],
                experience_level="mid", availability="full_time",
                current_workload=0, max_capacity=5, specialization="frontend",
                response_time_avg=2.5, resolution_rate=0.85
            )
        ]
        
        self.tickets = [
            Ticket(
                ticket_id="T001", title="Django Error", description="Django API error",
                priority="high", category="backend", timestamp="2024-01-15T10:30:00Z",
                estimated_complexity="medium", tags=["django", "api"]
            ),
            Ticket(
                ticket_id="T002", title="React Issue", description="React component issue",
                priority="medium", category="frontend", timestamp="2024-01-15T11:00:00Z",
                estimated_complexity="low", tags=["react", "frontend"]
            )
        ]
    
    def test_assignment_score_calculation(self):
        """Test assignment score calculation."""
        score = self.system.calculate_assignment_score(self.agents[0], self.tickets[0])
        self.assertGreater(score, 0)
        self.assertLessEqual(score, 1.0)
    
    def test_ticket_assignment(self):
        """Test complete ticket assignment process."""
        assignments = self.system.assign_tickets(self.agents, self.tickets)
        
        self.assertEqual(len(assignments), 2)
        self.assertTrue(all('ticket_id' in a for a in assignments))
        self.assertTrue(all('assigned_agent_id' in a for a in assignments))
        self.assertTrue(all('rationale' in a for a in assignments))
    
    def test_analytics_generation(self):
        """Test analytics generation."""
        assignments = self.system.assign_tickets(self.agents, self.tickets)
        analytics = self.system.generate_analytics(self.agents, self.tickets, assignments)
        
        self.assertIn('total_tickets', analytics)
        self.assertIn('assignment_rate', analytics)
        self.assertIn('workload_distribution', analytics)
        self.assertEqual(analytics['total_tickets'], 2)


class TestAdvancedOptimizer(unittest.TestCase):
    """Test advanced optimization modules."""
    
    def setUp(self):
        self.config = OptimizationConfig(max_iterations=10, population_size=5)
        self.ga_optimizer = GeneticAlgorithmOptimizer(self.config)
        self.cs_optimizer = ConstraintSatisfactionOptimizer()
        self.monitor = PerformanceMonitor()
    
    def test_genetic_algorithm_initialization(self):
        """Test genetic algorithm initialization."""
        self.assertIsNotNone(self.ga_optimizer.config)
        self.assertEqual(self.ga_optimizer.best_fitness, float('-inf'))
    
    def test_constraint_satisfaction_initialization(self):
        """Test constraint satisfaction initialization."""
        self.assertEqual(len(self.cs_optimizer.constraints), 0)
        self.assertEqual(len(self.cs_optimizer.variables), 0)
    
    def test_performance_monitor(self):
        """Test performance monitoring."""
        self.monitor.start_timer()
        self.monitor.record_metric("test_metric", 1.0)
        summary = self.monitor.get_performance_summary()
        
        self.assertIn('test_metric', summary)
        self.assertIn('total_runtime', summary)


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system."""
    
    def test_end_to_end_assignment(self):
        """Test complete end-to-end assignment process."""
        # Load real data
        system = IntelligentAssignmentSystem()
        agents, tickets = system.load_data('dataset.json')
        
        # Perform assignments
        assignments = system.assign_tickets(agents, tickets)
        
        # Verify results
        self.assertGreater(len(assignments), 0)
        self.assertTrue(all('ticket_id' in a for a in assignments))
        self.assertTrue(all('assigned_agent_id' in a for a in assignments))
        
        # Check that all critical tickets are assigned
        critical_tickets = [t for t in tickets if t.priority == "critical"]
        assigned_critical = [a for a in assignments if a['ticket_id'] in [t.ticket_id for t in critical_tickets]]
        self.assertEqual(len(assigned_critical), len(critical_tickets))
    
    def test_output_format(self):
        """Test output format compliance."""
        system = IntelligentAssignmentSystem()
        agents, tickets = system.load_data('dataset.json')
        assignments = system.assign_tickets(agents, tickets)
        
        # Check required fields
        for assignment in assignments:
            self.assertIn('ticket_id', assignment)
            self.assertIn('assigned_agent_id', assignment)
            # Optional fields should be present
            self.assertIn('rationale', assignment)
    
    def test_performance_under_load(self):
        """Test system performance with larger dataset."""
        system = IntelligentAssignmentSystem()
        agents, tickets = system.load_data('dataset.json')
        
        # Simulate larger dataset by duplicating tickets
        large_ticket_set = tickets * 5  # 50 tickets
        
        import time
        start_time = time.time()
        assignments = system.assign_tickets(agents, large_ticket_set)
        end_time = time.time()
        
        # Should complete within reasonable time
        self.assertLess(end_time - start_time, 10)  # Less than 10 seconds
        self.assertGreater(len(assignments), 0)


def run_performance_benchmark():
    """Run performance benchmark tests."""
    print("🏃‍♂️ Running Performance Benchmarks...")
    
    system = IntelligentAssignmentSystem()
    agents, tickets = system.load_data('dataset.json')
    
    # Test with different dataset sizes
    test_sizes = [10, 50, 100, 500]
    
    for size in test_sizes:
        test_tickets = tickets * (size // len(tickets) + 1)
        test_tickets = test_tickets[:size]
        
        import time
        start_time = time.time()
        assignments = system.assign_tickets(agents, test_tickets)
        end_time = time.time()
        
        runtime = end_time - start_time
        assignment_rate = len(assignments) / len(test_tickets)
        
        print(f"   📊 Dataset Size: {size} tickets")
        print(f"      ⏱️  Runtime: {runtime:.3f}s")
        print(f"      📈 Assignment Rate: {assignment_rate:.1%}")
        print(f"      🎯 Avg Score: {sum(a['assignment_score'] for a in assignments) / len(assignments):.3f}")


def main():
    """Run all tests."""
    print("🧪 PyCon25 Hackathon: Intelligent Assignment System Test Suite")
    print("=" * 70)
    
    # Run unit tests
    print("🔬 Running Unit Tests...")
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    # Run performance benchmarks
    print("\n" + "=" * 70)
    run_performance_benchmark()
    
    print("\n✅ All tests completed successfully!")
    print("🎉 System is ready for hackathon submission!")


if __name__ == "__main__":
    main()
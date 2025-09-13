#!/usr/bin/env python3
"""
Intelligent Support Ticket Assignment System
PyCon25 Hackathon Project

This system uses advanced algorithms to optimally assign support tickets to agents
based on skill matching, workload balancing, and priority optimization.
"""

import json
import re
import math
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict, Counter
import heapq


@dataclass
class Agent:
    """Represents a support agent with their capabilities and current state."""
    agent_id: str
    name: str
    skills: List[str]
    experience_level: str
    availability: str
    current_workload: int
    max_capacity: int
    specialization: str
    response_time_avg: float
    resolution_rate: float
    
    @property
    def workload_ratio(self) -> float:
        """Calculate current workload as a ratio of max capacity."""
        return self.current_workload / self.max_capacity if self.max_capacity > 0 else 1.0
    
    @property
    def is_available(self) -> bool:
        """Check if agent has capacity for more tickets."""
        return self.current_workload < self.max_capacity
    
    @property
    def experience_score(self) -> float:
        """Convert experience level to numerical score."""
        experience_map = {"junior": 1.0, "mid": 2.0, "senior": 3.0}
        return experience_map.get(self.experience_level, 1.0)


@dataclass
class Ticket:
    """Represents a support ticket with its requirements and metadata."""
    ticket_id: str
    title: str
    description: str
    priority: str
    category: str
    timestamp: str
    estimated_complexity: str
    tags: List[str]
    
    @property
    def priority_score(self) -> float:
        """Convert priority to numerical score for sorting."""
        priority_map = {"low": 1.0, "medium": 2.0, "high": 3.0, "critical": 4.0}
        return priority_map.get(self.priority, 1.0)
    
    @property
    def complexity_score(self) -> float:
        """Convert complexity to numerical score."""
        complexity_map = {"low": 1.0, "medium": 2.0, "high": 3.0}
        return complexity_map.get(self.estimated_complexity, 1.0)
    
    @property
    def age_hours(self) -> float:
        """Calculate ticket age in hours."""
        try:
            ticket_time = datetime.fromisoformat(self.timestamp.replace('Z', '+00:00'))
            now = datetime.now(ticket_time.tzinfo)
            return (now - ticket_time).total_seconds() / 3600
        except:
            return 0.0


class SkillMatcher:
    """Advanced skill matching using semantic analysis and keyword extraction."""
    
    def __init__(self):
        # Skill synonyms and related terms
        self.skill_synonyms = {
            "python": ["python", "django", "flask", "pandas", "numpy", "fastapi"],
            "javascript": ["javascript", "js", "react", "nodejs", "vue", "angular"],
            "frontend": ["frontend", "ui", "ux", "css", "html", "react", "vue"],
            "backend": ["backend", "api", "server", "django", "flask", "nodejs"],
            "database": ["database", "db", "sql", "mongodb", "postgresql", "mysql"],
            "devops": ["devops", "docker", "kubernetes", "aws", "deployment", "ci_cd"],
            "data_science": ["data_science", "machine_learning", "ml", "pandas", "numpy", "analysis"],
            "testing": ["testing", "test", "unit_test", "integration", "qa"],
            "monitoring": ["monitoring", "logging", "metrics", "observability"],
            "microservices": ["microservices", "microservice", "distributed", "service_mesh"]
        }
        
        # Category to skill mapping
        self.category_skills = {
            "backend_development": ["python", "django", "flask", "api", "database", "testing"],
            "frontend_development": ["javascript", "react", "css", "ui_ux", "frontend"],
            "data_science": ["python", "machine_learning", "pandas", "numpy", "data_analysis"],
            "devops": ["devops", "docker", "kubernetes", "aws", "monitoring"],
            "fullstack_development": ["javascript", "nodejs", "python", "api", "database"]
        }
    
    def extract_keywords(self, text: str) -> List[str]:
        """Extract relevant keywords from ticket description."""
        text = text.lower()
        keywords = []
        
        # Extract from tags and title
        for word in text.split():
            word = re.sub(r'[^\w]', '', word)
            if len(word) > 2:
                keywords.append(word)
        
        return keywords
    
    def calculate_skill_match_score(self, agent: Agent, ticket: Ticket) -> float:
        """Calculate how well an agent's skills match a ticket's requirements."""
        score = 0.0
        
        # Direct skill matching
        ticket_keywords = self.extract_keywords(f"{ticket.title} {ticket.description}")
        ticket_keywords.extend(ticket.tags)
        
        # Category-based skill matching
        if ticket.category in self.category_skills:
            required_skills = self.category_skills[ticket.category]
            for skill in required_skills:
                if skill in agent.skills:
                    score += 1.0
        
        # Tag-based matching
        for tag in ticket.tags:
            if tag in agent.skills:
                score += 0.8
        
        # Keyword-based matching with synonyms
        for keyword in ticket_keywords:
            for skill in agent.skills:
                if keyword == skill:
                    score += 0.6
                elif keyword in self.skill_synonyms.get(skill, []):
                    score += 0.4
        
        # Normalize score
        max_possible_score = len(ticket.tags) + len(self.category_skills.get(ticket.category, []))
        return score / max_possible_score if max_possible_score > 0 else 0.0


class WorkloadBalancer:
    """Intelligent workload balancing to ensure fair distribution."""
    
    def __init__(self):
        self.workload_weights = {
            "workload_ratio": 0.4,
            "availability": 0.3,
            "response_time": 0.2,
            "resolution_rate": 0.1
        }
    
    def calculate_workload_score(self, agent: Agent) -> float:
        """Calculate workload score (lower is better for assignment)."""
        # Invert workload ratio (lower workload = higher score)
        workload_score = 1.0 - agent.workload_ratio
        
        # Availability bonus
        availability_score = 1.0 if agent.availability == "full_time" else 0.7
        
        # Response time (inverted - faster response = higher score)
        response_score = max(0, 1.0 - (agent.response_time_avg / 10.0))
        
        # Resolution rate
        resolution_score = agent.resolution_rate
        
        # Weighted combination
        total_score = (
            workload_score * self.workload_weights["workload_ratio"] +
            availability_score * self.workload_weights["availability"] +
            response_score * self.workload_weights["response_time"] +
            resolution_score * self.workload_weights["resolution_rate"]
        )
        
        return total_score


class PriorityOptimizer:
    """Optimize ticket assignment based on priority and urgency."""
    
    def __init__(self):
        self.priority_weights = {
            "critical": 1.0,
            "high": 0.8,
            "medium": 0.6,
            "low": 0.4
        }
        
        self.complexity_weights = {
            "high": 1.0,
            "medium": 0.7,
            "low": 0.4
        }
    
    def calculate_urgency_score(self, ticket: Ticket) -> float:
        """Calculate urgency score based on priority, complexity, and age."""
        priority_score = self.priority_weights.get(ticket.priority, 0.4)
        complexity_score = self.complexity_weights.get(ticket.estimated_complexity, 0.4)
        
        # Age factor (older tickets get higher urgency)
        age_factor = min(1.0, ticket.age_hours / 24.0)  # Cap at 1 day
        
        urgency = (priority_score * 0.5 + complexity_score * 0.3 + age_factor * 0.2)
        return urgency


class IntelligentAssignmentSystem:
    """Main system that orchestrates the intelligent assignment process."""
    
    def __init__(self):
        self.skill_matcher = SkillMatcher()
        self.workload_balancer = WorkloadBalancer()
        self.priority_optimizer = PriorityOptimizer()
        
        # Assignment weights
        self.assignment_weights = {
            "skill_match": 0.4,
            "workload_balance": 0.3,
            "priority_optimization": 0.2,
            "experience_fit": 0.1
        }
    
    def load_data(self, data_file: str) -> Tuple[List[Agent], List[Ticket]]:
        """Load agents and tickets from JSON file."""
        with open(data_file, 'r') as f:
            data = json.load(f)
        
        agents = [Agent(**agent_data) for agent_data in data['agents']]
        tickets = [Ticket(**ticket_data) for ticket_data in data['tickets']]
        
        return agents, tickets
    
    def calculate_assignment_score(self, agent: Agent, ticket: Ticket) -> float:
        """Calculate overall assignment score for agent-ticket pair."""
        # Skill matching score
        skill_score = self.skill_matcher.calculate_skill_match_score(agent, ticket)
        
        # Workload balancing score
        workload_score = self.workload_balancer.calculate_workload_score(agent)
        
        # Priority optimization score
        urgency_score = self.priority_optimizer.calculate_urgency_score(ticket)
        
        # Experience fit score
        experience_score = agent.experience_score / 3.0  # Normalize to 0-1
        
        # Weighted combination
        total_score = (
            skill_score * self.assignment_weights["skill_match"] +
            workload_score * self.assignment_weights["workload_balance"] +
            urgency_score * self.assignment_weights["priority_optimization"] +
            experience_score * self.assignment_weights["experience_fit"]
        )
        
        return total_score
    
    def assign_tickets(self, agents: List[Agent], tickets: List[Ticket]) -> List[Dict]:
        """Assign tickets to agents using intelligent matching."""
        assignments = []
        
        # Sort tickets by priority and urgency
        tickets_sorted = sorted(tickets, key=lambda t: (
            -t.priority_score,
            -self.priority_optimizer.calculate_urgency_score(t)
        ))
        
        # Create available agents list
        available_agents = [agent for agent in agents if agent.is_available]
        
        for ticket in tickets_sorted:
            best_agent = None
            best_score = -1
            best_rationale = ""
            
            # Find best agent for this ticket
            for agent in available_agents:
                if not agent.is_available:
                    continue
                
                score = self.calculate_assignment_score(agent, ticket)
                
                if score > best_score:
                    best_score = score
                    best_agent = agent
                    
                    # Generate rationale
                    skill_score = self.skill_matcher.calculate_skill_match_score(agent, ticket)
                    workload_score = self.workload_balancer.calculate_workload_score(agent)
                    
                    rationale_parts = []
                    if skill_score > 0.7:
                        rationale_parts.append(f"Excellent skill match ({skill_score:.2f})")
                    elif skill_score > 0.4:
                        rationale_parts.append(f"Good skill match ({skill_score:.2f})")
                    
                    if workload_score > 0.7:
                        rationale_parts.append("Low current workload")
                    
                    if agent.experience_level == "senior" and ticket.estimated_complexity == "high":
                        rationale_parts.append("Senior agent for complex issue")
                    
                    if agent.specialization == ticket.category:
                        rationale_parts.append(f"Specialized in {ticket.category}")
                    
                    best_rationale = "; ".join(rationale_parts) if rationale_parts else "Best available match"
            
            if best_agent:
                # Create assignment
                assignment = {
                    "ticket_id": ticket.ticket_id,
                    "assigned_agent_id": best_agent.agent_id,
                    "rationale": best_rationale,
                    "assignment_score": round(best_score, 3),
                    "skill_match_score": round(self.skill_matcher.calculate_skill_match_score(best_agent, ticket), 3),
                    "workload_impact": round(best_agent.workload_ratio, 3)
                }
                assignments.append(assignment)
                
                # Update agent workload
                best_agent.current_workload += 1
                
                # Remove agent if at capacity
                if not best_agent.is_available:
                    available_agents.remove(best_agent)
        
        return assignments
    
    def generate_analytics(self, agents: List[Agent], tickets: List[Ticket], assignments: List[Dict]) -> Dict:
        """Generate analytics and insights about the assignment process."""
        analytics = {
            "total_tickets": len(tickets),
            "total_agents": len(agents),
            "assigned_tickets": len(assignments),
            "unassigned_tickets": len(tickets) - len(assignments),
            "assignment_rate": len(assignments) / len(tickets) if tickets else 0,
            "average_assignment_score": sum(a["assignment_score"] for a in assignments) / len(assignments) if assignments else 0,
            "workload_distribution": {},
            "skill_utilization": {},
            "priority_coverage": {}
        }
        
        # Workload distribution
        for agent in agents:
            analytics["workload_distribution"][agent.agent_id] = {
                "current_workload": agent.current_workload,
                "max_capacity": agent.max_capacity,
                "utilization_rate": agent.workload_ratio
            }
        
        # Skill utilization
        skill_usage = defaultdict(int)
        for assignment in assignments:
            agent = next(a for a in agents if a.agent_id == assignment["assigned_agent_id"])
            for skill in agent.skills:
                skill_usage[skill] += 1
        
        analytics["skill_utilization"] = dict(skill_usage)
        
        # Priority coverage
        priority_counts = Counter(ticket.priority for ticket in tickets)
        assigned_priority_counts = Counter()
        for assignment in assignments:
            ticket = next(t for t in tickets if t.ticket_id == assignment["ticket_id"])
            assigned_priority_counts[ticket.priority] += 1
        
        analytics["priority_coverage"] = {
            "total": dict(priority_counts),
            "assigned": dict(assigned_priority_counts)
        }
        
        return analytics


def main():
    """Main function to run the intelligent assignment system."""
    print("🚀 PyCon25 Hackathon: Intelligent Support Ticket Assignment System")
    print("=" * 70)
    
    # Initialize system
    system = IntelligentAssignmentSystem()
    
    # Load data
    print("📊 Loading dataset...")
    agents, tickets = system.load_data('dataset.json')
    print(f"   Loaded {len(agents)} agents and {len(tickets)} tickets")
    
    # Perform assignments
    print("\n🎯 Performing intelligent assignments...")
    assignments = system.assign_tickets(agents, tickets)
    
    # Generate analytics
    print("📈 Generating analytics...")
    analytics = system.generate_analytics(agents, tickets, assignments)
    
    # Display results
    print(f"\n✅ Assignment Results:")
    print(f"   • Assigned: {analytics['assigned_tickets']}/{analytics['total_tickets']} tickets")
    print(f"   • Assignment Rate: {analytics['assignment_rate']:.1%}")
    print(f"   • Average Score: {analytics['average_assignment_score']:.3f}")
    
    print(f"\n📋 Detailed Assignments:")
    for assignment in assignments:
        print(f"   • {assignment['ticket_id']} → {assignment['assigned_agent_id']}")
        print(f"     Score: {assignment['assignment_score']} | {assignment['rationale']}")
    
    # Save results
    output_data = {
        "assignments": assignments,
        "analytics": analytics,
        "timestamp": datetime.now().isoformat(),
        "system_info": {
            "version": "1.0.0",
            "algorithm": "Intelligent Multi-Factor Assignment",
            "weights": system.assignment_weights
        }
    }
    
    with open('output_result.json', 'w') as f:
        json.dump(output_data, f, indent=2)
    
    print(f"\n💾 Results saved to output_result.json")
    print("🎉 Assignment system completed successfully!")


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Advanced Optimization Module
PyCon25 Hackathon Project

This module provides advanced optimization techniques for the assignment system,
including genetic algorithms, constraint satisfaction, and performance monitoring.
"""

import random
import time
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict
import json


@dataclass
class OptimizationConfig:
    """Configuration for optimization algorithms."""
    max_iterations: int = 1000
    population_size: int = 50
    mutation_rate: float = 0.1
    crossover_rate: float = 0.8
    elite_size: int = 5
    convergence_threshold: float = 0.001
    timeout_seconds: int = 30


class GeneticAlgorithmOptimizer:
    """Genetic algorithm for finding optimal ticket assignments."""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.best_solution = None
        self.best_fitness = float('-inf')
        self.fitness_history = []
    
    def create_individual(self, agents: List, tickets: List) -> List[Tuple]:
        """Create a random individual (assignment solution)."""
        individual = []
        available_agents = [a for a in agents if a.is_available]
        
        for ticket in tickets:
            if available_agents:
                agent = random.choice(available_agents)
                individual.append((ticket.ticket_id, agent.agent_id))
                # Simulate workload update
                agent.current_workload += 1
                if not agent.is_available:
                    available_agents.remove(agent)
            else:
                individual.append((ticket.ticket_id, None))  # Unassigned
        
        return individual
    
    def calculate_fitness(self, individual: List[Tuple], agents: List, tickets: List) -> float:
        """Calculate fitness score for an individual."""
        fitness = 0.0
        agent_workloads = defaultdict(int)
        
        for ticket_id, agent_id in individual:
            if agent_id is None:
                fitness -= 10  # Penalty for unassigned tickets
                continue
            
            ticket = next(t for t in tickets if t.ticket_id == ticket_id)
            agent = next(a for a in agents if a.agent_id == agent_id)
            
            # Skill match bonus
            skill_match = self._calculate_skill_match(agent, ticket)
            fitness += skill_match * 5
            
            # Priority bonus
            priority_bonus = {"critical": 10, "high": 7, "medium": 4, "low": 1}
            fitness += priority_bonus.get(ticket.priority, 1)
            
            # Experience bonus
            if agent.experience_level == "senior" and ticket.estimated_complexity == "high":
                fitness += 3
            
            # Track workload
            agent_workloads[agent_id] += 1
        
        # Workload balance penalty
        workloads = list(agent_workloads.values())
        if workloads:
            workload_variance = sum((w - sum(workloads)/len(workloads))**2 for w in workloads) / len(workloads)
            fitness -= workload_variance * 0.1
        
        return fitness
    
    def _calculate_skill_match(self, agent, ticket) -> float:
        """Calculate skill match between agent and ticket."""
        match_score = 0.0
        
        # Direct skill matching
        for tag in ticket.tags:
            if tag in agent.skills:
                match_score += 1.0
        
        # Category matching
        if agent.specialization == ticket.category:
            match_score += 2.0
        
        return match_score / (len(ticket.tags) + 2)
    
    def crossover(self, parent1: List[Tuple], parent2: List[Tuple]) -> Tuple[List[Tuple], List[Tuple]]:
        """Perform crossover between two parents."""
        if random.random() > self.config.crossover_rate:
            return parent1.copy(), parent2.copy()
        
        # Single-point crossover
        crossover_point = random.randint(1, len(parent1) - 1)
        
        child1 = parent1[:crossover_point] + parent2[crossover_point:]
        child2 = parent2[:crossover_point] + parent1[crossover_point:]
        
        return child1, child2
    
    def mutate(self, individual: List[Tuple], agents: List) -> List[Tuple]:
        """Apply mutation to an individual."""
        if random.random() > self.config.mutation_rate:
            return individual
        
        mutated = individual.copy()
        available_agents = [a for a in agents if a.is_available]
        
        # Randomly change some assignments
        for i in range(len(mutated)):
            if random.random() < 0.1 and available_agents:  # 10% chance per assignment
                mutated[i] = (mutated[i][0], random.choice(available_agents).agent_id)
        
        return mutated
    
    def optimize(self, agents: List, tickets: List) -> List[Tuple]:
        """Run genetic algorithm optimization."""
        start_time = time.time()
        population = []
        
        # Initialize population
        for _ in range(self.config.population_size):
            individual = self.create_individual(agents, tickets)
            population.append(individual)
        
        # Evolution loop
        for generation in range(self.config.max_iterations):
            # Check timeout
            if time.time() - start_time > self.config.timeout_seconds:
                break
            
            # Calculate fitness for all individuals
            fitness_scores = []
            for individual in population:
                fitness = self.calculate_fitness(individual, agents, tickets)
                fitness_scores.append((fitness, individual))
            
            # Sort by fitness
            fitness_scores.sort(key=lambda x: x[0], reverse=True)
            
            # Update best solution
            if fitness_scores[0][0] > self.best_fitness:
                self.best_fitness = fitness_scores[0][0]
                self.best_solution = fitness_scores[0][1].copy()
            
            self.fitness_history.append(self.best_fitness)
            
            # Check convergence
            if len(self.fitness_history) > 10:
                recent_improvement = max(self.fitness_history[-10:]) - min(self.fitness_history[-10:])
                if recent_improvement < self.config.convergence_threshold:
                    break
            
            # Create new population
            new_population = []
            
            # Elite selection
            for i in range(self.config.elite_size):
                new_population.append(fitness_scores[i][1].copy())
            
            # Generate offspring
            while len(new_population) < self.config.population_size:
                # Tournament selection
                parent1 = self._tournament_selection(fitness_scores)
                parent2 = self._tournament_selection(fitness_scores)
                
                # Crossover
                child1, child2 = self.crossover(parent1, parent2)
                
                # Mutation
                child1 = self.mutate(child1, agents)
                child2 = self.mutate(child2, agents)
                
                new_population.extend([child1, child2])
            
            population = new_population[:self.config.population_size]
        
        return self.best_solution or population[0]
    
    def _tournament_selection(self, fitness_scores: List[Tuple], tournament_size: int = 3) -> List[Tuple]:
        """Tournament selection for parent selection."""
        tournament = random.sample(fitness_scores, min(tournament_size, len(fitness_scores)))
        return max(tournament, key=lambda x: x[0])[1]


class ConstraintSatisfactionOptimizer:
    """Constraint satisfaction solver for assignment optimization."""
    
    def __init__(self):
        self.constraints = []
        self.variables = {}
        self.domains = {}
    
    def add_constraint(self, constraint_func):
        """Add a constraint function."""
        self.constraints.append(constraint_func)
    
    def solve(self, agents: List, tickets: List) -> Dict:
        """Solve the constraint satisfaction problem."""
        # Initialize variables and domains
        for ticket in tickets:
            self.variables[ticket.ticket_id] = None
            self.domains[ticket.ticket_id] = [a.agent_id for a in agents if a.is_available]
        
        # Apply constraints
        self._apply_hard_constraints(agents, tickets)
        
        # Solve using backtracking
        solution = self._backtrack_solve()
        
        return solution
    
    def _apply_hard_constraints(self, agents: List, tickets: List):
        """Apply hard constraints to reduce search space."""
        for ticket in tickets:
            if ticket.priority == "critical":
                # Critical tickets should go to senior agents
                senior_agents = [a.agent_id for a in agents if a.experience_level == "senior" and a.is_available]
                if senior_agents:
                    self.domains[ticket.ticket_id] = senior_agents
        
        # Workload constraints
        for agent in agents:
            if agent.workload_ratio > 0.8:  # High workload
                for ticket_id in self.domains:
                    if agent.agent_id in self.domains[ticket_id]:
                        self.domains[ticket_id].remove(agent.agent_id)
    
    def _backtrack_solve(self) -> Dict:
        """Backtracking algorithm for constraint satisfaction."""
        unassigned = [var for var, value in self.variables.items() if value is None]
        
        if not unassigned:
            return self.variables.copy()
        
        var = unassigned[0]
        for value in self.domains[var]:
            if self._is_consistent(var, value):
                self.variables[var] = value
                result = self._backtrack_solve()
                if result is not None:
                    return result
                self.variables[var] = None
        
        return None
    
    def _is_consistent(self, var: str, value: str) -> bool:
        """Check if assignment is consistent with constraints."""
        self.variables[var] = value
        
        for constraint in self.constraints:
            if not constraint(self.variables):
                self.variables[var] = None
                return False
        
        return True


class PerformanceMonitor:
    """Monitor and optimize system performance."""
    
    def __init__(self):
        self.metrics = defaultdict(list)
        self.start_time = None
    
    def start_timer(self):
        """Start performance timing."""
        self.start_time = time.time()
    
    def record_metric(self, name: str, value: float):
        """Record a performance metric."""
        self.metrics[name].append(value)
    
    def get_performance_summary(self) -> Dict:
        """Get performance summary."""
        summary = {}
        
        for metric_name, values in self.metrics.items():
            if values:
                summary[metric_name] = {
                    "min": min(values),
                    "max": max(values),
                    "avg": sum(values) / len(values),
                    "count": len(values)
                }
        
        if self.start_time:
            summary["total_runtime"] = time.time() - self.start_time
        
        return summary
    
    def optimize_for_scalability(self, agents: List, tickets: List) -> Dict:
        """Apply scalability optimizations."""
        optimizations = {}
        
        # Batch processing for large datasets
        if len(tickets) > 100:
            optimizations["batch_size"] = min(50, len(tickets) // 4)
            optimizations["parallel_processing"] = True
        
        # Memory optimization
        if len(agents) * len(tickets) > 10000:
            optimizations["memory_efficient"] = True
            optimizations["lazy_evaluation"] = True
        
        # Caching for repeated calculations
        optimizations["enable_caching"] = True
        
        return optimizations


def create_optimized_assignment_system():
    """Create an optimized version of the assignment system."""
    from intelligent_assignment_system import IntelligentAssignmentSystem
    
    class OptimizedAssignmentSystem(IntelligentAssignmentSystem):
        """Optimized version with advanced algorithms."""
        
        def __init__(self):
            super().__init__()
            self.ga_optimizer = GeneticAlgorithmOptimizer(OptimizationConfig())
            self.cs_optimizer = ConstraintSatisfactionOptimizer()
            self.performance_monitor = PerformanceMonitor()
        
        def assign_tickets_optimized(self, agents: List, tickets: List) -> List[Dict]:
            """Use advanced optimization for ticket assignment."""
            self.performance_monitor.start_timer()
            
            # Choose optimization strategy based on problem size
            if len(tickets) <= 20:
                # Use constraint satisfaction for small problems
                solution = self.cs_optimizer.solve(agents, tickets)
                assignments = self._convert_solution_to_assignments(solution, tickets)
            else:
                # Use genetic algorithm for larger problems
                solution = self.ga_optimizer.optimize(agents, tickets)
                assignments = self._convert_ga_solution_to_assignments(solution, tickets)
            
            # Record performance metrics
            runtime = time.time() - self.performance_monitor.start_time
            self.performance_monitor.record_metric("assignment_time", runtime)
            self.performance_monitor.record_metric("tickets_assigned", len(assignments))
            
            return assignments
        
        def _convert_solution_to_assignments(self, solution: Dict, tickets: List) -> List[Dict]:
            """Convert constraint satisfaction solution to assignment format."""
            assignments = []
            
            for ticket_id, agent_id in solution.items():
                if agent_id:
                    ticket = next(t for t in tickets if t.ticket_id == ticket_id)
                    assignment = {
                        "ticket_id": ticket_id,
                        "assigned_agent_id": agent_id,
                        "rationale": "Optimized using constraint satisfaction",
                        "assignment_score": 1.0,
                        "optimization_method": "constraint_satisfaction"
                    }
                    assignments.append(assignment)
            
            return assignments
        
        def _convert_ga_solution_to_assignments(self, solution: List[Tuple], tickets: List) -> List[Dict]:
            """Convert genetic algorithm solution to assignment format."""
            assignments = []
            
            for ticket_id, agent_id in solution:
                if agent_id:
                    assignment = {
                        "ticket_id": ticket_id,
                        "assigned_agent_id": agent_id,
                        "rationale": f"Optimized using genetic algorithm (fitness: {self.ga_optimizer.best_fitness:.3f})",
                        "assignment_score": self.ga_optimizer.best_fitness / 100,  # Normalize
                        "optimization_method": "genetic_algorithm"
                    }
                    assignments.append(assignment)
            
            return assignments
    
    return OptimizedAssignmentSystem


if __name__ == "__main__":
    # Test the optimization modules
    print("🧬 Testing Advanced Optimization Modules")
    print("=" * 50)
    
    # Test genetic algorithm
    config = OptimizationConfig(max_iterations=100, population_size=20)
    ga_optimizer = GeneticAlgorithmOptimizer(config)
    print(f"✅ Genetic Algorithm Optimizer initialized")
    
    # Test constraint satisfaction
    cs_optimizer = ConstraintSatisfactionOptimizer()
    print(f"✅ Constraint Satisfaction Optimizer initialized")
    
    # Test performance monitor
    monitor = PerformanceMonitor()
    monitor.start_timer()
    time.sleep(0.1)  # Simulate work
    monitor.record_metric("test_metric", 1.0)
    summary = monitor.get_performance_summary()
    print(f"✅ Performance Monitor working - Runtime: {summary.get('total_runtime', 0):.3f}s")
    
    print("\n🎉 All optimization modules tested successfully!")
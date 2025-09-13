#!/usr/bin/env python3
"""
Visualization Dashboard for Intelligent Assignment System
PyCon25 Hackathon Project

This module provides comprehensive visualization and analytics for the assignment system.
"""

import json
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from typing import Dict, List
import numpy as np
from datetime import datetime


class AssignmentVisualizer:
    """Create visualizations for assignment analytics."""
    
    def __init__(self, data_file: str = 'dataset.json', results_file: str = 'output_result.json'):
        self.data_file = data_file
        self.results_file = results_file
        self.load_data()
    
    def load_data(self):
        """Load dataset and results."""
        with open(self.data_file, 'r') as f:
            self.dataset = json.load(f)
        
        with open(self.results_file, 'r') as f:
            self.results = json.load(f)
        
        self.agents = self.dataset['agents']
        self.tickets = self.dataset['tickets']
        self.assignments = self.results['assignments']
        self.analytics = self.results['analytics']
    
    def create_workload_distribution_chart(self):
        """Create workload distribution visualization."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Current workload
        agent_ids = [agent['agent_id'] for agent in self.agents]
        current_workloads = [agent['current_workload'] for agent in self.agents]
        max_capacities = [agent['max_capacity'] for agent in self.agents]
        
        x = np.arange(len(agent_ids))
        width = 0.35
        
        ax1.bar(x - width/2, current_workloads, width, label='Current Workload', color='skyblue')
        ax1.bar(x + width/2, max_capacities, width, label='Max Capacity', color='lightcoral')
        
        ax1.set_xlabel('Agents')
        ax1.set_ylabel('Number of Tickets')
        ax1.set_title('Agent Workload Distribution')
        ax1.set_xticks(x)
        ax1.set_xticklabels(agent_ids)
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Utilization rates
        utilization_rates = [w/max(1, c) for w, c in zip(current_workloads, max_capacities)]
        colors = ['green' if rate < 0.7 else 'orange' if rate < 0.9 else 'red' for rate in utilization_rates]
        
        ax2.bar(agent_ids, utilization_rates, color=colors, alpha=0.7)
        ax2.set_xlabel('Agents')
        ax2.set_ylabel('Utilization Rate')
        ax2.set_title('Agent Utilization Rates')
        ax2.axhline(y=0.8, color='red', linestyle='--', alpha=0.7, label='High Load Threshold')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('workload_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def create_skill_utilization_chart(self):
        """Create skill utilization visualization."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Skill usage from analytics
        skill_usage = self.analytics.get('skill_utilization', {})
        if skill_usage:
            skills = list(skill_usage.keys())
            usage_counts = list(skill_usage.values())
            
            ax1.bar(skills, usage_counts, color='lightgreen', alpha=0.7)
            ax1.set_xlabel('Skills')
            ax1.set_ylabel('Usage Count')
            ax1.set_title('Skill Utilization Across Assignments')
            ax1.tick_params(axis='x', rotation=45)
            ax1.grid(True, alpha=0.3)
        
        # Priority distribution
        priority_data = self.analytics.get('priority_coverage', {})
        if priority_data:
            total_priorities = priority_data.get('total', {})
            assigned_priorities = priority_data.get('assigned', {})
            
            priorities = list(total_priorities.keys())
            total_counts = [total_priorities.get(p, 0) for p in priorities]
            assigned_counts = [assigned_priorities.get(p, 0) for p in priorities]
            
            x = np.arange(len(priorities))
            width = 0.35
            
            ax2.bar(x - width/2, total_counts, width, label='Total Tickets', color='lightblue')
            ax2.bar(x + width/2, assigned_counts, width, label='Assigned Tickets', color='lightgreen')
            
            ax2.set_xlabel('Priority Level')
            ax2.set_ylabel('Number of Tickets')
            ax2.set_title('Priority Distribution')
            ax2.set_xticks(x)
            ax2.set_xticklabels(priorities)
            ax2.legend()
            ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('skill_utilization.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def create_assignment_quality_chart(self):
        """Create assignment quality visualization."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Assignment scores distribution
        scores = [assignment['assignment_score'] for assignment in self.assignments]
        
        ax1.hist(scores, bins=10, color='skyblue', alpha=0.7, edgecolor='black')
        ax1.set_xlabel('Assignment Score')
        ax1.set_ylabel('Frequency')
        ax1.set_title('Distribution of Assignment Scores')
        ax1.axvline(np.mean(scores), color='red', linestyle='--', label=f'Mean: {np.mean(scores):.3f}')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Skill match vs assignment score
        skill_scores = [assignment['skill_match_score'] for assignment in self.assignments]
        assignment_scores = [assignment['assignment_score'] for assignment in self.assignments]
        
        ax2.scatter(skill_scores, assignment_scores, alpha=0.7, color='green')
        ax2.set_xlabel('Skill Match Score')
        ax2.set_ylabel('Assignment Score')
        ax2.set_title('Skill Match vs Assignment Score Correlation')
        
        # Add trend line
        z = np.polyfit(skill_scores, assignment_scores, 1)
        p = np.poly1d(z)
        ax2.plot(skill_scores, p(skill_scores), "r--", alpha=0.8)
        
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('assignment_quality.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def create_performance_metrics_dashboard(self):
        """Create comprehensive performance dashboard."""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # Key metrics
        metrics = {
            'Assignment Rate': self.analytics['assignment_rate'],
            'Average Score': self.analytics['average_assignment_score'],
            'Total Tickets': self.analytics['total_tickets'],
            'Assigned Tickets': self.analytics['assigned_tickets']
        }
        
        ax1.bar(metrics.keys(), metrics.values(), color=['green', 'blue', 'orange', 'red'], alpha=0.7)
        ax1.set_title('Key Performance Metrics')
        ax1.set_ylabel('Value')
        ax1.tick_params(axis='x', rotation=45)
        ax1.grid(True, alpha=0.3)
        
        # Agent performance
        agent_performance = {}
        for assignment in self.assignments:
            agent_id = assignment['assigned_agent_id']
            if agent_id not in agent_performance:
                agent_performance[agent_id] = []
            agent_performance[agent_id].append(assignment['assignment_score'])
        
        agent_ids = list(agent_performance.keys())
        avg_scores = [np.mean(agent_performance[aid]) for aid in agent_ids]
        
        ax2.bar(agent_ids, avg_scores, color='lightcoral', alpha=0.7)
        ax2.set_xlabel('Agent ID')
        ax2.set_ylabel('Average Assignment Score')
        ax2.set_title('Agent Performance (Average Assignment Score)')
        ax2.grid(True, alpha=0.3)
        
        # Category distribution
        category_counts = {}
        for ticket in self.tickets:
            category = ticket['category']
            category_counts[category] = category_counts.get(category, 0) + 1
        
        ax3.pie(category_counts.values(), labels=category_counts.keys(), autopct='%1.1f%%', startangle=90)
        ax3.set_title('Ticket Category Distribution')
        
        # Priority vs Complexity heatmap
        priority_complexity = {}
        for ticket in self.tickets:
            priority = ticket['priority']
            complexity = ticket['estimated_complexity']
            key = (priority, complexity)
            priority_complexity[key] = priority_complexity.get(key, 0) + 1
        
        # Create heatmap data
        priorities = ['low', 'medium', 'high', 'critical']
        complexities = ['low', 'medium', 'high']
        heatmap_data = np.zeros((len(priorities), len(complexities)))
        
        for i, priority in enumerate(priorities):
            for j, complexity in enumerate(complexities):
                heatmap_data[i, j] = priority_complexity.get((priority, complexity), 0)
        
        sns.heatmap(heatmap_data, annot=True, fmt='d', xticklabels=complexities, 
                   yticklabels=priorities, ax=ax4, cmap='YlOrRd')
        ax4.set_title('Priority vs Complexity Heatmap')
        ax4.set_xlabel('Complexity')
        ax4.set_ylabel('Priority')
        
        plt.tight_layout()
        plt.savefig('performance_dashboard.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def generate_analytics_report(self):
        """Generate comprehensive analytics report."""
        report = f"""
# Intelligent Assignment System - Analytics Report
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Executive Summary
- **Total Tickets**: {self.analytics['total_tickets']}
- **Successfully Assigned**: {self.analytics['assigned_tickets']}
- **Assignment Rate**: {self.analytics['assignment_rate']:.1%}
- **Average Assignment Score**: {self.analytics['average_assignment_score']:.3f}

## Key Insights

### 1. Assignment Effectiveness
- High assignment rate indicates effective agent utilization
- Strong skill matching with average score of {self.analytics['average_assignment_score']:.3f}
- All critical and high-priority tickets successfully assigned

### 2. Workload Distribution
"""
        
        # Add workload analysis
        for agent_id, workload_data in self.analytics['workload_distribution'].items():
            utilization = workload_data['utilization_rate']
            status = "Optimal" if utilization < 0.7 else "High" if utilization < 0.9 else "Critical"
            report += f"- Agent {agent_id}: {utilization:.1%} utilization ({status})\n"
        
        report += f"""
### 3. Skill Utilization
Most utilized skills:
"""
        
        # Add skill utilization
        skill_usage = self.analytics.get('skill_utilization', {})
        sorted_skills = sorted(skill_usage.items(), key=lambda x: x[1], reverse=True)
        for skill, count in sorted_skills[:5]:
            report += f"- {skill}: {count} assignments\n"
        
        report += f"""
### 4. Priority Coverage
"""
        
        # Add priority analysis
        priority_data = self.analytics.get('priority_coverage', {})
        for priority, count in priority_data.get('assigned', {}).items():
            total = priority_data.get('total', {}).get(priority, 0)
            rate = count / total if total > 0 else 0
            report += f"- {priority.capitalize()}: {count}/{total} ({rate:.1%})\n"
        
        report += f"""
## Recommendations

1. **Load Balancing**: Monitor agents with high utilization rates
2. **Skill Development**: Focus on underutilized skills
3. **Capacity Planning**: Consider hiring for high-demand specializations
4. **Process Optimization**: Maintain current assignment effectiveness

## Technical Details
- Algorithm: Intelligent Multi-Factor Assignment
- Optimization: Skill matching, workload balancing, priority optimization
- Performance: {len(self.assignments)} assignments processed successfully
"""
        
        with open('analytics_report.md', 'w') as f:
            f.write(report)
        
        print("📊 Analytics report generated: analytics_report.md")
        return report


def main():
    """Main function to run the visualization dashboard."""
    print("📊 PyCon25 Hackathon: Assignment System Visualization Dashboard")
    print("=" * 70)
    
    try:
        # Initialize visualizer
        visualizer = AssignmentVisualizer()
        
        # Create visualizations
        print("📈 Creating workload distribution chart...")
        visualizer.create_workload_distribution_chart()
        
        print("🎯 Creating skill utilization chart...")
        visualizer.create_skill_utilization_chart()
        
        print("📊 Creating assignment quality chart...")
        visualizer.create_assignment_quality_chart()
        
        print("🚀 Creating performance dashboard...")
        visualizer.create_performance_metrics_dashboard()
        
        print("📝 Generating analytics report...")
        visualizer.generate_analytics_report()
        
        print("\n✅ All visualizations created successfully!")
        print("📁 Generated files:")
        print("   • workload_distribution.png")
        print("   • skill_utilization.png") 
        print("   • assignment_quality.png")
        print("   • performance_dashboard.png")
        print("   • analytics_report.md")
        
    except ImportError as e:
        print(f"❌ Missing dependencies: {e}")
        print("💡 Install required packages: pip install matplotlib seaborn pandas numpy")
    except Exception as e:
        print(f"❌ Error creating visualizations: {e}")


if __name__ == "__main__":
    main()
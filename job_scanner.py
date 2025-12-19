"""
Job Scanner Module - Continuous job feed monitoring and qualification
"""

import requests
import json
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from dataclasses import asdict
import time
import logging
from core_agent import UpworkAutopilotAgent, JobListing, JobStatus

class JobScanner:
    """
    Continuous job feed scanner with intelligent filtering
    """
    
    def __init__(self, agent: UpworkAutopilotAgent):
        self.agent = agent
        self.last_scan_time = datetime.now() - timedelta(hours=1)
        self.scan_interval_minutes = 15
        self.blacklisted_clients = set()
        self.blacklisted_keywords = ['intern', 'student', 'learning project', 'unpaid']
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def continuous_scan(self, max_jobs_per_scan: int = 50) -> List[JobListing]:
        """
        Main scanning loop - runs continuously
        """
        while True:
            try:
                current_time = datetime.now()
                
                # Check if it's time to scan
                if current_time - self.last_scan_time >= timedelta(minutes=self.scan_interval_minutes):
                    self.logger.info(f"Starting job scan at {current_time}")
                    
                    # Fetch new jobs
                    new_jobs = self.fetch_jobs(max_jobs_per_scan)
                    
                    # Process and qualify jobs
                    qualified_jobs = self.agent.scan_job_feeds(new_jobs)
                    
                    if qualified_jobs:
                        self.logger.info(f"Found {len(qualified_jobs)} qualified jobs")
                        self._save_qualified_jobs(qualified_jobs)
                    
                    self.last_scan_time = current_time
                    
                    # Generate immediate proposals for top jobs
                    urgent_jobs = self._identify_urgent_jobs(qualified_jobs)
                    if urgent_jobs:
                        self._trigger_proposal_generation(urgent_jobs)
                
                # Wait before next scan
                time.sleep(60)  # Check every minute
                
            except Exception as e:
                self.logger.error(f"Error in scanning loop: {str(e)}")
                time.sleep(300)  # Wait 5 minutes on error
    
    def fetch_jobs(self, max_jobs: int) -> List[Dict]:
        """
        Fetch jobs from Upwork API or web scraping
        """
        # This would integrate with Upwork API or web scraping
        # For now, returning mock data structure
        
        mock_jobs = [
            {
                'id': 'job_001',
                'title': 'Need AI chatbot for customer service',
                'description': 'Looking for experienced AI developer to create a custom chatbot for our e-commerce customer service. Must handle order tracking, product recommendations, and support queries. We are currently struggling with high response times and customer satisfaction issues. Budget is flexible for the right candidate.',
                'budget': '$500-$1,000',
                'client_name': 'TechStore Inc',
                'client_history': {
                    'hire_rate': 0.75,
                    'total_spent': 15000,
                    'jobs_posted': 8
                },
                'posted_date': '2024-01-15T10:30:00',
                'skills_required': ['Chatbot Development', 'AI', 'NLP', 'Python'],
                'competition_level': 12
            },
            {
                'id': 'job_002',
                'title': 'Automate business workflow processes',
                'description': 'We need help automating our manual business processes. Currently overwhelmed with data entry, report generation, and client onboarding workflows. Looking for someone who can create systems that work without constant supervision.',
                'budget': '$1,000-$2,500',
                'client_name': 'Business Solutions LLC',
                'client_history': {
                    'hire_rate': 0.85,
                    'total_spent': 25000,
                    'jobs_posted': 15
                },
                'posted_date': '2024-01-15T09:15:00',
                'skills_required': ['Process Automation', 'Workflow Design', 'API Integration'],
                'competition_level': 8
            },
            {
                'id': 'job_003',
                'title': 'Custom GPT for content creation',
                'description': 'Need custom GPT model for our content marketing team. We are frustrated with generic AI tools and want something tailored to our brand voice and industry specifics.',
                'budget': '$800-$1,500',
                'client_name': 'Content Marketing Co',
                'client_history': {
                    'hire_rate': 0.60,
                    'total_spent': 8000,
                    'jobs_posted': 5
                },
                'posted_date': '2024-01-15T11:45:00',
                'skills_required': ['GPT Development', 'Content Creation', 'AI Training'],
                'competition_level': 18
            }
        ]
        
        return mock_jobs[:max_jobs]
    
    def _identify_urgent_jobs(self, qualified_jobs: List[JobListing]) -> List[JobListing]:
        """
        Identify jobs that need immediate proposal submission
        """
        urgent_jobs = []
        
        for job in qualified_jobs:
            urgency_score = 0
            
            # High urgency indicators
            if 'urgent' in job.description.lower():
                urgency_score += 3
            
            if 'asap' in job.description.lower() or 'immediately' in job.description.lower():
                urgency_score += 2
            
            # Low competition - better chance
            if job.competition_level < 10:
                urgency_score += 2
            
            # High-value client
            if job.client_history.get('hire_rate', 0) > 0.8:
                urgency_score += 1
            
            # Recently posted (within last 2 hours)
            if datetime.now() - job.posted_date < timedelta(hours=2):
                urgency_score += 1
            
            if urgency_score >= 3:
                urgent_jobs.append(job)
        
        # Sort by urgency score (descending)
        urgent_jobs.sort(key=lambda j: self._calculate_urgency_score(j), reverse=True)
        
        return urgent_jobs[:3]  # Top 3 urgent jobs
    
    def _calculate_urgency_score(self, job: JobListing) -> int:
        """Calculate urgency score for a job"""
        score = 0
        
        description_lower = job.description.lower()
        
        if 'urgent' in description_lower:
            score += 3
        if 'asap' in description_lower or 'immediately' in description_lower:
            score += 2
        if job.competition_level < 10:
            score += 2
        if job.client_history.get('hire_rate', 0) > 0.8:
            score += 1
        if datetime.now() - job.posted_date < timedelta(hours=2):
            score += 1
            
        return score
    
    def _save_qualified_jobs(self, jobs: List[JobListing]):
        """
        Save qualified jobs to storage for tracking
        """
        qualified_data = []
        for job in jobs:
            job_dict = asdict(job)
            job_dict['posted_date'] = job.posted_date.isoformat()
            qualified_data.append(job_dict)
        
        # Save to file (in production, would use database)
        with open('qualified_jobs.json', 'w') as f:
            json.dump(qualified_data, f, indent=2)
        
        self.logger.info(f"Saved {len(jobs)} qualified jobs to storage")
    
    def _trigger_proposal_generation(self, urgent_jobs: List[JobListing]):
        """
        Trigger immediate proposal generation for urgent jobs
        """
        for job in urgent_jobs:
            try:
                proposal = self.agent.generate_proposal(job)
                self.logger.info(f"Generated proposal for job {job.job_id}: ${proposal.suggested_bid}")
                
                # Save proposal for review
                self._save_proposal(proposal, job)
                
            except Exception as e:
                self.logger.error(f"Error generating proposal for job {job.job_id}: {str(e)}")
    
    def _save_proposal(self, proposal, job: JobListing):
        """
        Save generated proposal for review/submission
        """
        proposal_data = {
            'job_id': proposal.job_id,
            'job_title': job.title,
            'proposal_content': proposal.content,
            'suggested_bid': proposal.suggested_bid,
            'tone': proposal.tone,
            'word_count': proposal.word_count,
            'personalization_notes': proposal.personalization_notes,
            'generated_at': datetime.now().isoformat()
        }
        
        # Save to proposals file
        try:
            with open('proposals.json', 'r') as f:
                proposals = json.load(f)
        except FileNotFoundError:
            proposals = []
        
        proposals.append(proposal_data)
        
        with open('proposals.json', 'w') as f:
            json.dump(proposals, f, indent=2)
    
    def get_job_shortlist(self) -> Dict:
        """
        Get current shortlist of qualified jobs with reasoning
        """
        try:
            with open('qualified_jobs.json', 'r') as f:
                qualified_jobs = json.load(f)
        except FileNotFoundError:
            return {'jobs': [], 'total': 0}
        
        # Filter for qualified jobs only
        qualified_only = [job for job in qualified_jobs if job.get('status') == 'qualified']
        
        # Sort by posted date (newest first) and competition level (lowest first)
        qualified_only.sort(key=lambda j: (
            datetime.fromisoformat(j['posted_date']),
            j['competition_level']
        ), reverse=True)
        
        return {
            'jobs': qualified_only[:10],  # Top 10 jobs
            'total': len(qualified_only),
            'generated_at': datetime.now().isoformat()
        }

# Scanner configuration and utilities
class ScannerConfig:
    """Configuration for job scanner"""
    
    # Target job categories (Upwork categories)
    TARGET_CATEGORIES = [
        'AI & Machine Learning',
        'Process Automation',
        'Chatbot Development',
        'Workflow Design',
        'API Integration'
    ]
    
    # Minimum client requirements
    MIN_CLIENT_HIRE_RATE = 0.5
    MIN_CLIENT_SPENT = 1000
    MAX_CLIENT_POSTED_JOBS = 50
    
    # Job filters
    MIN_BUDGET_FIXED = 100
    MIN_BUDGET_HOURLY = 25
    MAX_COMPETITION_LEVEL = 25
    MIN_DESCRIPTION_LENGTH = 100
    
    # Blacklist terms
    BLACKLIST_TERMS = [
        'intern', 'unpaid', 'volunteer', 'student project',
        'learning', 'practice', 'test', 'trial', 'sample'
    ]
    
    # Preferred terms
    PREFERRED_TERMS = [
        'urgent', 'asap', 'immediately', 'expert',
        'professional', 'experienced', 'long-term',
        'ongoing', 'regular', 'recurring'
    ]

def run_scanner():
    """
    Run the job scanner independently
    """
    # Initialize agent
    agent = UpworkAutopilotAgent()
    
    # Initialize scanner
    scanner = JobScanner(agent)
    
    print("Starting Upwork Job Scanner...")
    print(f"Scan interval: {scanner.scan_interval_minutes} minutes")
    print(f"Max jobs per scan: 50")
    print("Press Ctrl+C to stop")
    
    try:
        scanner.continuous_scan()
    except KeyboardInterrupt:
        print("\nScanner stopped by user")

if __name__ == "__main__":
    run_scanner()
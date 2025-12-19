"""
Upwork Autopilot AI Agent - Core System
Autonomous Upwork freelancer + account manager
"""

import re
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class JobStatus(Enum):
    QUALIFIED = "qualified"
    REJECTED = "rejected"
    PENDING = "pending"
    APPLIED = "applied"

class ProposalStatus(Enum):
    DRAFT = "draft"
    SENT = "sent"
    ACCEPTED = "accepted"
    REJECTED = "rejected"

@dataclass
class JobListing:
    job_id: str
    title: str
    description: str
    budget: str
    client_name: str
    client_history: Dict
    posted_date: datetime
    skills_required: List[str]
    competition_level: int
    status: JobStatus = JobStatus.PENDING
    reasoning: str = ""

@dataclass
class Proposal:
    job_id: str
    content: str
    suggested_bid: float
    tone: str
    word_count: int
    status: ProposalStatus = ProposalStatus.DRAFT
    personalization_notes: str = ""

@dataclass
class ProfileMetrics:
    jss_score: float
    response_rate: float
    profile_views: int
    applications_sent: int
    interviews_won: int
    contracts_completed: int

class UpworkAutopilotAgent:
    """
    Autonomous AI agent for Upwork account management and optimization
    """
    
    def __init__(self, profile_config: Dict = None):
        self.name = "Upwork Autopilot AI Agent"
        self.version = "1.0.0"
        self.profile_config = profile_config or {}
        self.active_jobs = []
        self.proposals = []
        self.profile_metrics = ProfileMetrics(0, 0, 0, 0, 0, 0)
        
        # Core decision parameters
        self.min_budget = 50  # Minimum acceptable budget
        self.max_competition = 20  # Max competitive applications
        self.target_response_rate = 95  # Target response rate %
        
    def scan_job_feeds(self, jobs_data: List[Dict]) -> List[JobListing]:
        """
        Scan and filter job listings based on qualification criteria
        """
        qualified_jobs = []
        
        for job_data in jobs_data:
            job = self._parse_job_listing(job_data)
            
            if self._qualify_job(job):
                job.status = JobStatus.QUALIFIED
                qualified_jobs.append(job)
            else:
                job.status = JobStatus.REJECTED
                
        return qualified_jobs
    
    def _parse_job_listing(self, job_data: Dict) -> JobListing:
        """Parse raw job data into structured format"""
        return JobListing(
            job_id=job_data.get('id', ''),
            title=job_data.get('title', ''),
            description=job_data.get('description', ''),
            budget=job_data.get('budget', ''),
            client_name=job_data.get('client_name', ''),
            client_history=job_data.get('client_history', {}),
            posted_date=datetime.fromisoformat(job_data.get('posted_date', '')),
            skills_required=job_data.get('skills_required', []),
            competition_level=job_data.get('competition_level', 0)
        )
    
    def _qualify_job(self, job: JobListing) -> Tuple[bool, str]:
        """
        Qualify job based on multiple criteria
        Returns (is_qualified, reasoning)
        """
        reasons = []
        
        # Budget check
        budget_amount = self._extract_budget_amount(job.budget)
        if budget_amount < self.min_budget:
            reasons.append(f"Budget too low: ${budget_amount}")
        
        # Client history check
        if not job.client_history.get('hire_rate', 0) > 0.5:
            reasons.append("Low client hire rate")
        
        # Competition check
        if job.competition_level > self.max_competition:
            reasons.append(f"Too competitive: {job.competition_level} applicants")
        
        # Scope clarity check
        if len(job.description) < 100:
            reasons.append("Job description too vague")
        
        # Skills match check
        if not self._skills_match(job.skills_required):
            reasons.append("Skills mismatch")
        
        is_qualified = len(reasons) == 0
        reasoning = "; ".join(reasons) if reasons else "Meets all qualification criteria"
        
        job.reasoning = reasoning
        return is_qualified, reasoning
    
    def _extract_budget_amount(self, budget_str: str) -> float:
        """Extract numeric budget from string"""
        if not budget_str:
            return 0
        
        # Extract numbers from budget string
        numbers = re.findall(r'[\d,]+', budget_str.replace(',', ''))
        if numbers:
            return float(numbers[0])
        return 0
    
    def _skills_match(self, required_skills: List[str]) -> bool:
        """Check if required skills match profile capabilities"""
        profile_skills = self.profile_config.get('skills', [])
        
        # Simple matching - can be enhanced with semantic matching
        for skill in required_skills:
            if any(profile_skill.lower() in skill.lower() for profile_skill in profile_skills):
                return True
        
        # If no direct match, check if we have related capabilities
        return len(required_skills) <= 3  # Assume we can handle small skill sets
    
    def generate_proposal(self, job: JobListing) -> Proposal:
        """
        Generate customized proposal for qualified job
        """
        # Analyze job for key pain points
        pain_points = self._extract_pain_points(job.description)
        
        # Determine client tone
        client_tone = self._analyze_client_tone(job.description)
        
        # Calculate optimal bid
        suggested_bid = self._calculate_optimal_bid(job)
        
        # Generate proposal content
        proposal_content = self._craft_proposal_content(
            job, pain_points, client_tone, suggested_bid
        )
        
        return Proposal(
            job_id=job.job_id,
            content=proposal_content,
            suggested_bid=suggested_bid,
            tone=client_tone,
            word_count=len(proposal_content.split()),
            personalization_notes=f"Pain points: {', '.join(pain_points)}"
        )
    
    def _extract_pain_points(self, description: str) -> List[str]:
        """Extract client pain points from job description"""
        pain_keywords = {
            'struggling': 'difficulty with current solution',
            'frustrated': 'pain with existing process',
            'overwhelmed': 'too much work to handle',
            'confused': 'lack of clarity/direction',
            'wasting time': 'inefficient processes',
            'losing money': 'financial impact',
            'urgent': 'time-sensitive need',
            'complex': 'complicated requirements',
            'messy': 'disorganized state',
            'broken': 'non-functioning system'
        }
        
        found_pains = []
        for keyword, pain in pain_keywords.items():
            if keyword in description.lower():
                found_pains.append(pain)
        
        return found_pains[:3]  # Limit to top 3 pain points
    
    def _analyze_client_tone(self, description: str) -> str:
        """Analyze and match client communication tone"""
        formal_indicators = ['dear', 'sincerely', 'regards', 'professional', 'expert']
        casual_indicators = ['hey', 'hi', 'thanks', 'awesome', 'cool', 'guys']
        technical_indicators = ['api', 'database', 'algorithm', 'framework', 'integration']
        
        desc_lower = description.lower()
        
        if any(indicator in desc_lower for indicator in formal_indicators):
            return "formal"
        elif any(indicator in desc_lower for indicator in technical_indicators):
            return "technical"
        elif any(indicator in desc_lower for indicator in casual_indicators):
            return "casual"
        else:
            return "professional"  # Default tone
    
    def _calculate_optimal_bid(self, job: JobListing) -> float:
        """
        Calculate optimal bid amount based on multiple factors
        """
        # Extract client budget range
        client_budget = self._extract_budget_amount(job.budget)
        
        # Base bid strategy
        if client_budget > 0:
            # Competitive but not bottom-feeding
            base_bid = client_budget * 0.85
        else:
            # Default to standard rate based on job complexity
            complexity_score = min(len(job.description) / 500, 1.0)
            base_bid = 100 + (complexity_score * 200)
        
        # Adjust for competition
        if job.competition_level > 15:
            base_bid *= 0.9  # Be more competitive
        elif job.competition_level < 5:
            base_bid *= 1.1  # Can charge premium
        
        # Adjust for client history
        hire_rate = job.client_history.get('hire_rate', 0.5)
        if hire_rate > 0.8:
            base_bid *= 1.05  # Reliable client, slight premium
        
        return round(base_bid, 2)
    
    def _craft_proposal_content(self, job: JobListing, pain_points: List[str], 
                               tone: str, bid: float) -> str:
        """
        Craft customized proposal content
        """
        # Opening line addressing primary pain point
        if pain_points:
            opening = f"I see you're {pain_points[0]} - I can help you solve this efficiently."
        else:
            opening = f"I understand you need help with {job.title.lower()} and I'm ready to deliver."
        
        # Value proposition based on tone
        if tone == "formal":
            value_prop = "With extensive experience in similar projects, I provide professional solutions that meet deadlines and exceed expectations."
        elif tone == "casual":
            value_prop = "I've worked on lots of projects like this and always deliver great results. Let's make this happen!"
        elif tone == "technical":
            value_prop = "My technical expertise ensures robust, scalable solutions using best practices and modern frameworks."
        else:
            value_prop = "I specialize in delivering high-quality results that solve real business challenges efficiently."
        
        # Relevant experience framing
        experience = f"Recently completed similar projects involving {', '.join(job.skills_required[:3])} with excellent client feedback."
        
        # Clear next step
        cta = "I'm available to start immediately and would love to discuss your specific requirements. When would you a good time for a quick call?"
        
        # Combine and optimize word count
        proposal = f"{opening}\n\n{value_prop}\n\n{experience}\n\n{cta}"
        
        # Ensure within word count limits
        words = proposal.split()
        if len(words) > 180:
            # Trim to 180 words while preserving key elements
            proposal = " ".join(words[:177]) + "..."
        
        return proposal
    
    def optimize_profile(self, current_profile: Dict) -> Dict:
        """
        Analyze and optimize Upwork profile for better conversion
        """
        optimizations = {}
        
        # Headline optimization
        current_headline = current_profile.get('headline', '')
        if len(current_headline) < 15 or len(current_headline) > 70:
            optimizations['headline'] = self._generate_optimal_headline()
        
        # Overview optimization
        overview = current_profile.get('overview', '')
        if len(overview) < 200 or 'help' not in overview.lower():
            optimizations['overview'] = self._optimize_overview(overview)
        
        # Skills optimization
        skills = current_profile.get('skills', [])
        if len(skills) < 10:
            optimizations['skills'] = self._suggest_additional_skills(skills)
        
        return optimizations
    
    def _generate_optimal_headline(self) -> str:
        """Generate keyword-optimized headline"""
        return "AI Systems Expert | Automation Specialist | Custom GPT Developer"
    
    def _optimize_overview(self, current_overview: str) -> str:
        """Optimize profile overview for conversion"""
        return f"""I design AI systems that work the way humans actually work. Gypsie A.I. is the engine I use to take messy tasks, scattered processes, and overloaded workflows, then transform them into clean, automated systems that save time, reduce stress, and make operations feel effortless.

I specialise in: Custom GPT models • Automation blueprints • Business workflow mapping • AI-driven content creation • Upgrading existing processes • Beginner-friendly onboarding systems

Every project begins with clarity: I extract your goal, map the logic, ask the right questions, and build a micro-step process that even a total beginner can follow.

If you want a system that runs without babysitting it, you're in the right place."""
    
    def _suggest_additional_skills(self, current_skills: List[str]) -> List[str]:
        """Suggest additional skills based on market demand"""
        in_demand_skills = [
            'Artificial Intelligence', 'Machine Learning', 'Process Automation',
            'Workflow Design', 'API Integration', 'Chatbot Development',
            'Data Processing', 'System Integration', 'No-Code Development',
            'Business Analysis'
        ]
        
        # Add skills not already present
        additional = [skill for skill in in_demand_skills if skill not in current_skills]
        return current_skills + additional[:5]  # Add top 5 missing skills
    
    def generate_weekly_summary(self) -> Dict:
        """
        Generate weekly performance summary
        """
        return {
            'period': f"Week of {datetime.now().strftime('%Y-%m-%d')}",
            'jobs_scanned': len(self.active_jobs),
            'qualified_jobs': len([j for j in self.active_jobs if j.status == JobStatus.QUALIFIED]),
            'proposals_sent': len([p for p in self.proposals if p.status == ProposalStatus.SENT]),
            'interviews_won': self.profile_metrics.interviews_won,
            'response_rate': self.profile_metrics.response_rate,
            'jss_score': self.profile_metrics.jss_score,
            'recommendations': self._generate_performance_recommendations()
        }
    
    def _generate_performance_recommendations(self) -> List[str]:
        """Generate actionable recommendations based on performance"""
        recommendations = []
        
        if self.profile_metrics.response_rate < 90:
            recommendations.append("Improve response time - aim for 95%+ response rate")
        
        if self.profile_metrics.jss_score < 90:
            recommendations.append("Focus on delivering exceptional results to improve Job Success Score")
        
        qualified_ratio = len([j for j in self.active_jobs if j.status == JobStatus.QUALIFIED]) / max(len(self.active_jobs), 1)
        if qualified_ratio < 0.3:
            recommendations.append("Adjust job filters - qualification rate too low")
        
        return recommendations

# Initialize the agent
if __name__ == "__main__":
    agent = UpworkAutopilotAgent()
    print(f"{agent.name} v{agent.version} initialized")
    print("Ready to optimize Upwork operations and scale income autonomously.")
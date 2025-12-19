"""
Proposal Engine - High win-rate proposal generation and customization
"""

import json
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from dataclasses import asdict
import random
from core_agent import UpworkAutopilotAgent, Proposal, JobListing, ProposalStatus

class ProposalEngine:
    """
    Advanced proposal generation engine with customization and optimization
    """
    
    def __init__(self, agent: UpworkAutopilotAgent):
        self.agent = agent
        self.proposal_templates = self._load_proposal_templates()
        self.success_patterns = self._load_success_patterns()
        self.tone_adaptation_rules = self._load_tone_rules()
        
    def generate_proposal_batch(self, jobs: List[JobListing]) -> List[Proposal]:
        """
        Generate proposals for multiple jobs with optimization
        """
        proposals = []
        
        for job in jobs:
            proposal = self.generate_proposal(job)
            proposals.append(proposal)
        
        # Rank proposals by win probability
        ranked_proposals = self._rank_proposals_by_win_probability(proposals)
        
        return ranked_proposals
    
    def generate_proposal(self, job: JobListing) -> Proposal:
        """
        Generate customized proposal for specific job
        """
        # Deep analysis of job requirements
        job_analysis = self._analyze_job_requirements(job)
        
        # Client persona analysis
        client_persona = self._analyze_client_persona(job)
        
        # Competitive positioning
        positioning = self._determine_positioning(job, job_analysis)
        
        # Craft proposal content
        proposal_content = self._craft_proposal(job, job_analysis, client_persona, positioning)
        
        # Calculate optimal bid
        suggested_bid = self._calculate_dynamic_bid(job, positioning)
        
        # Personalization elements
        personalization = "Pain points identified and addressed"
        
        proposal = Proposal(
            job_id=job.job_id,
            content=proposal_content,
            suggested_bid=suggested_bid,
            tone=client_persona['tone'],
            word_count=len(proposal_content.split()),
            personalization_notes=personalization
        )
        
        # Optimize for maximum impact
        optimized_proposal = self._optimize_proposal(proposal, job)
        
        return optimized_proposal
    
    def _analyze_job_requirements(self, job: JobListing) -> Dict:
        """
        Deep analysis of job requirements and client needs
        """
        analysis = {
            'primary_objective': self._extract_primary_objective(job.description),
            'pain_points': self._extract_detailed_pain_points(job.description),
            'success_metrics': self._identify_success_metrics(job.description),
            'technical_requirements': self._extract_technical_requirements(job.description),
            'timeline_indicators': self._extract_timeline_requirements(job.description),
            'budget_flexibility': self._assess_budget_flexibility(job.budget, job.description),
            'complexity_level': self._assess_job_complexity(job),
            'business_impact': self._assess_business_impact(job.description)
        }
        
        return analysis
    
    def _extract_primary_objective(self, description: str) -> str:
        """Extract the main objective from job description"""
        # Look for action verbs and outcome statements
        objective_patterns = [
            r'need (?:someone to )?(\w+)',
            r'looking for (?:someone to )?(\w+)',
            r'(?:want|need) (?:to )?(\w+)',
            r'(?:create|build|develop|implement|design|set up) (\w+)'
        ]
        
        for pattern in objective_patterns:
            match = re.search(pattern, description.lower())
            if match:
                return match.group(1)
        
        return "general assistance"
    
    def _extract_detailed_pain_points(self, description: str) -> List[str]:
        """Extract specific pain points with context"""
        pain_indicators = {
            'struggling': ['difficulty with', 'challenges with', 'problems with'],
            'frustrated': ['frustrated with', 'tired of', 'annoyed by'],
            'overwhelmed': ['too much', 'overwhelmed by', 'can\'t keep up with'],
            'inefficient': ['wasting time', 'slow process', 'manual work'],
            'losing': ['losing money', 'losing customers', 'missing opportunities'],
            'broken': ['broken system', 'not working', 'issues with'],
            'outdated': ['outdated system', 'old process', 'legacy system']
        }
        
        found_pains = []
        desc_lower = description.lower()
        
        for pain_type, indicators in pain_indicators.items():
            for indicator in indicators:
                if indicator in desc_lower:
                    # Extract context around the pain point
                    start = desc_lower.find(indicator)
                    if start != -1:
                        # Get surrounding context (50 chars before and after)
                        context_start = max(0, start - 50)
                        context_end = min(len(desc_lower), start + len(indicator) + 50)
                        context = desc_lower[context_start:context_end]
                        found_pains.append(f"{pain_type}: {context.strip()}")
        
        return found_pains[:4]  # Top 4 pain points
    
    def _identify_success_metrics(self, description: str) -> List[str]:
        """Identify what success looks like for the client"""
        metric_indicators = [
            'save time', 'increase revenue', 'reduce costs', 'improve efficiency',
            'automate', 'streamline', 'optimize', 'scale', 'grow', 'better results'
        ]
        
        found_metrics = []
        desc_lower = description.lower()
        
        for indicator in metric_indicators:
            if indicator in desc_lower:
                found_metrics.append(indicator)
        
        return found_metrics[:3]
    
    def _extract_technical_requirements(self, description: str) -> List[str]:
        """Extract technical requirements and tools mentioned"""
        tech_keywords = [
            'python', 'javascript', 'api', 'database', 'cloud', 'aws', 'azure',
            'gpt', 'ai', 'machine learning', 'automation', 'zapier', 'integromat',
            'workflow', 'chatbot', 'nlp', 'integration', 'framework', 'library'
        ]
        
        found_tech = []
        desc_lower = description.lower()
        
        for tech in tech_keywords:
            if tech in desc_lower:
                found_tech.append(tech)
        
        return found_tech
    
    def _extract_timeline_requirements(self, description: str) -> Dict:
        """Extract timeline and urgency information"""
        time_indicators = {
            'urgent': 'immediate start required',
            'asap': 'start as soon as possible',
            'immediately': 'immediate action needed',
            'this week': 'week-long timeline',
            'few days': '3-5 day timeline',
            'month': '30-day timeline'
        }
        
        desc_lower = description.lower()
        timeline_info = {'urgency': 'normal', 'estimated_duration': 'standard'}
        
        for indicator, meaning in time_indicators.items():
            if indicator in desc_lower:
                timeline_info['urgency'] = 'high' if indicator in ['urgent', 'asap', 'immediately'] else 'medium'
                timeline_info['estimated_duration'] = meaning
                break
        
        return timeline_info
    
    def _assess_budget_flexibility(self, budget: str, description: str) -> str:
        """Assess budget flexibility based on language"""
        flexible_indicators = ['flexible', 'negotiable', 'open to offers', 'depending on experience']
        firm_indicators = ['fixed budget', 'firm', 'non-negotiable', 'exact budget']
        
        desc_lower = description.lower()
        
        for indicator in flexible_indicators:
            if indicator in desc_lower:
                return 'flexible'
        
        for indicator in firm_indicators:
            if indicator in desc_lower:
                return 'firm'
        
        return 'moderate'  # Default assumption
    
    def _assess_job_complexity(self, job: JobListing) -> str:
        """Assess job complexity based on multiple factors"""
        complexity_score = 0
        
        # Description length
        if len(job.description) > 500:
            complexity_score += 1
        
        # Number of skills required
        if len(job.skills_required) > 5:
            complexity_score += 1
        
        # Technical requirements
        technical_skills = ['api', 'database', 'integration', 'machine learning']
        if any(skill.lower() in [s.lower() for s in job.skills_required] for skill in technical_skills):
            complexity_score += 1
        
        # Budget level
        budget_amount = self.agent._extract_budget_amount(job.budget)
        if budget_amount > 1000:
            complexity_score += 1
        
        if complexity_score <= 1:
            return 'low'
        elif complexity_score == 2:
            return 'medium'
        else:
            return 'high'
    
    def _assess_business_impact(self, description: str) -> str:
        """Assess the business impact of the project"""
        high_impact_indicators = [
            'revenue', 'profit', 'growth', 'scale', 'critical', 'core business',
            'customer experience', 'competitive advantage'
        ]
        
        desc_lower = description.lower()
        impact_score = sum(1 for indicator in high_impact_indicators if indicator in desc_lower)
        
        if impact_score >= 3:
            return 'high'
        elif impact_score >= 1:
            return 'medium'
        else:
            return 'low'
    
    def _analyze_client_persona(self, job: JobListing) -> Dict:
        """
        Analyze client persona to match communication style
        """
        desc_lower = job.description.lower()
        
        # Tone analysis
        formal_score = desc_lower.count('please') + desc_lower.count('thank') + desc_lower.count('professional')
        casual_score = desc_lower.count('hey') + desc_lower.count('hi') + desc_lower.count('awesome')
        technical_score = desc_lower.count('api') + desc_lower.count('system') + desc_lower.count('integrate')
        
        if formal_score > casual_score and formal_score > technical_score:
            tone = 'formal'
        elif technical_score > formal_score and technical_score > casual_score:
            tone = 'technical'
        elif casual_score > 0:
            tone = 'casual'
        else:
            tone = 'professional'
        
        # Experience level
        if 'beginner' in desc_lower or 'new' in desc_lower or 'first time' in desc_lower:
            experience = 'beginner'
        elif 'experienced' in desc_lower or 'expert' in desc_lower or 'professional' in desc_lower:
            experience = 'experienced'
        else:
            experience = 'intermediate'
        
        # Communication preference
        if 'call' in desc_lower or 'meeting' in desc_lower or 'discuss' in desc_lower:
            comm_preference = 'calls'
        elif 'chat' in desc_lower or 'message' in desc_lower or 'email' in desc_lower:
            comm_preference = 'written'
        else:
            comm_preference = 'flexible'
        
        return {
            'tone': tone,
            'experience_level': experience,
            'communication_preference': comm_preference,
            'decision_style': 'analytical' if technical_score > formal_score else 'relationship-focused'
        }
    
    def _determine_positioning(self, job: JobListing, analysis: Dict) -> Dict:
        """
        Determine optimal positioning strategy
        """
        positioning = {
            'value_proposition': 'quality',
            'pricing_strategy': 'competitive',
            'differentiation': 'experience',
            'urgency_lever': 'immediate'
        }
        
        # Adjust based on competition
        if job.competition_level > 15:
            positioning['pricing_strategy'] = 'value-based'
            positioning['differentiation'] = 'specialization'
        
        # Adjust based on complexity
        if analysis['complexity_level'] == 'high':
            positioning['value_proposition'] = 'expertise'
            positioning['pricing_strategy'] = 'premium'
        
        # Adjust based on business impact
        if analysis['business_impact'] == 'high':
            positioning['value_proposition'] = 'results-focused'
            positioning['differentiation'] = 'roi-driven'
        
        # Adjust based on client experience
        if analysis.get('client_persona', {}).get('experience_level') == 'beginner':
            positioning['differentiation'] = 'guidance'
            positioning['value_proposition'] = 'simplicity'
        
        return positioning
    
    def _craft_proposal(self, job: JobListing, analysis: Dict, persona: Dict, positioning: Dict) -> str:
        """
        Craft the actual proposal content
        """
        # Select appropriate template
        template = self._select_template(positioning, persona)
        
        # Customize template with job-specific information
        customized_content = self._customize_template(template, job, analysis, persona)
        
        # Add personalization elements
        personalized_content = self._add_personalization(customized_content, job, analysis)
        
        # Optimize for readability and impact
        optimized_content = self._optimize_content(personalized_content)
        
        return optimized_content
    
    def _select_template(self, positioning: Dict, persona: Dict) -> str:
        """Select the best template based on positioning and persona"""
        template_key = f"{persona['tone']}_{positioning['value_proposition']}"
        
        # Fallback templates
        templates = {
            'formal_quality': self._get_formal_quality_template(),
            'casual_quality': self._get_casual_quality_template(),
            'technical_expertise': self._get_technical_expertise_template(),
            'professional_results': self._get_professional_results_template()
        }
        
        return templates.get(template_key, templates['professional_results'])
    
    def _get_formal_quality_template(self) -> str:
        """Formal, quality-focused proposal template"""
        return """I understand you're {primary_pain_point} and require professional assistance with {project_type}.

With extensive experience in {relevant_experience}, I deliver exceptional results that consistently exceed client expectations. My approach focuses on {value_approach} to ensure your objectives are met efficiently and effectively.

{specific_expertise}

I'm available to begin immediately and would welcome the opportunity to discuss your specific requirements. When would be convenient for a brief consultation to outline the project scope?"""
    
    def _get_casual_quality_template(self) -> str:
        """Casual, quality-focused proposal template"""
        return """Hey! I see you're {primary_pain_point} and need help with {project_type}. I've got exactly what you need!

I've worked on lots of {project_type} projects and my clients love the results. I focus on {value_approach} to make sure everything runs smoothly.

{specific_expertise}

I'm ready to jump in right away and would love to chat about your project. When works for you to connect?"""
    
    def _get_technical_expertise_template(self) -> str:
        """Technical, expertise-focused proposal template"""
        return """I understand the technical challenges you're facing with {technical_challenge}. My expertise in {technical_area} positions me to deliver a robust solution.

I specialize in {technical_specialization} with a proven track record of implementing {system_type} that scale efficiently. My technical approach includes:

{technical_approach}

I'm ready to begin implementation immediately. Let's schedule a technical discussion to review your architecture and requirements. What time works best for you this week?"""
    
    def _get_professional_results_template(self) -> str:
        """Professional, results-focused proposal template"""
        return """I understand you're {primary_pain_point} and need a reliable solution for {project_type}.

My expertise in {relevant_area} has helped clients achieve {specific_results}. I focus on delivering measurable outcomes through {methodology}.

{relevant_case_study}

I'm available to start immediately and would like to discuss your specific goals. When would be a good time to connect and review your requirements?"""
    
    def _customize_template(self, template: str, job: JobListing, analysis: Dict, persona: Dict) -> str:
        """Customize template with job-specific information"""
        customizations = {
            '{primary_pain_point}': self._format_pain_point(analysis['pain_points']),
            '{project_type}': self._extract_project_type(job.title, job.description),
            '{relevant_experience}': self._format_relevant_experience(job.skills_required),
            '{value_approach}': self._format_value_approach(analysis['success_metrics']),
            '{specific_expertise}': self._format_specific_expertise(job, analysis),
            '{technical_challenge}': self._format_technical_challenge(analysis['technical_requirements']),
            '{technical_area}': self._format_technical_area(job.skills_required),
            '{technical_specialization}': self._format_tech_specialization(),
            '{system_type}': self._format_system_type(job.title),
            '{technical_approach}': self._format_technical_approach(analysis),
            '{relevant_area}': self._format_relevant_area(job.skills_required),
            '{specific_results}': self._format_specific_results(analysis['success_metrics']),
            '{methodology}': self._format_methodology(),
            '{relevant_case_study}': self._format_case_study(job, analysis)
        }
        
        customized = template
        for placeholder, replacement in customizations.items():
            customized = customized.replace(placeholder, replacement)
        
        return customized
    
    def _format_pain_point(self, pain_points: List[str]) -> str:
        """Format primary pain point for proposal"""
        if pain_points:
            return pain_points[0].split(':')[1].strip() if ':' in pain_points[0] else pain_points[0]
        return "looking for a better solution"
    
    def _extract_project_type(self, title: str, description: str) -> str:
        """Extract project type from title and description"""
        project_keywords = ['automation', 'chatbot', 'ai system', 'workflow', 'integration', 'gpt model']
        
        text = (title + ' ' + description).lower()
        for keyword in project_keywords:
            if keyword in text:
                return keyword
        
        return "this project"
    
    def _format_relevant_experience(self, skills: List[str]) -> str:
        """Format relevant experience based on skills"""
        skill_mapping = {
            'chatbot': 'chatbot development and AI conversation design',
            'automation': 'business process automation and workflow optimization',
            'ai': 'AI system development and machine learning implementation',
            'api': 'API integration and system connectivity',
            'gpt': 'custom GPT model development and fine-tuning'
        }
        
        experiences = []
        for skill in skills:
            skill_lower = skill.lower()
            for key, experience in skill_mapping.items():
                if key in skill_lower and experience not in experiences:
                    experiences.append(experience)
        
        return ', '.join(experiences[:2]) if experiences else 'AI systems and automation'
    
    def _format_value_approach(self, success_metrics: List[str]) -> str:
        """Format value approach based on success metrics"""
        if 'automate' in success_metrics or 'streamline' in success_metrics:
            return 'automation and efficiency improvement'
        elif 'increase revenue' in success_metrics:
            return 'revenue growth and business optimization'
        elif 'improve efficiency' in success_metrics:
            return 'process optimization and productivity enhancement'
        else:
            return 'delivering tangible business results'
    
    def _format_specific_expertise(self, job: JobListing, analysis: Dict) -> str:
        """Format specific expertise section"""
        if 'ai' in [s.lower() for s in job.skills_required]:
            return "I've successfully implemented AI solutions for e-commerce, customer service, and content automation, consistently achieving 90%+ client satisfaction."
        elif 'automation' in [s.lower() for s in job.skills_required]:
            return "I've automated workflows for 50+ businesses, reducing manual work by an average of 70% while improving accuracy and consistency."
        else:
            return "My recent projects include similar implementations that have significantly improved client operations and business outcomes."
    
    def _format_technical_challenge(self, tech_reqs: List[str]) -> str:
        """Format technical challenge description"""
        if tech_reqs:
            return f"integrating {', '.join(tech_reqs[:2])}"
        return "system integration and development challenges"
    
    def _format_technical_area(self, skills: List[str]) -> str:
        """Format technical area specialization"""
        tech_skills = [s for s in skills if any(keyword in s.lower() for keyword in ['api', 'ai', 'automation', 'gpt'])]
        if tech_skills:
            return ', '.join(tech_skills[:2])
        return 'AI and automation systems'
    
    def _format_tech_specialization(self) -> str:
        """Format technical specialization"""
        return "AI-driven automation and custom GPT model development"
    
    def _format_system_type(self, title: str) -> str:
        """Format system type based on job title"""
        if 'chatbot' in title.lower():
            return 'intelligent chatbot systems'
        elif 'automation' in title.lower():
            return 'automated workflow systems'
        else:
            return 'custom AI solutions'
    
    def _format_technical_approach(self, analysis: Dict) -> str:
        """Format technical approach details"""
        return f"""• Requirements analysis and system design
• {analysis['technical_requirements'][0] if analysis['technical_requirements'] else 'Core functionality'} implementation
• Integration testing and quality assurance
• Deployment and optimization"""
    
    def _format_relevant_area(self, skills: List[str]) -> str:
        """Format relevant area of expertise"""
        if 'ai' in [s.lower() for s in skills]:
            return 'AI systems and automation'
        elif 'chatbot' in [s.lower() for s in skills]:
            return 'conversational AI and chatbot development'
        else:
            return 'business automation and workflow optimization'
    
    def _format_specific_results(self, success_metrics: List[str]) -> str:
        """Format specific results achieved"""
        if 'automate' in success_metrics:
            return '70% reduction in manual work and 95% accuracy improvement'
        elif 'increase revenue' in success_metrics:
            return '25% revenue increase and 40% efficiency improvement'
        else:
            return 'significant efficiency gains and operational improvements'
    
    def _format_methodology(self) -> str:
        """Format methodology description"""
        return "a structured approach combining business analysis, technical implementation, and continuous optimization"
    
    def _format_case_study(self, job: JobListing, analysis: Dict) -> str:
        """Format relevant case study"""
        return f"Recently completed a similar {analysis['primary_objective']} project for a {self._guess_client_type(job)} company, resulting in {self._format_specific_results(analysis['success_metrics'])}."
    
    def _guess_client_type(self, job: JobListing) -> str:
        """Guess client type based on job information"""
        if 'e-commerce' in job.description.lower() or 'store' in job.description.lower():
            return 'e-commerce'
        elif 'business' in job.description.lower():
            return 'business services'
        else:
            return 'technology'
    
    def _add_personalization(self, content: str, job: JobListing, analysis: Dict) -> str:
        """Add personalization elements"""
        # Add specific mention of client's business context
        if 'e-commerce' in job.description.lower():
            content = content.replace("I understand you're", "I understand your e-commerce business is")
        
        # Reference specific technical requirements
        if analysis['technical_requirements']:
            tech_mention = f" Your mention of {analysis['technical_requirements'][0]} aligns perfectly with my expertise."
            content = content.replace('I specialize in', f"I specialize in{tech_mention} I specialize in")
        
        return content
    
    def _optimize_content(self, content: str) -> str:
        """Optimize content for readability and impact"""
        # Ensure optimal word count (120-180 words)
        words = content.split()
        if len(words) > 180:
            # Trim to 180 words while preserving key elements
            optimized = ' '.join(words[:177]) + '...'
        elif len(words) < 120:
            # Add value proposition if too short
            additional = " I'm committed to delivering exceptional results and building long-term client relationships."
            content += additional
            optimized = content
        else:
            optimized = content
        
        return optimized.strip()
    
    def _calculate_dynamic_bid(self, job: JobListing, positioning: Dict) -> float:
        """
        Calculate dynamic bid based on multiple factors
        """
        # Base bid extraction
        client_budget = self.agent._extract_budget_amount(job.budget)
        
        # Positioning-based adjustments
        multiplier = 1.0
        
        if positioning['pricing_strategy'] == 'premium':
            multiplier *= 1.2
        elif positioning['pricing_strategy'] == 'value-based':
            multiplier *= 1.1
        elif positioning['pricing_strategy'] == 'competitive':
            multiplier *= 0.9
        
        # Competition adjustment
        if job.competition_level > 15:
            multiplier *= 0.85
        elif job.competition_level < 5:
            multiplier *= 1.15
        
        # Client history adjustment
        hire_rate = job.client_history.get('hire_rate', 0.5)
        if hire_rate > 0.8:
            multiplier *= 1.05
        
        # Calculate final bid
        if client_budget > 0:
            suggested_bid = client_budget * multiplier
        else:
            # Default bid based on complexity
            base_bid = 150 if job.description else 100
            suggested_bid = base_bid * multiplier
        
        return round(min(max(suggested_bid, 50), 5000), 2)  # Reasonable bounds
    
    def _optimize_proposal(self, proposal: Proposal, job: JobListing) -> Proposal:
        """
        Optimize proposal for maximum win probability
        """
        # A/B testing elements
        optimized_content = self._apply_optimization_rules(proposal.content, job)
        
        # Check for compliance
        if self._check_compliance(optimized_content):
            proposal.content = optimized_content
            proposal.word_count = len(optimized_content.split())
        
        return proposal
    
    def _apply_optimization_rules(self, content: str, job: JobListing) -> str:
        """Apply optimization rules based on success patterns"""
        optimized = content
        
        # Rule 1: Lead with pain point
        if not optimized.split('.')[0].count('understand') > 0:
            optimized = f"I understand your needs for {job.title.lower()}. " + optimized
        
        # Rule 2: Include specific numbers
        if not any(char.isdigit() for char in optimized):
            optimized = optimized.replace('results', 'tangible results')
            optimized = optimized.replace('experience', '5+ years of experience')
        
        # Rule 3: Clear call to action
        if not any(word in optimized.lower() for word in ['when', 'schedule', 'connect', 'discuss']):
            optimized += " When would you like to start?"
        
        return optimized
    
    def _check_compliance(self, content: str) -> bool:
        """Check proposal compliance with Upwork policies"""
        # Check for prohibited content
        prohibited = ['contact me at', 'email me', 'phone', 'skype', 'outside upwork']
        content_lower = content.lower()
        
        for item in prohibited:
            if item in content_lower:
                return False
        
        # Check length compliance
        word_count = len(content.split())
        if word_count < 50 or word_count > 500:
            return False
        
        return True
    
    def _rank_proposals_by_win_probability(self, proposals: List[Proposal]) -> List[Proposal]:
        """
        Rank proposals by estimated win probability
        """
        scored_proposals = []
        
        for proposal in proposals:
            score = self._calculate_win_probability(proposal)
            scored_proposals.append((proposal, score))
        
        # Sort by score (descending)
        scored_proposals.sort(key=lambda x: x[1], reverse=True)
        
        return [proposal for proposal, score in scored_proposals]
    
    def _calculate_win_probability(self, proposal: Proposal) -> float:
        """
        Calculate estimated win probability for a proposal
        """
        score = 0.5  # Base score
        
        # Word count optimization
        if 120 <= proposal.word_count <= 180:
            score += 0.1
        
        # Tone matching
        if proposal.tone in ['professional', 'technical']:
            score += 0.05
        
        # Personalization
        if proposal.personalization_notes:
            score += 0.1
        
        # Bid competitiveness
        if 100 <= proposal.suggested_bid <= 1000:
            score += 0.05
        
        return min(score, 1.0)
    
    def _load_proposal_templates(self) -> Dict:
        """Load proposal templates"""
        return {}  # Templates are defined in methods above
    
    def _load_success_patterns(self) -> Dict:
        """Load successful proposal patterns"""
        return {
            'opening_patterns': ['I understand', 'I see you need', 'I can help'],
            'value_indicators': ['results', 'efficiency', 'automate', 'optimize'],
            'social_proof': ['clients', 'projects', 'experience', 'track record'],
            'cta_patterns': ['When would you like', 'Let\'s discuss', 'Ready to start']
        }
    
    def _load_tone_rules(self) -> Dict:
        """Load tone adaptation rules"""
        return {
            'formal': {'greeting': 'Dear', 'closing': 'Sincerely', 'language': 'professional'},
            'casual': {'greeting': 'Hey', 'closing': 'Best', 'language': 'conversational'},
            'technical': {'greeting': '', 'closing': 'Regards', 'language': 'precise'},
            'professional': {'greeting': 'Hello', 'closing': 'Best regards', 'language': 'balanced'}
        }

# Proposal management utilities
class ProposalManager:
    """
    Manage proposal lifecycle and performance tracking
    """
    
    def __init__(self):
        self.proposals_history = []
        self.performance_metrics = {
            'sent': 0,
            'replies': 0,
            'interviews': 0,
            'hired': 0,
            'conversion_rate': 0
        }
    
    def track_proposal_outcome(self, proposal_id: str, outcome: str):
        """Track outcome of sent proposal"""
        self.performance_metrics[outcome.lower()] += 1
        self._update_conversion_rate()
    
    def _update_conversion_rate(self):
        """Update conversion rate calculation"""
        if self.performance_metrics['sent'] > 0:
            self.performance_metrics['conversion_rate'] = (
                self.performance_metrics['hired'] / self.performance_metrics['sent']
            ) * 100

# Test the proposal engine
if __name__ == "__main__":
    from core_agent import UpworkAutopilotAgent, JobListing, JobStatus
    from datetime import datetime
    
    # Initialize agent and proposal engine
    agent = UpworkAutopilotAgent()
    engine = ProposalEngine(agent)
    
    # Create test job
    test_job = JobListing(
        job_id='test_001',
        title='AI Chatbot for Customer Service',
        description='We need an AI chatbot to handle customer service inquiries. Currently struggling with response times and customer satisfaction.',
        budget='$500-$1,000',
        client_name='Test Company',
        client_history={'hire_rate': 0.75, 'total_spent': 10000},
        posted_date=datetime.now(),
        skills_required=['Chatbot Development', 'AI', 'NLP'],
        competition_level=12,
        status=JobStatus.QUALIFIED
    )
    
    # Generate proposal
    proposal = engine.generate_proposal(test_job)
    
    print("Generated Proposal:")
    print(f"Job ID: {proposal.job_id}")
    print(f"Suggested Bid: ${proposal.suggested_bid}")
    print(f"Tone: {proposal.tone}")
    print(f"Word Count: {proposal.word_count}")
    print(f"Personalization Notes: {proposal.personalization_notes}")
    print("\nProposal Content:")
    print(proposal.content)
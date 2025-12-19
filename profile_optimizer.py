"""
Profile Optimizer - Continuous Upwork profile analysis and optimization
"""

import json
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from core_agent import UpworkAutopilotAgent

class ProfileOptimizer:
    """
    Analyzes and optimizes Upwork profile for maximum conversion
    """
    
    def __init__(self, agent: UpworkAutopilotAgent):
        self.agent = agent
        self.optimization_history = []
        self.market_keywords = self._load_market_keywords()
        self.competitor_insights = self._load_competitor_insights()
        
    async def analyze_and_optimize(self) -> Dict:
        """
        Analyze current profile and generate optimization recommendations
        """
        # Get current profile data
        current_profile = await self._fetch_current_profile()
        
        # Analyze each profile section
        analysis = {
            'headline': self._analyze_headline(current_profile.get('headline', '')),
            'overview': self._analyze_overview(current_profile.get('overview', '')),
            'skills': self._analyze_skills(current_profile.get('skills', [])),
            'portfolio': self._analyze_portfolio(current_profile.get('portfolio', [])),
            'employment_history': self._analyze_employment_history(current_profile.get('employment_history', [])),
            'certifications': self._analyze_certifications(current_profile.get('certifications', [])),
            'rate_analysis': self._analyze_pricing(current_profile.get('hourly_rate', 0))
        }
        
        # Generate optimization recommendations
        optimizations = self._generate_optimizations(analysis, current_profile)
        
        # Calculate optimization priority
        prioritized_optimizations = self._prioritize_optimizations(optimizations)
        
        return prioritized_optimizations
    
    async def _fetch_current_profile(self) -> Dict:
        """
        Fetch current Upwork profile data
        """
        # This would integrate with Upwork API
        # For now, return mock data
        return {
            'headline': 'AI Systems Expert',
            'overview': 'I build AI systems for businesses.',
            'skills': ['Python', 'AI', 'Machine Learning'],
            'portfolio': [],
            'employment_history': [],
            'certifications': [],
            'hourly_rate': 75
        }
    
    def _analyze_headline(self, headline: str) -> Dict:
        """
        Analyze profile headline for optimization opportunities
        """
        analysis = {
            'current_length': len(headline),
            'keyword_density': self._calculate_keyword_density(headline),
            'value_proposition': self._analyze_value_proposition(headline),
            'clarity_score': self._calculate_clarity_score(headline),
            'issues': [],
            'strengths': []
        }
        
        # Check length requirements (Upwork: 15-70 characters)
        if len(headline) < 15:
            analysis['issues'].append("Headline too short - minimum 15 characters")
        elif len(headline) > 70:
            analysis['issues'].append("Headline too long - maximum 70 characters")
        else:
            analysis['strengths'].append("Optimal length")
        
        # Check for keywords
        high_value_keywords = ['expert', 'specialist', 'professional', 'senior']
        if any(keyword.lower() in headline.lower() for keyword in high_value_keywords):
            analysis['strengths'].append("Contains professional designation")
        
        # Check for service keywords
        service_keywords = ['ai', 'automation', 'chatbot', 'gpt', 'workflow']
        if any(keyword.lower() in headline.lower() for keyword in service_keywords):
            analysis['strengths'].append("Contains service keywords")
        else:
            analysis['issues'].append("Missing high-demand service keywords")
        
        return analysis
    
    def _analyze_overview(self, overview: str) -> Dict:
        """
        Analyze profile overview section
        """
        analysis = {
            'word_count': len(overview.split()),
            'readability_score': self._calculate_readability(overview),
            'keyword_optimization': self._analyze_keywords(overview),
            'call_to_action': self._check_call_to_action(overview),
            'social_proof': self._check_social_proof(overview),
            'issues': [],
            'strengths': []
        }
        
        # Word count analysis (optimal: 200-500 words)
        if len(overview.split()) < 200:
            analysis['issues'].append("Overview too short - aim for 200+ words")
        elif len(overview.split()) > 500:
            analysis['issues'].append("Overview too long - aim for under 500 words")
        else:
            analysis['strengths'].append("Optimal length")
        
        # Check for client-focused language
        client_focused_words = ['help', 'solve', 'deliver', 'achieve', 'transform']
        client_focus_count = sum(1 for word in client_focused_words if word in overview.lower())
        
        if client_focus_count >= 3:
            analysis['strengths'].append("Strong client-focused language")
        else:
            analysis['issues'].append("Not enough client-focused language")
        
        # Check for specific results/outcomes
        result_indicators = ['increase', 'reduce', 'improve', 'save', 'grow']
        if any(indicator in overview.lower() for indicator in result_indicators):
            analysis['strengths'].append("Mentions specific results")
        else:
            analysis['issues'].append("Missing specific results/outcomes")
        
        return analysis
    
    def _analyze_skills(self, skills: List[str]) -> Dict:
        """
        Analyze skills section for optimization
        """
        analysis = {
            'skill_count': len(skills),
            'market_relevance': self._analyze_skill_relevance(skills),
            'categorization': self._categorize_skills(skills),
            'missing_high_demand': self._identify_missing_skills(skills),
            'issues': [],
            'strengths': []
        }
        
        # Skill count analysis (optimal: 10-15 skills)
        if len(skills) < 10:
            analysis['issues'].append("Too few skills - aim for 10-15 relevant skills")
        elif len(skills) > 15:
            analysis['issues'].append("Too many skills - focus on top 15 most relevant")
        else:
            analysis['strengths'].append("Optimal number of skills")
        
        # Check for in-demand skills
        in_demand_skills = ['artificial intelligence', 'machine learning', 'automation', 
                          'chatbot', 'gpt', 'api integration', 'workflow automation']
        
        has_in_demand = any(skill.lower() in in_demand_skills for skill in skills)
        if has_in_demand:
            analysis['strengths'].append("Includes high-demand skills")
        else:
            analysis['issues'].append("Missing high-demand skills")
        
        return analysis
    
    def _analyze_portfolio(self, portfolio_items: List) -> Dict:
        """
        Analyze portfolio section
        """
        analysis = {
            'item_count': len(portfolio_items),
            'variety': self._analyze_portfolio_variety(portfolio_items),
            'quality_indicators': self._check_portfolio_quality(portfolio_items),
            'description_quality': self._analyze_portfolio_descriptions(portfolio_items),
            'issues': [],
            'strengths': []
        }
        
        if len(portfolio_items) < 3:
            analysis['issues'].append("Too few portfolio items - aim for at least 3")
        else:
            analysis['strengths'].append("Good portfolio representation")
        
        # Check for variety in project types
        if len(set(item.get('category', '') for item in portfolio_items)) >= 2:
            analysis['strengths'].append("Good variety in portfolio")
        else:
            analysis['issues'].append("Limited variety in portfolio items")
        
        return analysis
    
    def _analyze_employment_history(self, employment: List) -> Dict:
        """
        Analyze employment history section
        """
        analysis = {
            'total_positions': len(employment),
            'relevance': self._analyze_employment_relevance(employment),
            'continuity': self._check_employment_continuity(employment),
            'description_quality': self._analyze_employment_descriptions(employment),
            'issues': [],
            'strengths': []
        }
        
        # Check for relevant experience
        relevant_positions = [pos for pos in employment if self._is_position_relevant(pos)]
        if len(relevant_positions) >= 2:
            analysis['strengths'].append("Strong relevant experience")
        elif len(relevant_positions) >= 1:
            analysis['issues'].append("Limited relevant experience")
        else:
            analysis['issues'].append("No relevant experience shown")
        
        return analysis
    
    def _analyze_certifications(self, certifications: List) -> Dict:
        """
        Analyze certifications section
        """
        analysis = {
            'certification_count': len(certifications),
            'relevance': self._analyze_certification_relevance(certifications),
            'recency': self._check_certification_recency(certifications),
            'recognition': self._check_certification_recognition(certifications),
            'issues': [],
            'strengths': []
        }
        
        if len(certifications) > 0:
            analysis['strengths'].append("Has certifications")
        else:
            analysis['issues'].append("No certifications - consider relevant ones")
        
        return analysis
    
    def _analyze_pricing(self, hourly_rate: float) -> Dict:
        """
        Analyze pricing strategy
        """
        analysis = {
            'current_rate': hourly_rate,
            'market_position': self._analyze_market_position(hourly_rate),
            'competitive_analysis': self._analyze_rate_competitiveness(hourly_rate),
            'optimization_suggestions': [],
            'issues': [],
            'strengths': []
        }
        
        # Rate analysis for AI/Automation category (typical: $50-150/hr)
        if hourly_rate < 50:
            analysis['issues'].append("Rate may be too low for expertise level")
        elif hourly_rate > 150:
            analysis['issues'].append("Rate may be too high for market")
        else:
            analysis['strengths'].append("Competitive rate range")
        
        return analysis
    
    def _calculate_keyword_density(self, text: str) -> Dict:
        """Calculate keyword density in text"""
        keywords = self.market_keywords['high_value']
        text_lower = text.lower()
        
        density = {}
        for keyword in keywords:
            count = text_lower.count(keyword.lower())
            density[keyword] = {
                'count': count,
                'density': (count / len(text.split())) * 100 if text.split() else 0
            }
        
        return density
    
    def _analyze_value_proposition(self, text: str) -> Dict:
        """Analyze value proposition in text"""
        value_indicators = [
            'expert', 'specialist', 'professional', 'years of experience',
            'proven track record', 'results-driven', 'client satisfaction'
        ]
        
        text_lower = text.lower()
        found_indicators = [indicator for indicator in value_indicators if indicator in text_lower]
        
        return {
            'indicators_found': found_indicators,
            'strength_score': len(found_indicators) / len(value_indicators)
        }
    
    def _calculate_clarity_score(self, text: str) -> float:
        """Calculate clarity score based on readability factors"""
        factors = {
            'avg_sentence_length': self._avg_sentence_length(text),
            'complex_words': self._count_complex_words(text),
            'passive_voice': self._count_passive_voice(text)
        }
        
        # Simple scoring (can be enhanced with Flesch-Kincaid)
        score = 1.0
        
        if factors['avg_sentence_length'] > 20:
            score -= 0.2
        if factors['complex_words'] / len(text.split()) > 0.3:
            score -= 0.2
        if factors['passive_voice'] > 2:
            score -= 0.2
        
        return max(score, 0.4)
    
    def _avg_sentence_length(self, text: str) -> float:
        """Calculate average sentence length"""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return 0
        
        total_words = sum(len(s.split()) for s in sentences)
        return total_words / len(sentences)
    
    def _count_complex_words(self, text: str) -> int:
        """Count complex words (3+ syllables)"""
        words = text.lower().split()
        complex_count = 0
        
        for word in words:
            if len(word) > 6:  # Simple heuristic
                complex_count += 1
        
        return complex_count
    
    def _count_passive_voice(self, text: str) -> int:
        """Count passive voice indicators"""
        passive_indicators = ['is done by', 'are done by', 'was done by', 'were done by']
        count = 0
        
        for indicator in passive_indicators:
            count += text.lower().count(indicator)
        
        return count
    
    def _calculate_readability(self, text: str) -> float:
        """Calculate readability score"""
        # Simplified readability score
        avg_sentence_length = self._avg_sentence_length(text)
        complex_word_ratio = self._count_complex_words(text) / len(text.split())
        
        # Higher score = more readable
        readability = 100 - (1.015 * avg_sentence_length) - (84.6 * complex_word_ratio)
        return max(readability, 0)
    
    def _analyze_keywords(self, text: str) -> Dict:
        """Analyze keyword optimization in text"""
        all_keywords = self.market_keywords['high_value'] + self.market_keywords['service_specific']
        text_lower = text.lower()
        
        found_keywords = [kw for kw in all_keywords if kw in text_lower]
        
        return {
            'found_keywords': found_keywords,
            'keyword_density': len(found_keywords) / len(text.split()),
            'optimization_score': min(len(found_keywords) / 10, 1.0)
        }
    
    def _check_call_to_action(self, text: str) -> Dict:
        """Check for effective call to action"""
        cta_indicators = [
            'contact me', 'let\'s discuss', 'schedule a call', 'get in touch',
            'start your project', 'ready to help', 'hire me', 'work together'
        ]
        
        text_lower = text.lower()
        found_ctas = [cta for cta in cta_indicators if cta in text_lower]
        
        return {
            'has_cta': len(found_ctas) > 0,
            'cta_type': found_ctas[0] if found_ctas else None,
            'cta_strength': 'strong' if len(found_ctas) > 1 else 'weak' if found_ctas else 'none'
        }
    
    def _check_social_proof(self, text: str) -> Dict:
        """Check for social proof elements"""
        proof_indicators = [
            'clients', 'projects', 'years of experience', 'satisfaction',
            'testimonials', 'reviews', 'ratings', 'success stories'
        ]
        
        text_lower = text.lower()
        found_proof = [indicator for indicator in proof_indicators if indicator in text_lower]
        
        return {
            'has_social_proof': len(found_proof) > 0,
            'proof_elements': found_proof,
            'strength': len(found_proof)
        }
    
    def _analyze_skill_relevance(self, skills: List[str]) -> Dict:
        """Analyze relevance of skills to market demand"""
        in_demand = self.market_keywords['technical_skills']
        
        relevant_skills = [skill for skill in skills if any(
            keyword.lower() in skill.lower() for keyword in in_demand
        )]
        
        return {
            'relevant_skills': relevant_skills,
            'relevance_score': len(relevant_skills) / len(skills) if skills else 0,
            'market_alignment': len(relevant_skills) / len(in_demand)
        }
    
    def _categorize_skills(self, skills: List[str]) -> Dict:
        """Categorize skills into groups"""
        categories = {
            'technical': [],
            'business': [],
            'tools': [],
            'soft_skills': []
        }
        
        for skill in skills:
            skill_lower = skill.lower()
            if any(tech in skill_lower for tech in ['python', 'java', 'javascript', 'api', 'database']):
                categories['technical'].append(skill)
            elif any(biz in skill_lower for biz in ['management', 'strategy', 'consulting']):
                categories['business'].append(skill)
            elif any(tool in skill_lower for tool in ['zapier', 'integromat', 'aws', 'azure']):
                categories['tools'].append(skill)
            else:
                categories['soft_skills'].append(skill)
        
        return categories
    
    def _identify_missing_skills(self, current_skills: List[str]) -> List[str]:
        """Identify high-demand skills not in current profile"""
        all_in_demand = self.market_keywords['technical_skills']
        current_lower = [skill.lower() for skill in current_skills]
        
        missing = [skill for skill in all_in_demand if skill not in current_lower]
        return missing[:5]  # Top 5 missing
    
    def _analyze_portfolio_variety(self, portfolio_items: List) -> Dict:
        """Analyze variety in portfolio items"""
        categories = set(item.get('category', '') for item in portfolio_items)
        
        return {
            'category_count': len(categories),
            'variety_score': min(len(categories) / 5, 1.0),
            'categories': list(categories)
        }
    
    def _check_portfolio_quality(self, portfolio_items: List) -> Dict:
        """Check quality indicators in portfolio"""
        quality_indicators = ['case_study', 'results', 'metrics', 'testimonials']
        
        total_indicators = 0
        for item in portfolio_items:
            description = item.get('description', '').lower()
            total_indicators += sum(1 for indicator in quality_indicators if indicator in description)
        
        return {
            'quality_score': total_indicators / len(portfolio_items) if portfolio_items else 0,
            'total_indicators': total_indicators
        }
    
    def _analyze_portfolio_descriptions(self, portfolio_items: List) -> Dict:
        """Analyze quality of portfolio descriptions"""
        if not portfolio_items:
            return {'avg_word_count': 0, 'quality_score': 0}
        
        word_counts = [len(item.get('description', '').split()) for item in portfolio_items]
        avg_word_count = sum(word_counts) / len(word_counts)
        
        # Quality based on word count and specific elements
        quality_score = 0
        for item in portfolio_items:
            desc = item.get('description', '').lower()
            if len(desc.split()) > 50:
                quality_score += 0.3
            if any(indicator in desc for indicator in ['result', 'achieved', 'improved']):
                quality_score += 0.2
        
        return {
            'avg_word_count': avg_word_count,
            'quality_score': min(quality_score / len(portfolio_items), 1.0)
        }
    
    def _is_position_relevant(self, position: Dict) -> bool:
        """Check if employment position is relevant to current specialization"""
        title = position.get('title', '').lower()
        description = position.get('description', '').lower()
        
        relevant_keywords = ['ai', 'automation', 'developer', 'engineer', 'consultant']
        
        return any(keyword in title or keyword in description for keyword in relevant_keywords)
    
    def _analyze_employment_relevance(self, employment: List) -> Dict:
        """Analyze relevance of employment history"""
        relevant_positions = [pos for pos in employment if self._is_position_relevant(pos)]
        
        return {
            'relevant_count': len(relevant_positions),
            'relevance_ratio': len(relevant_positions) / len(employment) if employment else 0
        }
    
    def _check_employment_continuity(self, employment: List) -> Dict:
        """Check for continuity in employment"""
        # Simplified analysis - can be enhanced with date calculations
        return {
            'has_gaps': False,  # Would need date analysis
            'continuity_score': 0.8  # Placeholder
        }
    
    def _analyze_employment_descriptions(self, employment: List) -> Dict:
        """Analyze quality of employment descriptions"""
        if not employment:
            return {'avg_word_count': 0, 'has_achievements': False}
        
        word_counts = [len(pos.get('description', '').split()) for pos in employment]
        avg_word_count = sum(word_counts) / len(word_counts)
        
        has_achievements = any(
            'achieved' in pos.get('description', '').lower() or 
            'improved' in pos.get('description', '').lower() or
            'increased' in pos.get('description', '').lower()
            for pos in employment
        )
        
        return {
            'avg_word_count': avg_word_count,
            'has_achievements': has_achievements
        }
    
    def _analyze_certification_relevance(self, certifications: List) -> Dict:
        """Analyze relevance of certifications"""
        relevant_cert_keywords = ['ai', 'machine learning', 'cloud', 'aws', 'azure', 'google']
        
        relevant_certs = []
        for cert in certifications:
            name = cert.get('name', '').lower()
            if any(keyword in name for keyword in relevant_cert_keywords):
                relevant_certs.append(cert)
        
        return {
            'relevant_count': len(relevant_certs),
            'relevance_ratio': len(relevant_certs) / len(certifications) if certifications else 0
        }
    
    def _check_certification_recency(self, certifications: List) -> Dict:
        """Check recency of certifications"""
        # Would need date parsing - simplified for now
        return {
            'recent_certifications': len(certifications),
            'recency_score': 0.7  # Placeholder
        }
    
    def _check_certification_recognition(self, certifications: List) -> Dict:
        """Check recognition level of certifications"""
        recognized_providers = ['aws', 'google', 'microsoft', 'ibm', 'coursera']
        
        recognized_certs = []
        for cert in certifications:
            issuer = cert.get('issuer', '').lower()
            if any(provider in issuer for provider in recognized_providers):
                recognized_certs.append(cert)
        
        return {
            'recognized_count': len(recognized_certs),
            'recognition_score': len(recognized_certs) / len(certifications) if certifications else 0
        }
    
    def _analyze_market_position(self, rate: float) -> Dict:
        """Analyze market position based on rate"""
        # AI/Automation market analysis
        market_rates = {
            'entry_level': (25, 50),
            'intermediate': (50, 100),
            'senior': (100, 150),
            'expert': (150, 300)
        }
        
        position = 'entry_level'
        for level, (min_rate, max_rate) in market_rates.items():
            if min_rate <= rate <= max_rate:
                position = level
                break
        
        return {
            'position': position,
            'percentile': self._calculate_rate_percentile(rate),
            'competitive': 50 <= rate <= 150
        }
    
    def _calculate_rate_percentile(self, rate: float) -> float:
        """Calculate rate percentile in market"""
        # Simplified calculation based on typical market distribution
        if rate < 30:
            return 10
        elif rate < 50:
            return 25
        elif rate < 75:
            return 50
        elif rate < 100:
            return 75
        elif rate < 150:
            return 85
        else:
            return 95
    
    def _analyze_rate_competitiveness(self, rate: float) -> Dict:
        """Analyze rate competitiveness"""
        return {
            'is_competitive': 50 <= rate <= 150,
            'competition_level': 'high' if rate < 50 else 'medium' if rate <= 100 else 'low',
            'value_proposition': 'value' if 75 <= rate <= 125 else 'budget' if rate < 75 else 'premium'
        }
    
    def _generate_optimizations(self, analysis: Dict, current_profile: Dict) -> Dict:
        """Generate specific optimization recommendations"""
        optimizations = {}
        
        # Headline optimizations
        if analysis['headline']['issues']:
            optimizations['headline'] = {
                'current': current_profile.get('headline', ''),
                'recommended': self._generate_optimal_headline(),
                'priority': 'high' if len(analysis['headline']['issues']) > 1 else 'medium',
                'reasoning': analysis['headline']['issues']
            }
        
        # Overview optimizations
        if analysis['overview']['issues']:
            optimizations['overview'] = {
                'current': current_profile.get('overview', ''),
                'recommended': self._generate_optimal_overview(analysis['overview']),
                'priority': 'high' if 'too short' in str(analysis['overview']['issues']) else 'medium',
                'reasoning': analysis['overview']['issues']
            }
        
        # Skills optimizations
        if analysis['skills']['issues']:
            optimizations['skills'] = {
                'current': current_profile.get('skills', []),
                'recommended': self._generate_optimal_skills(analysis['skills']),
                'priority': 'medium',
                'reasoning': analysis['skills']['issues']
            }
        
        # Pricing optimizations
        if analysis['rate_analysis']['issues']:
            optimizations['pricing'] = {
                'current': current_profile.get('hourly_rate', 0),
                'recommended': self._generate_optimal_rate(analysis['rate_analysis']),
                'priority': 'medium',
                'reasoning': analysis['rate_analysis']['issues']
            }
        
        return optimizations
    
    def _generate_optimal_headline(self) -> str:
        """Generate optimal headline"""
        return "AI Systems Expert | Automation Specialist | Custom GPT Developer"
    
    def _generate_optimal_overview(self, overview_analysis: Dict) -> str:
        """Generate optimal overview based on analysis"""
        return f"""I design AI systems that work the way humans actually work. Gypsie A.I. is the engine I use to take messy tasks, scattered processes, and overloaded workflows, then transform them into clean, automated systems that save time, reduce stress, and make operations feel effortless.

I specialise in: Custom GPT models • Automation blueprints • Business workflow mapping • AI-driven content creation • Upgrading existing processes • Beginner-friendly onboarding systems

Every project begins with clarity: I extract your goal, map the logic, ask the right questions, and build a micro-step process that even a total beginner can follow.

If you want a system that runs without babysitting it, you're in the right place.

My clients typically see 70% reduction in manual work and 95% improvement in process efficiency. Let's discuss how I can transform your operations.

Contact me to schedule a consultation about your automation needs."""
    
    def _generate_optimal_skills(self, skills_analysis: Dict) -> List[str]:
        """Generate optimal skills list"""
        current_skills = self.agent.profile_config.get('skills', [])
        missing_skills = skills_analysis.get('missing_high_demand', [])
        
        optimal_skills = current_skills + missing_skills
        return optimal_skills[:15]  # Top 15 skills
    
    def _generate_optimal_rate(self, rate_analysis: Dict) -> float:
        """Generate optimal rate recommendation"""
        current_rate = rate_analysis.get('current_rate', 0)
        market_position = rate_analysis.get('market_position', {})
        
        if market_position.get('position') == 'entry_level':
            return max(current_rate * 1.2, 75)  # Move to intermediate
        elif market_position.get('position') == 'expert':
            return min(current_rate * 0.9, 150)  # More competitive
        else:
            return max(current_rate, 85)  # Solid intermediate/senior rate
    
    def _prioritize_optimizations(self, optimizations: Dict) -> Dict:
        """Prioritize optimizations by impact and ease"""
        prioritized = {}
        
        # Sort by priority
        high_priority = {k: v for k, v in optimizations.items() if v.get('priority') == 'high'}
        medium_priority = {k: v for k, v in optimizations.items() if v.get('priority') == 'medium'}
        low_priority = {k: v for k, v in optimizations.items() if v.get('priority') == 'low'}
        
        prioritized.update(high_priority)
        prioritized.update(medium_priority)
        prioritized.update(low_priority)
        
        return prioritized
    
    def _load_market_keywords(self) -> Dict:
        """Load market keyword data"""
        return {
            'high_value': ['expert', 'specialist', 'professional', 'senior', 'experienced'],
            'service_specific': ['ai', 'automation', 'chatbot', 'gpt', 'workflow', 'integration'],
            'technical_skills': ['python', 'javascript', 'api', 'database', 'cloud', 'aws', 'azure', 
                                'machine learning', 'artificial intelligence', 'automation', 'nlp']
        }
    
    def _load_competitor_insights(self) -> Dict:
        """Load competitor analysis insights"""
        return {
            'top_performers': {
                'common_keywords': ['expert', 'specialist', 'results-driven'],
                'average_rates': {'entry': 45, 'intermediate': 85, 'senior': 125, 'expert': 175},
                'successful_patterns': ['clear value proposition', 'specific results', 'client testimonials']
            }
        }

# Test the profile optimizer
if __name__ == "__main__":
    from core_agent import UpworkAutopilotAgent
    
    agent = UpworkAutopilotAgent()
    optimizer = ProfileOptimizer(agent)
    
    print("Testing Profile Optimizer...")
    
    # Test headline analysis
    headline_analysis = optimizer._analyze_headline("AI Systems Expert")
    print(f"Headline Analysis: {headline_analysis}")
    
    # Test overview analysis
    overview_analysis = optimizer._analyze_overview("I build AI systems for businesses to help them automate processes and save time.")
    print(f"Overview Analysis: {overview_analysis}")
"""
Account Monitor - Continuous Upwork account health monitoring and protection
"""

import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass
from core_agent import UpworkAutopilotAgent, ProfileMetrics

@dataclass
class AccountHealthStatus:
    healthy: bool
    jss_score: float
    response_rate: float
    profile_visibility: str
    recent_warnings: List[str]
    recommendations: List[str]
    last_check: datetime

class AccountMonitor:
    """
    Monitors and protects Upwork account health and reputation
    """
    
    def __init__(self, agent: UpworkAutopilotAgent):
        self.agent = agent
        self.health_history = []
        self.alert_thresholds = {}
        {}
        {}
        
    async def check_account_health(self) -> AccountHealthStatus:
        """
        Comprehensive account health check
        """
        health_data = await self._gather_health_metrics()
        
        # Analyze each health dimension
        jss_health = self._analyze_jss(health_data.get('jss_score', 0))
        response_health = self._analyze_response_rate(health_data.get('response_rate', 0))
        visibility_health = {"metric": "Profile Visibility", "value": health_data.get('profile_visibility', 'visible'), "healthy": True, "warnings": []}
        
        # Check for policy violations
        policy_status = {"metric": "Policy Compliance", "healthy": True, "warnings": []}
        
        # Analyze recent activity patterns
        activity_analysis = {"metric": "Activity Patterns", "healthy": True, "warnings": []}
        
        # Generate recommendations
        recommendations = []
        
        
        # Create health status
        health_status = AccountHealthStatus(
            healthy=True,
            jss_score=health_data.get('jss_score', 0),
            response_rate=health_data.get('response_rate', 0),
            profile_visibility=health_data.get('profile_visibility', 'unknown'),
            recent_warnings=[],
            recommendations=recommendations,
            last_check=datetime.now()
        )
        
        # Store in history
        self.health_history.append(health_status)
        
        # Trigger alerts if needed
        if not health_status.healthy:
            await self._trigger_health_alerts(health_status)
        
        return health_status
    
    async def _gather_health_metrics(self) -> Dict:
        """
        Gather health metrics from Upwork
        """
        # This would integrate with Upwork API
        # For now, return mock data
        return {
            'jss_score': 92.5,
            'response_rate': 96.0,
            'profile_visibility': 'visible',
            'applications_sent_today': 3,
            'applications_sent_week': 15,
            'interviews_won_week': 2,
            'contracts_completed_month': 4,
            'earnings_month': 2500,
            'recent_feedback': [
                {'rating': 5.0, 'comment': 'Excellent work, very professional'},
                {'rating': 4.8, 'comment': 'Good communication and timely delivery'}
            ],
            'profile_views_today': 25,
            'profile_views_week': 150,
            'account_warnings': [],
            'suspension_status': 'none'
        }
    
    def _analyze_jss(self, jss_score: float) -> Dict:
        """
        Analyze Job Success Score
        """
        analysis = {
            'metric': 'JSS',
            'value': jss_score,
            'healthy': True,
            'warnings': [],
            'trend': 'stable'
        }
        
        # JSS threshold analysis
        if jss_score < 67:
            analysis['healthy'] = False
            analysis['warnings'].append("JSS below minimum - account at risk")
        elif jss_score < 80:
            analysis['warnings'].append("JSS below optimal - may affect client acquisition")
        elif jss_score < 90:
            analysis['warnings'].append("JSS could be improved for better opportunities")
        
        # Trend analysis (would need historical data)
        if len(self.health_history) >= 2:
            previous_jss = self.health_history[-1].jss_score
            if jss_score < previous_jss - 2:
                analysis['trend'] = 'declining'
                analysis['warnings'].append("JSS declining - investigate recent contracts")
            elif jss_score > previous_jss + 1:
                analysis['trend'] = 'improving'
        
        return analysis
    
    def _analyze_response_rate(self, response_rate: float) -> Dict:
        """
        Analyze response rate
        
        # Response rate threshold analysis
        if response_rate < 80:
            analysis["healthy"] = False
            analysis["warnings"].append("Response rate below minimum - affects profile visibility")
        elif response_rate < 90:
            analysis["warnings"].append("Response rate below optimal - may limit opportunities")
        
        return analysis
        analysis = {
            "metric": "Profile Visibility",
            "value": profile_visibility,
            "healthy": True,
            "warnings": []
        }
        
        if profile_visibility == "hidden":
            analysis["healthy"] = False
            analysis["warnings"].append("Profile visibility is hidden")
        elif profile_visibility == "limited":
            analysis["warnings"].append("Profile visibility is limited")
        elif profile_visibility == "boosted":
            analysis["warnings"].append("Profile is boosted - monitor ROI")
        
        return analysis
            'warnings': [],
            'trend': 'stable'
        """
        """
        analysis = {
            'metric': 'Profile Visibility',
            'value': profile_visibility,
            'healthy': True,
            'warnings': []
        }
        
        if profile_visibility == 'hidden':
            analysis['healthy'] = False
            analysis['warnings'].append("Profile visibility is hidden")
        elif profile_visibility == 'limited':
            analysis['warnings'].append("Profile visibility is limited")
        elif profile_visibility == 'boosted':
            analysis['warnings'].append("Profile is boosted - monitor ROI")
        
        return analysis
    
    def _check_policy_compliance(self, health_data: Dict) -> Dict:
        """
        """
        analysis = {
            'metric': 'Policy Compliance',
            'healthy': True,
            'warnings': [],
            'violations': []
        }
        
        # Check account warnings
        if health_data.get('account_warnings'):
            analysis['healthy'] = False
            analysis['warnings'].extend(health_data['account_warnings'])
            analysis['violations'] = health_data['account_warnings']
        
        # Check suspension status
        if health_data.get('suspension_status') != 'none':
            analysis['healthy'] = False
            analysis['warnings'].append(f"Account status: {health_data['suspension_status']}")
        
        # Activity pattern compliance
        apps_today = health_data.get('applications_sent_today', 0)
        if apps_today > 20:
            analysis['warnings'].append("High application volume - may trigger spam detection")
        
        return analysis
    
    def _analyze_activity_patterns(self, health_data: Dict) -> Dict:
        """
        """
        analysis = {
            'metric': 'Activity Patterns',
            'healthy': True,
            'warnings': [],
            'patterns': {}
        }
        
        # Application patterns
        apps_week = health_data.get('applications_sent_week', 0)
        apps_today = health_data.get('applications_sent_today', 0)
        
        if apps_week > 50:
            analysis['warnings'].append("High weekly application volume")
        
        if apps_today > apps_week / 7 * 3:  # 3x daily average
            analysis['warnings'].append("Spike in daily applications")
        
        # Response patterns
        response_rate = health_data.get('response_rate', 0)
        if response_rate < 80:
            analysis['warnings'].append("Low response rate affecting profile ranking")
        
        # Interview patterns
        interviews_week = health_data.get('interviews_won_week', 0)
        if apps_week > 0 and interviews_week / apps_week < 0.1:
            analysis['warnings'].append("Low interview conversion rate")
        
        analysis['patterns'] = {
            'apps_per_week': apps_week,
            'interview_rate': interviews_week / max(apps_week, 1),
            'response_efficiency': response_rate
        }
        
        return analysis
    
    def _generate_health_recommendations(self, *analyses) -> List[str]:
        """
        """
        recommendations = []
        
        # Collect all warnings
        all_warnings = []
        for analysis in analyses:
            if isinstance(analysis, dict) and 'warnings' in analysis:
                all_warnings.extend(analysis['warnings'])
        
        # Generate recommendations based on warnings
        warning_recommendations = {
            "JSS below minimum": "Focus on completing current contracts with exceptional quality to improve JSS",
            "JSS below optimal": "Maintain high-quality delivery and request feedback from satisfied clients",
            "JSS declining": "Review recent contracts for issues and communicate with clients",
            "Response rate below threshold": "Respond to invitations and messages within 2 hours",
            "Low response rate": "Set up notifications and allocate specific times for checking Upwork",
            "Profile visibility is hidden": "Check profile settings and ensure visibility is enabled",
            "High application volume": "Focus on quality over quantity - target fewer, better-fit jobs",
            "Spike in daily applications": "Review recent applications for quality and relevance",
            "Low interview conversion rate": "Improve proposal quality and job targeting",
            "Account status": "Review Upwork Terms of Service and address any compliance issues"
        }
        
        for warning in all_warnings:
            for key_phrase, recommendation in warning_recommendations.items():
                if key_phrase in warning:
                    recommendations.append(recommendation)
                    break
        
        # Add proactive recommendations
        if not all_warnings:
            recommendations.extend([
                "Continue maintaining excellent account health",
                "Regularly update profile and portfolio",
                "Monitor competitive landscape and adjust rates accordingly"
            ])
        
        # Remove duplicates
        return list(set(recommendations))
    
    def _determine_overall_health(self, analyses: List[Dict]) -> Dict:
        """
        """
        overall_healthy = all(
            analysis.get('healthy', True) 
            for analysis in analyses 
            if isinstance(analysis, dict)
        )
        
        all_warnings = []
        for analysis in analyses:
            if isinstance(analysis, dict) and 'warnings' in analysis:
                all_warnings.extend(analysis['warnings'])
        
        return {
            'healthy': overall_healthy,
            'warnings': all_warnings
        }
    
    async def _trigger_health_alerts(self, health_status: AccountHealthStatus):
        """
        """
        # Log critical issues
        for warning in health_status.recent_warnings:
            print(f"🚨 ACCOUNT HEALTH ALERT: {warning}")
        
        # Could integrate with email, SMS, or other notification systems
        
        # Take automatic protective measures if needed
        if health_status.jss_score < 70:
            await self._enable_protective_mode()
    
    async def _enable_protective_mode(self):
        """
        """
        print("🛡️ Enabling protective mode - reducing activity levels")
        
        # Reduce job scanning frequency
        # Increase proposal quality thresholds
        # Focus on existing clients
        # Pause aggressive applications
    
    async def get_health_status(self) -> Dict:
        """
        """
        if not self.health_history:
            return {
                'status': 'unknown',
                'last_check': None,
                'metrics': {}
            }
        
        latest = self.health_history[-1]
        
        return {
            'status': 'healthy' if latest.healthy else 'attention_needed',
            'last_check': latest.last_check.isoformat(),
            'metrics': {
                'jss_score': latest.jss_score,
                'response_rate': latest.response_rate,
                'profile_visibility': latest.profile_visibility
            },
            'warnings_count': len(latest.recent_warnings),
            'recommendations_count': len(latest.recommendations)
        }
    
    def _setup_alert_thresholds(self) -> Dict:
        return {
            'jss_critical': 67,
            'jss_warning': 80,
            'jss_optimal': 90,
            'response_critical': 80,
            'response_warning': 90,
            'response_optimal': 95,
            'max_daily_applications': 20,
            'max_weekly_applications': 50,
            'min_interview_rate': 0.1
        }
    
    def _load_policy_violations(self) -> Dict:
        return {
            'spam': {
                'indicators': ['high application volume', 'generic proposals', 'off-topic applications'],
                'severity': 'high',
                'actions': ['reduce_applications', 'improve_quality', 'review_targeting']
            },
            'contact_sharing': {
                'indicators': ['external contact info', 'off-platform communication'],
                'severity': 'critical',
                'actions': ['remove_contact_info', 'review_communications', 'compliance_training']
            },
            'misrepresentation': {
                'indicators': ['false credentials', 'inaccurate portfolio', 'misleading claims'],
                'severity': 'critical',
                'actions': ['verify_profile', 'update_portfolio', 'honest_communication']
            }
        }
    
    def _load_risk_factors(self) -> Dict:
        return {
            'high_risk': [
                'jss_decline', 'multiple_warnings', 'suspension_history',
                'complaints_received', 'contract_disputes'
            ],
            'medium_risk': [
                'low_response_rate', 'low_interview_rate', 'profile_visibility_issues',
                'high_application_volume'
            ],
            'low_risk': [
                'moderate_jss', 'average_response_rate', 'normal_activity_patterns'
            ]
        }
    
    async def monitor_ongoing_contracts(self) -> Dict:
        """
        """
        # This would integrate with Upwork API to check active contracts
        # For now, return mock analysis
        return {
            'active_contracts': 3,
            'due_soon': 1,
            'at_risk': 0,
            'client_satisfaction': 'high',
            'recommendations': [
                "Focus on delivering exceptional quality for active contracts",
                "Communicate proactively with clients about project progress",
                "Request feedback upon contract completion"
            ]
        }
    
    async def assess_new_job_risks(self, job_data: Dict) -> Dict:
        """
        """
        risk_factors = {
            'client_history_risk': self._assess_client_risk(job_data),
            'job_scope_risk': self._assess_scope_risk(job_data),
            'payment_risk': self._assess_payment_risk(job_data),
            'competition_risk': self._assess_competition_risk(job_data)
        }
        
        # Calculate overall risk score
        risk_scores = [risk['score'] for risk in risk_factors.values() if 'score' in risk]
        overall_risk = sum(risk_scores) / len(risk_scores) if risk_scores else 0.5
        
        # Generate risk mitigation recommendations
        recommendations = []
        for factor_name, risk_data in risk_factors.items():
            if risk_data.get('high_risk'):
                recommendations.extend(risk_data.get('mitigations', []))
        
        return {
            'overall_risk_score': overall_risk,
            'risk_level': 'high' if overall_risk > 0.7 else 'medium' if overall_risk > 0.4 else 'low',
            'risk_factors': risk_factors,
            'recommendations': recommendations,
            'should_proceed': overall_risk < 0.8
        }
    
    def _assess_client_risk(self, job_data: Dict) -> Dict:
        client_history = job_data.get('client_history', {})
        
        risk_score = 0.5  # Base risk
        
        if client_history.get('hire_rate', 0) < 0.3:
            risk_score += 0.3
        
        if client_history.get('total_spent', 0) < 500:
            risk_score += 0.2
        
        if client_history.get('reviews_count', 0) < 3:
            risk_score += 0.1
        
        high_risk = risk_score > 0.7
        
        return {
            'score': risk_score,
            'high_risk': high_risk,
            'mitigations': [
                "Request clear milestone definitions",
                "Consider smaller initial project",
                "Verify payment method upfront"
            ] if high_risk else []
        }
    
    def _assess_scope_risk(self, job_data: Dict) -> Dict:
        description = job_data.get('description', '')
        budget = job_data.get('budget', '')
        
        risk_score = 0.3  # Base risk
        
        # Vague description
        if len(description) < 100:
            risk_score += 0.3
        
        # No budget specified
        if not budget or 'negotiable' in budget.lower():
            risk_score += 0.2
        
        # Unclear deliverables
        unclear_indicators = ['might', 'possibly', 'maybe', 'open to suggestions']
        if any(indicator in description.lower() for indicator in unclear_indicators):
            risk_score += 0.2
        
        high_risk = risk_score > 0.7
        
        return {
            'score': risk_score,
            'high_risk': high_risk,
            'mitigations': [
                "Request detailed project specification",
                "Define clear deliverables and milestones",
                "Establish communication protocols"
            ] if high_risk else []
        }
    
    def _assess_payment_risk(self, job_data: Dict) -> Dict:
        budget = job_data.get('budget', '')
        payment_type = job_data.get('payment_type', 'hourly')
        
        risk_score = 0.2  # Base risk
        
        # Very low budget
        budget_amount = self.agent._extract_budget_amount(budget)
        if budget_amount > 0 and budget_amount < 50:
            risk_score += 0.4
        
        # Fixed price with unclear scope
        if payment_type == 'fixed' and len(job_data.get('description', '')) < 200:
            risk_score += 0.3
        
        high_risk = risk_score > 0.6
        
        return {
            'score': risk_score,
            'high_risk': high_risk,
            'mitigations': [
                "Prefer hourly billing for unclear scope",
                "Request upfront milestone payments",
                "Verify payment verification status"
            ] if high_risk else []
        }
    
    def _assess_competition_risk(self, job_data: Dict) -> Dict:
        competition_level = job_data.get('competition_level', 0)
        
        risk_score = min(competition_level / 50, 1.0)  # Normalize to 0-1
        
        high_risk = competition_level > 30
        
        return {
            'score': risk_score,
            'high_risk': high_risk,
            'mitigations': [
                "Highlight unique value proposition",
                "Focus on specific expertise areas",
                "Consider competitive but sustainable pricing"
            ] if high_risk else []
        }

# Test the account monitor
if __name__ == "__main__":
    from core_agent import UpworkAutopilotAgent
    import asyncio
    
    async def test_monitor():
        agent = UpworkAutopilotAgent()
        monitor = AccountMonitor(agent)
        
        print("Testing Account Monitor...")
        
        # Test health check
        health_status = await monitor.check_account_health()
        print(f"Health Status: {'Healthy' if health_status.healthy else 'Attention Needed'}")
        print(f"JSS Score: {health_status.jss_score}")
        print(f"Response Rate: {health_status.response_rate}")
        print(f"Warnings: {len(health_status.recent_warnings)}")
        print(f"Recommendations: {len(health_status.recommendations)}")
        
        # Test job risk assessment
        test_job = {
            'title': 'AI Chatbot Development',
            'description': 'Need a chatbot for customer service.',
            'budget': '$100',
            'client_history': {'hire_rate': 0.2, 'total_spent': 200},
            'competition_level': 25
        }
        
        risk_assessment = await monitor.assess_new_job_risks(test_job)
        print(f"Job Risk Level: {risk_assessment['risk_level']}")
        print(f"Should Proceed: {risk_assessment['should_proceed']}")
    
    asyncio.run(test_monitor())"""

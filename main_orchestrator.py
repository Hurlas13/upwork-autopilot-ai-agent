"""
Upwork Autopilot Main Orchestrator
Coordinates all system components and manages the autonomous operation
"""

import json
import logging
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import schedule
import time

from core_agent import UpworkAutopilotAgent, ProfileMetrics
from job_scanner import JobScanner, ScannerConfig
from proposal_engine import ProposalEngine, ProposalManager
from profile_optimizer import ProfileOptimizer
from account_monitor import AccountMonitor
from communication_manager import CommunicationManager

class UpworkAutopilotOrchestrator:
    """
    Main orchestrator that coordinates all autonomous systems
    """
    
    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        self.setup_logging()
        
        # Initialize all components
        self.agent = UpworkAutopilotAgent(self.config.get('profile', {}))
        self.scanner = JobScanner(self.agent)
        self.proposal_engine = ProposalEngine(self.agent)
        self.proposal_manager = ProposalManager()
        self.profile_optimizer = ProfileOptimizer(self.agent)
        self.account_monitor = AccountMonitor(self.agent)
        self.comm_manager = CommunicationManager(self.agent)
        
        # Runtime state
        self.is_running = False
        self.last_scan_time = None
        self.last_optimization_time = None
        self.performance_data = {
            'jobs_scanned': 0,
            'proposals_sent': 0,
            'replies_received': 0,
            'interviews_won': 0,
            'contracts_landed': 0
        }
        
        self.logger.info("Upwork Autopilot Orchestrator initialized")
    
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Create default config
            default_config = {
                "profile": {
                    "skills": ["AI Development", "Process Automation", "Chatbot Development", "API Integration", "Workflow Design"],
                    "hourly_rate": 75,
                    "target_categories": ["AI & Machine Learning", "Process Automation", "Chatbot Development"]
                },
                "scanning": {
                    "interval_minutes": 15,
                    "max_jobs_per_scan": 50,
                    "min_budget": 50,
                    "max_competition": 25
                },
                "proposals": {
                    "max_daily_proposals": 10,
                    "target_response_rate": 95,
                    "auto_send": False
                },
                "optimization": {
                    "profile_check_hours": 24,
                    "performance_review_hours": 168
                }
            }
            
            with open(config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
            
            return default_config
    
    def setup_logging(self):
        """Setup comprehensive logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('upwork_autopilot.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('Orchestrator')
    
    async def start_autonomous_operation(self):
        """
        Start the autonomous operation loop
        """
        self.logger.info("Starting autonomous Upwork operation")
        self.is_running = True
        
        # Setup scheduled tasks
        self._setup_scheduled_tasks()
        
        # Initial startup tasks
        await self._perform_startup_tasks()
        
        # Main operation loop
        while self.is_running:
            try:
                await self._main_operation_cycle()
                await asyncio.sleep(60)  # Check every minute
            except Exception as e:
                self.logger.error(f"Error in main operation cycle: {str(e)}")
                await asyncio.sleep(300)  # Wait 5 minutes on error
    
    def _setup_scheduled_tasks(self):
        """Setup scheduled background tasks"""
        # Job scanning
        schedule.every(self.config['scanning']['interval_minutes']).minutes.do(
            self._scheduled_job_scan
        )
        
        # Profile optimization
        schedule.every(self.config['optimization']['profile_check_hours']).hours.do(
            self._scheduled_profile_optimization
        )
        
        # Performance review
        schedule.every(self.config['optimization']['performance_review_hours']).hours.do(
            self._scheduled_performance_review
        )
        
        # Account health check
        schedule.every(4).hours.do(
            self._scheduled_account_health_check
        )
    
    async def _perform_startup_tasks(self):
        """Perform tasks on system startup"""
        self.logger.info("Performing startup tasks")
        
        # 1. Account health check
        await self.account_monitor.check_account_health()
        
        # 2. Profile analysis and optimization
        profile_optimizations = await self.profile_optimizer.analyze_and_optimize()
        if profile_optimizations:
            self.logger.info(f"Found {len(profile_optimizations)} profile optimizations")
        
        # 3. Initial job scan
        await self._perform_job_scan()
        
        # 4. Check for pending client messages
        await self.comm_manager.check_and_respond_to_messages()
        
        self.logger.info("Startup tasks completed")
    
    async def _main_operation_cycle(self):
        """Main operation cycle that runs continuously"""
        # Run scheduled tasks
        schedule.run_pending()
        
        # Check for urgent items
        await self._check_urgent_items()
        
        # Monitor ongoing conversations
        await self.comm_manager.monitor_ongoing_conversations()
        
        # Update performance metrics
        self._update_performance_metrics()
    
    async def _check_urgent_items(self):
        """Check for and handle urgent items"""
        # Check for urgent client messages
        urgent_messages = await self.comm_manager.check_urgent_messages()
        if urgent_messages:
            self.logger.info(f"Found {len(urgent_messages)} urgent messages")
        
        # Check for high-priority jobs
        urgent_jobs = await self.scanner.check_urgent_jobs()
        if urgent_jobs:
            self.logger.info(f"Found {len(urgent_jobs)} urgent jobs")
            await self._handle_urgent_jobs(urgent_jobs)
    
    async def _handle_urgent_jobs(self, urgent_jobs: List):
        """Handle urgent job opportunities"""
        for job in urgent_jobs:
            try:
                # Generate immediate proposal
                proposal = self.proposal_engine.generate_proposal(job)
                
                # Send for review or auto-send based on config
                if self.config['proposals']['auto_send']:
                    success = await self.comm_manager.send_proposal(proposal, job)
                    if success:
                        self.proposal_manager.track_proposal_outcome(proposal.job_id, 'sent')
                        self.performance_data['proposals_sent'] += 1
                        self.logger.info(f"Auto-sent proposal for job {job.job_id}")
                else:
                    # Save for manual review
                    await self._save_proposal_for_review(proposal, job)
                    self.logger.info(f"Saved proposal for review: {job.job_id}")
                    
            except Exception as e:
                self.logger.error(f"Error handling urgent job {job.job_id}: {str(e)}")
    
    async def _save_proposal_for_review(self, proposal, job):
        """Save proposal for manual review"""
        proposal_data = {
            'job_id': proposal.job_id,
            'job_title': job.title,
            'proposal_content': proposal.content,
            'suggested_bid': proposal.suggested_bid,
            'tone': proposal.tone,
            'word_count': proposal.word_count,
            'personalization_notes': proposal.personalization_notes,
            'generated_at': datetime.now().isoformat(),
            'status': 'pending_review'
        }
        
        # Save to pending proposals file
        try:
            with open('pending_proposals.json', 'r') as f:
                pending = json.load(f)
        except FileNotFoundError:
            pending = []
        
        pending.append(proposal_data)
        
        with open('pending_proposals.json', 'w') as f:
            json.dump(pending, f, indent=2)
    
    def _scheduled_job_scan(self):
        """Scheduled job scanning task"""
        asyncio.create_task(self._perform_job_scan())
    
    async def _perform_job_scan(self):
        """Perform job scanning operation"""
        try:
            self.logger.info("Starting scheduled job scan")
            
            # Fetch jobs
            jobs = self.scanner.fetch_jobs(self.config['scanning']['max_jobs_per_scan'])
            self.performance_data['jobs_scanned'] += len(jobs)
            
            # Qualify jobs
            qualified_jobs = self.agent.scan_job_feeds(jobs)
            
            if qualified_jobs:
                self.logger.info(f"Found {len(qualified_jobs)} qualified jobs")
                
                # Generate proposals for top jobs
                top_jobs = qualified_jobs[:3]  # Top 3 jobs
                for job in top_jobs:
                    proposal = self.proposal_engine.generate_proposal(job)
                    await self._save_proposal_for_review(proposal, job)
            
            self.last_scan_time = datetime.now()
            
        except Exception as e:
            self.logger.error(f"Error in job scan: {str(e)}")
    
    def _scheduled_profile_optimization(self):
        """Scheduled profile optimization task"""
        asyncio.create_task(self._perform_profile_optimization())
    
    async def _perform_profile_optimization(self):
        """Perform profile optimization"""
        try:
            self.logger.info("Starting profile optimization")
            
            optimizations = await self.profile_optimizer.analyze_and_optimize()
            
            if optimizations:
                self.logger.info(f"Found {len(optimizations)} profile optimizations")
                # Apply optimizations (with confirmation if needed)
                
            self.last_optimization_time = datetime.now()
            
        except Exception as e:
            self.logger.error(f"Error in profile optimization: {str(e)}")
    
    def _scheduled_performance_review(self):
        """Scheduled performance review task"""
        asyncio.create_task(self._perform_performance_review())
    
    async def _perform_performance_review(self):
        """Perform comprehensive performance review"""
        try:
            self.logger.info("Starting performance review")
            
            # Generate weekly summary
            summary = self.agent.generate_weekly_summary()
            
            # Analyze proposal performance
            proposal_performance = self.proposal_manager.get_performance_analysis()
            
            # Get account health status
            account_health = await self.account_monitor.get_health_status()
            
            # Create comprehensive report
            report = {
                'period': summary['period'],
                'performance': summary,
                'proposal_analysis': proposal_performance,
                'account_health': account_health,
                'recommendations': self._generate_strategic_recommendations(summary, proposal_performance)
            }
            
            # Save report
            with open(f'performance_report_{datetime.now().strftime("%Y%m%d")}.json', 'w') as f:
                json.dump(report, f, indent=2)
            
            self.logger.info("Performance review completed")
            
        except Exception as e:
            self.logger.error(f"Error in performance review: {str(e)}")
    
    def _generate_strategic_recommendations(self, performance: Dict, proposal_analysis: Dict) -> List[str]:
        """Generate strategic recommendations based on performance data"""
        recommendations = []
        
        # Response rate recommendations
        if performance['response_rate'] < 90:
            recommendations.append("Improve response time - aim for 95%+ response rate")
        
        # Proposal conversion recommendations
        if proposal_analysis.get('conversion_rate', 0) < 20:
            recommendations.append("Optimize proposal templates - conversion rate below 20%")
        
        # Job qualification recommendations
        qualified_ratio = performance['qualified_jobs'] / max(performance['jobs_scanned'], 1)
        if qualified_ratio < 0.3:
            recommendations.append("Adjust job qualification filters - too few qualified jobs")
        
        # JSS recommendations
        if performance['jss_score'] < 90:
            recommendations.append("Focus on delivery quality to improve Job Success Score")
        
        return recommendations
    
    def _scheduled_account_health_check(self):
        """Scheduled account health check task"""
        asyncio.create_task(self._perform_account_health_check())
    
    async def _perform_account_health_check(self):
        """Perform account health check"""
        try:
            health_status = await self.account_monitor.check_account_health()
            
            if not health_status['healthy']:
                self.logger.warning(f"Account health issues detected: {health_status['issues']}")
                # Take corrective actions
                
        except Exception as e:
            self.logger.error(f"Error in account health check: {str(e)}")
    
    def _update_performance_metrics(self):
        """Update internal performance metrics"""
        # This would sync with actual Upwork data
        # For now, update based on tracked activities
        pass
    
    async def get_status_dashboard(self) -> Dict:
        """Get comprehensive status dashboard"""
        return {
            'system_status': 'running' if self.is_running else 'stopped',
            'last_scan': self.last_scan_time.isoformat() if self.last_scan_time else None,
            'last_optimization': self.last_optimization_time.isoformat() if self.last_optimization_time else None,
            'performance': self.performance_data,
            'account_health': await self.account_monitor.get_health_status(),
            'pending_proposals': len(self._get_pending_proposals()),
            'upcoming_tasks': self._get_upcoming_tasks()
        }
    
    def _get_pending_proposals(self) -> List:
        """Get list of pending proposals"""
        try:
            with open('pending_proposals.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []
    
    def _get_upcoming_tasks(self) -> List[Dict]:
        """Get list of upcoming scheduled tasks"""
        jobs = []
        for job in schedule.jobs:
            jobs.append({
                'task': str(job.job_func),
                'next_run': job.next_run.isoformat() if job.next_run else None
            })
        return jobs
    
    async def stop_operation(self):
        """Stop autonomous operation"""
        self.logger.info("Stopping autonomous operation")
        self.is_running = False
        
        # Save final performance data
        final_report = await self.get_status_dashboard()
        with open(f'final_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json', 'w') as f:
            json.dump(final_report, f, indent=2)
        
        self.logger.info("Autonomous operation stopped")

# Command line interface
class CLI:
    """Command line interface for the orchestrator"""
    
    def __init__(self):
        self.orchestrator = None
    
    async def start(self, args):
        """Start the orchestrator"""
        print("🚀 Starting Upwork Autopilot AI Agent")
        print("=" * 50)
        
        self.orchestrator = UpworkAutopilotOrchestrator(args.config if hasattr(args, 'config') else "config.json")
        
        try:
            await self.orchestrator.start_autonomous_operation()
        except KeyboardInterrupt:
            print("\n⏹️  Shutting down gracefully...")
            await self.orchestrator.stop_operation()
            print("✅ Shutdown complete")
    
    async def status(self, args):
        """Show system status"""
        orchestrator = UpworkAutopilotOrchestrator()
        status = await orchestrator.get_status_dashboard()
        
        print("📊 Upwork Autopilot Status")
        print("=" * 30)
        print(f"System Status: {status['system_status']}")
        print(f"Jobs Scanned: {status['performance']['jobs_scanned']}")
        print(f"Proposals Sent: {status['performance']['proposals_sent']}")
        print(f"Replies Received: {status['performance']['replies_received']}")
        print(f"Pending Proposals: {status['pending_proposals']}")
        
        if status['last_scan']:
            print(f"Last Scan: {status['last_scan']}")
    
    async def test_proposal(self, args):
        """Test proposal generation"""
        orchestrator = UpworkAutopilotOrchestrator()
        
        # Create test job
        from job_scanner import JobScanner
        from core_agent import JobListing, JobStatus
        from datetime import datetime
        
        test_job = JobListing(
            job_id='test_001',
            title='AI Automation System',
            description='Need help automating business processes with AI. Currently overwhelmed with manual work.',
            budget='$500-$1,000',
            client_name='Test Company',
            client_history={'hire_rate': 0.75, 'total_spent': 10000},
            posted_date=datetime.now(),
            skills_required=['AI', 'Automation', 'Python'],
            competition_level=10,
            status=JobStatus.QUALIFIED
        )
        
        proposal = orchestrator.proposal_engine.generate_proposal(test_job)
        
        print("📝 Generated Test Proposal")
        print("=" * 30)
        print(f"Suggested Bid: ${proposal.suggested_bid}")
        print(f"Tone: {proposal.tone}")
        print(f"Word Count: {proposal.word_count}")
        print("\nProposal Content:")
        print("-" * 20)
        print(proposal.content)

# Main entry point
async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Upwork Autopilot AI Agent')
    parser.add_argument('command', choices=['start', 'status', 'test-proposal'], 
                       help='Command to run')
    parser.add_argument('--config', default='config.json', 
                       help='Configuration file path')
    
    args = parser.parse_args()
    cli = CLI()
    
    if args.command == 'start':
        await cli.start(args)
    elif args.command == 'status':
        await cli.status(args)
    elif args.command == 'test-proposal':
        await cli.test_proposal(args)

if __name__ == "__main__":
    asyncio.run(main())
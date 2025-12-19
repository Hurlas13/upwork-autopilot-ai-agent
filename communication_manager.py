"""
Communication Manager - Client messaging and follow-up automation
"""

import json
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from core_agent import UpworkAutopilotAgent

@dataclass
class Message:
    message_id: str
    client_id: str
    content: str
    timestamp: datetime
    message_type: str  # 'inquiry', 'proposal_followup', 'interview_request', 'negotiation'
    urgency: str  # 'low', 'medium', 'high', 'critical'
    status: str  # 'unread', 'read', 'responded', 'archived'
    job_id: Optional[str] = None

@dataclass
class Conversation:
    conversation_id: str
    client_id: str
    client_name: str
    job_id: Optional[str]
    job_title: str
    messages: List[Message]
    stage: str  # 'initial', 'negotiation', 'interview_scheduled', 'contract_pending', 'active'
    last_activity: datetime
    priority: str
    next_action: Optional[str] = None

class CommunicationManager:
    """
    Manages all client communications, responses, and follow-ups
    """
    
    def __init__(self, agent: UpworkAutopilotAgent):
        self.agent = agent
        self.active_conversations = []
        self.message_templates = self._load_message_templates()
        self.response_time_targets = self._setup_response_targets()
        self.follow_up_schedules = self._setup_follow_up_schedules()
        
    async def check_and_respond_to_messages(self) -> Dict:
        """
        Check for new messages and respond appropriately
        """
        # Fetch new messages
        new_messages = await self._fetch_new_messages()
        
        if not new_messages:
            return {'processed': 0, 'responses_sent': 0, 'urgent_found': 0}
        
        # Process each message
        processed_count = 0
        responses_sent = 0
        urgent_count = 0
        
        for message in new_messages:
            processed_count += 1
            
            # Determine urgency and priority
            message_analysis = self._analyze_message(message)
            
            if message_analysis['urgency'] in ['high', 'critical']:
                urgent_count += 1
            
            # Generate appropriate response
            if message_analysis['should_respond']:
                response = await self._generate_response(message, message_analysis)
                if response:
                    await self._send_response(response, message)
                    responses_sent += 1
            
            # Update conversation tracking
            await self._update_conversation(message, message_analysis)
        
        return {
            'processed': processed_count,
            'responses_sent': responses_sent,
            'urgent_found': urgent_count,
            'message_summaries': [self._summarize_message(msg) for msg in new_messages]
        }
    
    async def check_urgent_messages(self) -> List[Message]:
        """
        Specifically check for urgent messages requiring immediate attention
        """
        all_messages = await self._fetch_new_messages()
        urgent_messages = []
        
        for message in all_messages:
            analysis = self._analyze_message(message)
            if analysis['urgency'] in ['high', 'critical']:
                urgent_messages.append(message)
        
        return urgent_messages
    
    async def monitor_ongoing_conversations(self) -> Dict:
        """
        Monitor ongoing conversations and trigger follow-ups as needed
        """
        follow_up_actions = []
        
        for conversation in self.active_conversations:
            # Check if follow-up is needed
            follow_up_needed = self._check_follow_up_needed(conversation)
            
            if follow_up_needed['needed']:
                follow_up_action = await self._schedule_follow_up(conversation, follow_up_needed)
                follow_up_actions.append(follow_up_action)
        
        return {
            'conversations_monitored': len(self.active_conversations),
            'follow_ups_scheduled': len(follow_up_actions),
            'actions': follow_up_actions
        }
    
    async def send_proposal(self, proposal, job) -> bool:
        """
        Send proposal through Upwork messaging system
        """
        try:
            # Create proposal message
            proposal_message = self._format_proposal_message(proposal, job)
            
            # Send via Upwork API
            success = await self._send_upwork_message(
                client_id=job.client_id,
                subject=f"Proposal: {job.title}",
                content=proposal_message,
                message_type='proposal'
            )
            
            if success:
                # Track proposal sending
                await self._track_proposal_sent(proposal, job)
            
            return success
            
        except Exception as e:
            print(f"Error sending proposal: {str(e)}")
            return False
    
    async def _fetch_new_messages(self) -> List[Message]:
        """
        Fetch new messages from Upwork
        """
        # This would integrate with Upwork API
        # For now, return mock messages
        mock_messages = [
            Message(
                message_id='msg_001',
                client_id='client_123',
                content='Hi! I saw your proposal for the AI chatbot project. Can you tell me more about your experience with e-commerce integrations?',
                timestamp=datetime.now() - timedelta(hours=1),
                message_type='inquiry',
                urgency='medium',
                status='unread',
                job_id='job_001'
            ),
            Message(
                message_id='msg_002',
                client_id='client_456',
                content='Your proposal looks great. Can we schedule a call this week to discuss details?',
                timestamp=datetime.now() - timedelta(minutes=30),
                message_type='interview_request',
                urgency='high',
                status='unread',
                job_id='job_002'
            ),
            Message(
                message_id='msg_003',
                client_id='client_789',
                content='We need this done ASAP. Are you available to start immediately?',
                timestamp=datetime.now() - timedelta(minutes=15),
                message_type='inquiry',
                urgency='critical',
                status='unread',
                job_id='job_003'
            )
        ]
        
        return mock_messages
    
    def _analyze_message(self, message: Message) -> Dict:
        """
        Analyze message content to determine appropriate response strategy
        """
        content_lower = message.content.lower()
        
        # Determine urgency
        urgency_indicators = {
            'urgent': ['urgent', 'asap', 'immediately', 'as soon as possible', 'need this now'],
            'high': ['call', 'schedule', 'discuss', 'interview', 'available'],
            'medium': ['experience', 'more about', 'tell me', 'can you', 'would you'],
            'low': ['thanks', 'appreciate', 'looking forward', 'no rush']
        }
        
        message_urgency = 'medium'
        for urgency_level, indicators in urgency_indicators.items():
            if any(indicator in content_lower for indicator in indicators):
                message_urgency = urgency_level
                break
        
        # Determine message type and intent
        intent_analysis = self._analyze_message_intent(content_lower)
        
        # Determine if response is needed
        should_respond = (
            message.status == 'unread' and
            '?' in message.content or  # Contains question
            any(intent in content_lower for intent in ['experience', 'available', 'start', 'schedule', 'call'])
        )
        
        # Determine response complexity
        response_complexity = self._assess_response_complexity(content_lower)
        
        return {
            'urgency': message_urgency,
            'intent': intent_analysis,
            'should_respond': should_respond,
            'response_complexity': response_complexity,
            'requires_research': self._requires_research(content_lower),
            'is_negotiation': self._is_negotiation_message(content_lower),
            'is_interview_request': self._is_interview_request(content_lower)
        }
    
    def _analyze_message_intent(self, content: str) -> str:
        """Analyze the intent behind the message"""
        intent_patterns = {
            'experience_inquiry': ['experience', 'have you worked', 'can you show', 'portfolio'],
            'availability_check': ['available', 'start', 'when can you', 'timeline'],
            'technical_question': ['how would you', 'what technology', 'approach', 'method'],
            'budget_negotiation': ['budget', 'price', 'rate', 'cost', 'afford'],
            'interview_request': ['call', 'schedule', 'meeting', 'discuss', 'interview'],
            'project_details': ['details', 'requirements', 'specifications', 'scope'],
            'general_inquiry': ['tell me more', 'interested', 'considering']
        }
        
        for intent, patterns in intent_patterns.items():
            if any(pattern in content for pattern in patterns):
                return intent
        
        return 'general'
    
    def _assess_response_complexity(self, content: str) -> str:
        """Assess how complex the response needs to be"""
        if any(word in content for word in ['how', 'approach', 'technical', 'architecture']):
            return 'high'
        elif any(word in content for word in ['experience', 'portfolio', 'examples']):
            return 'medium'
        else:
            return 'low'
    
    def _requires_research(self, content: str) -> bool:
        """Check if response requires additional research"""
        research_indicators = ['specific technology', 'industry experience', 'similar project']
        return any(indicator in content for indicator in research_indicators)
    
    def _is_negotiation_message(self, content: str) -> bool:
        """Check if message is about negotiation"""
        negotiation_indicators = ['budget', 'price', 'rate', 'cost', 'discount', 'afford']
        return any(indicator in content for indicator in negotiation_indicators)
    
    def _is_interview_request(self, content: str) -> bool:
        """Check if message is requesting an interview"""
        interview_indicators = ['call', 'schedule', 'meeting', 'discuss', 'interview', 'connect']
        return any(indicator in content for indicator in interview_indicators)
    
    async def _generate_response(self, message: Message, analysis: Dict) -> Optional[str]:
        """
        Generate appropriate response based on message analysis
        """
        # Select response template
        template = self._select_response_template(analysis)
        
        # Customize template
        customized_response = self._customize_response_template(template, message, analysis)
        
        # Add personalization
        personalized_response = self._add_response_personalization(customized_response, message)
        
        # Optimize for engagement
        optimized_response = self._optimize_response_for_engagement(personalized_response)
        
        return optimized_response
    
    def _select_response_template(self, analysis: Dict) -> str:
        """Select the best response template based on message analysis"""
        intent = analysis['intent']
        urgency = analysis['urgency']
        
        template_key = f"{intent}_{urgency}"
        
        templates = {
            'experience_inquiry_medium': self._get_experience_inquiry_template(),
            'experience_inquiry_high': self._get_detailed_experience_template(),
            'availability_check_high': self._get_availability_template(),
            'interview_request_high': self._get_interview_template(),
            'budget_negotiation_medium': self._get_negotiation_template(),
            'technical_question_high': self._get_technical_response_template(),
            'general_inquiry_medium': self._get_general_inquiry_template()
        }
        
        return templates.get(template_key, self._get_default_response_template())
    
    def _get_experience_inquiry_template(self) -> str:
        """Template for experience inquiries"""
        return """Hi [Client Name],

Great question about my experience with [Specific Area]. I've worked on [Number] similar projects involving [Specific Technologies/Methods].

Some relevant examples include:
• [Project 1]: [Brief description with result]
• [Project 2]: [Brief description with result]

I'm confident I can bring this experience to your project. Would you like me to share more specific details about any of these projects?

Best regards,
[Your Name]"""
    
    def _get_detailed_experience_template(self) -> str:
        """Template for detailed experience requests"""
        return """Hi [Client Name],

Thank you for your interest in my experience. I have extensive background in [Specific Area] with [X years] of hands-on experience.

My relevant experience includes:
• [Technology/Skill 1]: [Specific experience level and projects]
• [Technology/Skill 2]: [Specific experience level and projects]
• [Technology/Skill 3]: [Specific experience level and projects]

For your specific [Project Type], I've successfully:
• [Accomplishment 1 with metrics]
• [Accomplishment 2 with metrics]
• [Accomplishment 3 with metrics]

I'd be happy to discuss how this applies to your specific requirements. When would be a good time for a brief call?

Best regards,
[Your Name]"""
    
    def _get_availability_template(self) -> str:
        """Template for availability inquiries"""
        return """Hi [Client Name],

Thanks for reaching out about availability. I'm currently [Availability Status] and can start on your project immediately.

My typical availability includes:
• [Hours per week] hours per week
• [Time zone] business hours
• [Response time] response time for messages

I'm ready to begin as soon as you're ready to move forward. What does your timeline look like for getting started?

Best regards,
[Your Name]"""
    
    def _get_interview_template(self) -> str:
        """Template for interview requests"""
        return """Hi [Client Name],

I'd be delighted to schedule a call to discuss your project in more detail.

I'm available at the following times this week:
• [Day 1]: [Time slot 1], [Time slot 2]
• [Day 2]: [Time slot 1], [Time slot 2]
• [Day 3]: [Time slot 1], [Time slot 2]

Please let me know which time works best for you, or suggest an alternative time that's convenient.

Looking forward to our conversation!

Best regards,
[Your Name]"""
    
    def _get_negotiation_template(self) -> str:
        """Template for budget negotiations"""
        return """Hi [Client Name],

Thank you for discussing the budget. I understand you're working within [Their Budget] range.

Given the scope and complexity of your project, my proposed rate reflects:
• [Value point 1]
• [Value point 2]
• [Value point 3]

I'm open to discussing options that work within your budget:
• We could focus on the most critical features first
• I could offer a slight discount for longer-term commitments
• We could adjust the timeline to optimize costs

What aspects of the project are most important to you? This will help me suggest the best approach.

Best regards,
[Your Name]"""
    
    def _get_technical_response_template(self) -> str:
        """Template for technical questions"""
        return """Hi [Client Name],

Great technical question about [Specific Technical Topic]. Here's my approach:

For [Your Project], I would recommend:
• [Technical approach 1]: [Why it's suitable]
• [Technical approach 2]: [Why it's suitable]
• [Technical approach 3]: [Why it's suitable]

This approach would provide:
• [Benefit 1]
• [Benefit 2]
• [Benefit 3]

I have experience implementing this in [Similar Projects] with excellent results. Would you like me to elaborate on any specific aspect?

Best regards,
[Your Name]"""
    
    def _get_general_inquiry_template(self) -> str:
        """Template for general inquiries"""
        return """Hi [Client Name],

Thanks for your message and interest in my proposal. I'm excited about the possibility of working together on your [Project Type].

I believe my experience in [Relevant Area] makes me an excellent fit for your needs. My approach focuses on [Key Value Proposition].

Is there anything specific about my proposal or background you'd like me to clarify? I'm happy to answer any questions you might have.

Looking forward to hearing from you!

Best regards,
[Your Name]"""
    
    def _get_default_response_template(self) -> str:
        """Default response template"""
        return """Hi [Client Name],

Thank you for your message. I appreciate your interest in discussing your project.

I'd be happy to address your questions and discuss how I can help with your needs. Could you let me know what specific aspects you'd like to explore further?

Looking forward to our conversation!

Best regards,
[Your Name]"""
    
    def _customize_response_template(self, template: str, message: Message, analysis: Dict) -> str:
        """Customize template with message-specific details"""
        # Get client and job information
        client_info = self._get_client_info(message.client_id)
        job_info = self._get_job_info(message.job_id) if message.job_id else {}
        
        # Basic customization
        customized = template.replace('[Client Name]', client_info.get('name', 'there'))
        customized = customized.replace('[Your Name]', self.agent.profile_config.get('name', 'Your Name'))
        
        # Add project-specific details
        if job_info:
            customized = customized.replace('[Project Type]', job_info.get('title', 'project'))
            customized = customized.replace('[Specific Area]', self._extract_primary_skill(job_info))
        
        # Add availability details
        if analysis['intent'] == 'availability_check':
            customized = self._add_availability_details(customized)
        
        # Add experience details
        if analysis['intent'] == 'experience_inquiry':
            customized = self._add_experience_details(customized, analysis)
        
        return customized
    
    def _get_client_info(self, client_id: str) -> Dict:
        """Get client information"""
        # This would fetch from Upwork API
        return {'name': 'Client', 'company': 'Company Inc.'}
    
    def _get_job_info(self, job_id: str) -> Dict:
        """Get job information"""
        # This would fetch from job data
        return {'title': 'AI Project', 'skills': ['AI', 'Python', 'Automation']}
    
    def _extract_primary_skill(self, job_info: Dict) -> str:
        """Extract primary skill from job info"""
        skills = job_info.get('skills', [])
        if skills:
            return skills[0]
        return 'AI and automation'
    
    def _add_availability_details(self, template: str) -> str:
        """Add specific availability details"""
        return template.replace('[Availability Status]', 'immediately available').replace(
            '[Hours per week]', '40'
        ).replace('[Time zone]', 'US Eastern').replace('[Response time]', '2-hour')
    
    def _add_experience_details(self, template: str, analysis: Dict) -> str:
        """Add specific experience details"""
        # This would be customized based on actual experience
        return template.replace('[Number]', '5+').replace(
            '[Specific Technologies/Methods]', 'AI systems and process automation'
        )
    
    def _add_response_personalization(self, response: str, message: Message) -> str:
        """Add personalization to response"""
        # Reference specific parts of their message
        content_lower = message.content.lower()
        
        if 'e-commerce' in content_lower:
            response = response.replace('[Similar Projects]', 'e-commerce automation projects')
        elif 'customer service' in content_lower:
            response = response.replace('[Similar Projects]', 'customer service automation')
        
        # Add specific question references
        if '?' in message.content:
            response += f"\n\nTo specifically address your question about {self._extract_question_topic(message.content)}, I..."
        
        return response
    
    def _extract_question_topic(self, content: str) -> str:
        """Extract the main topic from a question"""
        # Simple extraction - can be enhanced
        question_part = content.split('?')[0] if '?' in content else content
        words = question_part.split()
        
        # Find the most relevant noun/keyword
        for word in words:
            if len(word) > 4 and word.lower() not in ['would', 'could', 'should', 'might']:
                return word
        
        return 'your requirements'
    
    def _optimize_response_for_engagement(self, response: str) -> str:
        """Optimize response for maximum engagement"""
        # Ensure there's a clear next step or question
        if not any(word in response.lower() for word in ['when', 'what', 'how', 'would you', 'can you']):
            response += "\n\nWhat questions do you have about moving forward?"
        
        # Add personalization sign-off
        if 'Best regards' not in response:
            response += "\n\nBest regards,\n[Your Name]"
        
        # Check length (aim for 100-200 words)
        words = response.split()
        if len(words) > 250:
            # Trim while preserving key elements
            response = ' '.join(words[:240]) + '...'
        
        return response.strip()
    
    async def _send_response(self, response: str, original_message: Message):
        """Send response through Upwork messaging"""
        try:
            success = await self._send_upwork_message(
                client_id=original_message.client_id,
                subject=f"Re: {original_message.content[:50]}...",
                content=response,
                message_type='response',
                reply_to=original_message.message_id
            )
            
            if success:
                original_message.status = 'responded'
                
        except Exception as e:
            print(f"Error sending response: {str(e)}")
    
    async def _send_upwork_message(self, client_id: str, subject: str, content: str, 
                                  message_type: str, reply_to: str = None) -> bool:
        """
        Send message through Upwork API
        """
        # This would integrate with Upwork API
        # For now, simulate success
        print(f"Sending {message_type} message to {client_id}: {subject}")
        return True
    
    async def _update_conversation(self, message: Message, analysis: Dict):
        """Update conversation tracking"""
        # Find existing conversation or create new one
        conversation = self._find_or_create_conversation(message)
        
        # Add message to conversation
        conversation.messages.append(message)
        conversation.last_activity = message.timestamp
        
        # Update conversation stage
        conversation.stage = self._determine_conversation_stage(conversation, message, analysis)
        
        # Set next action
        conversation.next_action = self._determine_next_action(conversation, analysis)
    
    def _find_or_create_conversation(self, message: Message) -> Conversation:
        """Find existing conversation or create new one"""
        for conv in self.active_conversations:
            if conv.client_id == message.client_id and (not message.job_id or conv.job_id == message.job_id):
                return conv
        
        # Create new conversation
        new_conversation = Conversation(
            conversation_id=f"conv_{message.client_id}_{message.job_id or 'general'}",
            client_id=message.client_id,
            client_name=self._get_client_info(message.client_id).get('name', 'Client'),
            job_id=message.job_id,
            job_title=self._get_job_info(message.job_id).get('title', 'General Inquiry') if message.job_id else 'General Inquiry',
            messages=[message],
            stage='initial',
            last_activity=message.timestamp,
            priority=message.urgency
        )
        
        self.active_conversations.append(new_conversation)
        return new_conversation
    
    def _determine_conversation_stage(self, conversation: Conversation, message: Message, analysis: Dict) -> str:
        """Determine conversation stage based on message and analysis"""
        if analysis['is_interview_request']:
            return 'interview_scheduled'
        elif analysis['is_negotiation']:
            return 'negotiation'
        elif len(conversation.messages) > 3:
            return 'contract_pending'
        else:
            return 'initial'
    
    def _determine_next_action(self, conversation: Conversation, analysis: Dict) -> Optional[str]:
        """Determine next action for conversation"""
        if analysis['is_interview_request']:
            return 'schedule_interview'
        elif analysis['is_negotiation']:
            return 'negotiate_terms'
        elif conversation.stage == 'initial' and len(conversation.messages) >= 2:
            return 'propose_call'
        else:
            return None
    
    def _check_follow_up_needed(self, conversation: Conversation) -> Dict:
        """Check if follow-up is needed for conversation"""
        now = datetime.now()
        time_since_last = now - conversation.last_activity
        
        # Follow-up rules based on stage and time
        follow_up_rules = {
            'initial': {'hours': 48, 'action': 'gentle_follow_up'},
            'negotiation': {'hours': 24, 'action': 'clarification_request'},
            'interview_scheduled': {'hours': 72, 'action': 'interview_confirmation'},
            'contract_pending': {'hours': 12, 'action': 'decision_follow_up'}
        }
        
        rule = follow_up_rules.get(conversation.stage, follow_up_rules['initial'])
        
        if time_since_last > timedelta(hours=rule['hours']):
            return {
                'needed': True,
                'action': rule['action'],
                'time_elapsed_hours': time_since_last.total_seconds() / 3600
            }
        
        return {'needed': False}
    
    async def _schedule_follow_up(self, conversation: Conversation, follow_up_info: Dict) -> Dict:
        """Schedule follow-up action for conversation"""
        follow_up_message = self._generate_follow_up_message(conversation, follow_up_info)
        
        return {
            'conversation_id': conversation.conversation_id,
            'action': follow_up_info['action'],
            'message': follow_up_message,
            'scheduled_for': datetime.now() + timedelta(hours=1)
        }
    
    def _generate_follow_up_message(self, conversation: Conversation, follow_up_info: Dict) -> str:
        """Generate follow-up message"""
        action = follow_up_info['action']
        
        follow_up_templates = {
            'gentle_follow_up': "Hi [Client Name], just wanted to follow up on my previous message. Is there anything I can clarify about my proposal or experience?",
            'clarification_request': "Hi [Client Name], wanted to follow up on our discussion about budget/terms. Are there any specific aspects you'd like me to address?",
            'interview_confirmation': "Hi [Client Name], looking forward to our scheduled call. Is there anything specific you'd like me to prepare or discuss?",
            'decision_follow_up': "Hi [Client Name], just wanted to check in on your decision. I'm very interested in working with you on this project."
        }
        
        template = follow_up_templates.get(action, follow_up_templates['gentle_follow_up'])
        
        return template.replace('[Client Name]', conversation.client_name)
    
    def _format_proposal_message(self, proposal, job) -> str:
        """Format proposal for message sending"""
        return f"""Subject: Proposal for {job.title}

Dear {job.client_name},

Thank you for considering my application. Here's my proposal:

{proposal.content}

**Proposed Budget: ${proposal.suggested_bid}**

I'm confident I can deliver exceptional results for your project. Please let me know if you have any questions or would like to discuss this further.

Best regards,
{self.agent.profile_config.get('name', 'Your Name')}"""
    
    async def _track_proposal_sent(self, proposal, job):
        """Track proposal sending for analytics"""
        tracking_data = {
            'proposal_id': proposal.job_id,
            'job_id': job.job_id,
            'client_id': job.client_id,
            'sent_at': datetime.now().isoformat(),
            'suggested_bid': proposal.suggested_bid,
            'word_count': proposal.word_count,
            'tone': proposal.tone
        }
        
        # Save to tracking file
        try:
            with open('proposal_tracking.json', 'r') as f:
                tracking = json.load(f)
        except FileNotFoundError:
            tracking = []
        
        tracking.append(tracking_data)
        
        with open('proposal_tracking.json', 'w') as f:
            json.dump(tracking, f, indent=2)
    
    def _summarize_message(self, message: Message) -> Dict:
        """Create message summary for reporting"""
        return {
            'message_id': message.message_id,
            'client_id': message.client_id,
            'type': message.message_type,
            'urgency': message.urgency,
            'content_preview': message.content[:100] + '...' if len(message.content) > 100 else message.content,
            'timestamp': message.timestamp.isoformat()
        }
    
    def _load_message_templates(self) -> Dict:
        """Load message templates"""
        return {
            'experience': self._get_experience_inquiry_template(),
            'availability': self._get_availability_template(),
            'interview': self._get_interview_template(),
            'negotiation': self._get_negotiation_template(),
            'technical': self._get_technical_response_template(),
            'general': self._get_general_inquiry_template()
        }
    
    def _setup_response_targets(self) -> Dict:
        """Setup response time targets"""
        return {
            'critical': 30,  # minutes
            'high': 2,       # hours
            'medium': 6,     # hours
            'low': 24        # hours
        }
    
    def _setup_follow_up_schedules(self) -> Dict:
        """Setup follow-up schedule rules"""
        return {
            'initial': 48,    # hours
            'interview': 24,  # hours
            'negotiation': 12, # hours
            'decision': 6     # hours
        }

# Test the communication manager
if __name__ == "__main__":
    from core_agent import UpworkAutopilotAgent
    import asyncio
    
    async def test_communication():
        agent = UpworkAutopilotAgent()
        comm_manager = CommunicationManager(agent)
        
        print("Testing Communication Manager...")
        
        # Test message checking
        message_results = await comm_manager.check_and_respond_to_messages()
        print(f"Processed {message_results['processed']} messages")
        print(f"Sent {message_results['responses_sent']} responses")
        print(f"Found {message_results['urgent_found']} urgent messages")
        
        # Test conversation monitoring
        conv_results = await comm_manager.monitor_ongoing_conversations()
        print(f"Monitoring {conv_results['conversations_monitored']} conversations")
        print(f"Scheduled {conv_results['follow_ups_scheduled']} follow-ups")
    
    asyncio.run(test_communication())
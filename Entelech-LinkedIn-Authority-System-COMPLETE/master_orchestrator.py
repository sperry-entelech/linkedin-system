#!/usr/bin/env python3
"""
Entelech LinkedIn Authority Master Orchestrator
Central coordination system for all LinkedIn automation components
"""

import json
import sqlite3
import schedule
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any
import threading
from dataclasses import dataclass

# Import all LinkedIn automation components
from linkedin_post_scheduler import LinkedInPostScheduler
from linkedin_engagement_bot import LinkedInEngagementBot
from linkedin_connection_bot import LinkedInConnectionBot
from linkedin_dm_sequences import LinkedInDMSequences
from lead_capture_calendar_integration import LinkedInLeadCapture

@dataclass
class SystemMetrics:
    """Daily system performance metrics"""
    date: datetime
    posts_published: int
    engagements_made: int
    connections_sent: int
    messages_sent: int
    leads_captured: int
    meetings_booked: int
    authority_score: float

class LinkedInAuthorityOrchestrator:
    def __init__(self, config_file='config/orchestrator_config.json'):
        """Initialize master orchestrator"""
        self.config = self.load_config(config_file)
        self.db_path = 'linkedin_authority_master.db'
        self.init_database()
        
        # Initialize all system components
        self.post_scheduler = LinkedInPostScheduler()
        self.engagement_bot = LinkedInEngagementBot()
        self.connection_bot = LinkedInConnectionBot()
        self.dm_sequences = LinkedInDMSequences()
        self.lead_capture = LinkedInLeadCapture()
        
        print("🚀 LinkedIn Authority System Initialized")
        self.log_system_event("system_initialized", "Master orchestrator started")
    
    def load_config(self, config_file: str) -> Dict[str, Any]:
        """Load orchestrator configuration"""
        default_config = {
            'system_settings': {
                'timezone': 'America/New_York',
                'business_hours': {
                    'start': '09:00',
                    'end': '17:00'
                },
                'weekend_operation': False,
                'holiday_pause': True
            },
            'daily_limits': {
                'max_posts': 1,
                'max_engagements': 25,
                'max_connections': 25,
                'max_dm_messages': 25,
                'max_operations_per_hour': 15
            },
            'scheduling': {
                'post_time': '12:15',
                'engagement_time': '12:30',
                'connection_time': '14:00',
                'dm_processing_time': '17:00',
                'daily_report_time': '18:00'
            },
            'performance_targets': {
                'monthly_posts': 30,
                'monthly_engagements': 500,
                'monthly_connections': 150,
                'monthly_leads': 25,
                'monthly_meetings': 10
            },
            'tnt_authority_metrics': {
                'case_study_mentions': 0,
                'credibility_reinforcements': 0,
                'value_demonstrations': 0,
                'social_proof_utilization': 0
            }
        }
        
        try:
            with open(config_file, 'r') as f:
                loaded_config = json.load(f)
                # Merge with defaults
                default_config.update(loaded_config)
                return default_config
        except FileNotFoundError:
            print(f"⚠️  Config file {config_file} not found, using defaults")
            return default_config
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing config file: {e}")
            return default_config
    
    def init_database(self):
        """Initialize SQLite database for system tracking"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Create system metrics table
            conn.execute('''
                CREATE TABLE IF NOT EXISTS daily_metrics (
                    id INTEGER PRIMARY KEY,
                    date DATE UNIQUE,
                    posts_published INTEGER DEFAULT 0,
                    engagements_made INTEGER DEFAULT 0,
                    connections_sent INTEGER DEFAULT 0,
                    connections_accepted INTEGER DEFAULT 0,
                    messages_sent INTEGER DEFAULT 0,
                    message_responses INTEGER DEFAULT 0,
                    leads_captured INTEGER DEFAULT 0,
                    meetings_booked INTEGER DEFAULT 0,
                    authority_score REAL DEFAULT 0.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create system events table
            conn.execute('''
                CREATE TABLE IF NOT EXISTS system_events (
                    id INTEGER PRIMARY KEY,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    event_type TEXT,
                    description TEXT,
                    component TEXT,
                    status TEXT DEFAULT 'info'
                )
            ''')
            
            # Create TNT credibility tracking
            conn.execute('''
                CREATE TABLE IF NOT EXISTS tnt_credibility_usage (
                    id INTEGER PRIMARY KEY,
                    date DATE,
                    content_type TEXT,
                    tnt_metric_used TEXT,
                    engagement_result INTEGER DEFAULT 0,
                    lead_attribution INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            print("✅ Database initialized successfully")
            
        except Exception as e:
            print(f"❌ Database initialization failed: {e}")
    
    def log_system_event(self, event_type: str, description: str, component: str = "orchestrator", status: str = "info"):
        """Log system events for monitoring and debugging"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute('''
                INSERT INTO system_events (event_type, description, component, status)
                VALUES (?, ?, ?, ?)
            ''', (event_type, description, component, status))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"❌ Failed to log system event: {e}")
    
    def update_daily_metrics(self, metric_type: str, value: int = 1):
        """Update daily performance metrics"""
        today = datetime.now().date()
        
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Check if record exists for today
            cursor = conn.execute('SELECT id FROM daily_metrics WHERE date = ?', (today,))
            if cursor.fetchone():
                # Update existing record
                conn.execute(f'''
                    UPDATE daily_metrics 
                    SET {metric_type} = {metric_type} + ? 
                    WHERE date = ?
                ''', (value, today))
            else:
                # Insert new record
                conn.execute(f'''
                    INSERT INTO daily_metrics (date, {metric_type})
                    VALUES (?, ?)
                ''', (today, value))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"❌ Failed to update daily metrics: {e}")
    
    def schedule_daily_tasks(self):
        """Set up daily automation schedule"""
        config_schedule = self.config['scheduling']
        
        # Daily content posting (lunch time for optimal visibility)
        schedule.every().monday.at(config_schedule['post_time']).do(self.run_content_posting)
        schedule.every().tuesday.at(config_schedule['post_time']).do(self.run_content_posting)
        schedule.every().wednesday.at(config_schedule['post_time']).do(self.run_content_posting)
        schedule.every().thursday.at(config_schedule['post_time']).do(self.run_content_posting)
        schedule.every().friday.at(config_schedule['post_time']).do(self.run_content_posting)
        
        # Daily engagement activities (post-lunch period)
        schedule.every().monday.at(config_schedule['engagement_time']).do(self.run_engagement_activities)
        schedule.every().tuesday.at(config_schedule['engagement_time']).do(self.run_engagement_activities)
        schedule.every().wednesday.at(config_schedule['engagement_time']).do(self.run_engagement_activities)
        schedule.every().thursday.at(config_schedule['engagement_time']).do(self.run_engagement_activities)
        schedule.every().friday.at(config_schedule['engagement_time']).do(self.run_engagement_activities)
        
        # Daily connection requests (afternoon)
        schedule.every().monday.at(config_schedule['connection_time']).do(self.run_connection_requests)
        schedule.every().tuesday.at(config_schedule['connection_time']).do(self.run_connection_requests)
        schedule.every().wednesday.at(config_schedule['connection_time']).do(self.run_connection_requests)
        schedule.every().thursday.at(config_schedule['connection_time']).do(self.run_connection_requests)
        schedule.every().friday.at(config_schedule['connection_time']).do(self.run_connection_requests)
        
        # Daily DM sequence processing (end of business day)
        schedule.every().day.at(config_schedule['dm_processing_time']).do(self.run_dm_sequences)
        
        # Daily lead capture and calendar processing
        schedule.every().day.at("18:00").do(self.run_lead_capture)
        
        # Daily performance report
        schedule.every().day.at("19:00").do(self.generate_daily_report)
        
        print("📅 Daily automation schedule configured:")
        print(f"   - Content posting: Weekdays at {config_schedule['post_time']}")
        print(f"   - Engagement activities: Weekdays at {config_schedule['engagement_time']}")
        print(f"   - Connection requests: Weekdays at {config_schedule['connection_time']}")
        print(f"   - DM processing: Daily at {config_schedule['dm_processing_time']}")
    
    def run_content_posting(self):
        """Execute daily content posting with TNT case study focus"""
        print(f"📝 Running content posting - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        
        try:
            # Post daily content using TNT case study
            result = self.post_scheduler.publish_daily_content()
            
            if result.get('success'):
                self.update_daily_metrics('posts_published', 1)
                self.log_system_event('content_posted', f"Posted: {result.get('post_id')}", 'post_scheduler', 'success')
                
                # Track TNT credibility usage
                if 'tnt' in result.get('content', '').lower():
                    self.track_tnt_credibility('daily_post', result.get('tnt_metric_used'))
            else:
                self.log_system_event('content_posting_failed', result.get('error', 'Unknown error'), 'post_scheduler', 'error')
                
        except Exception as e:
            self.log_system_event('content_posting_error', str(e), 'post_scheduler', 'error')
            print(f"❌ Content posting failed: {e}")
    
    def run_engagement_activities(self):
        """Execute engagement activities on target posts"""
        print(f"💬 Running engagement activities - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        
        try:
            # Engage with target posts using TNT credibility
            results = self.engagement_bot.engage_with_target_posts(max_engagements=25)
            
            successful_engagements = len([r for r in results if r.get('success')])
            self.update_daily_metrics('engagements_made', successful_engagements)
            
            self.log_system_event('engagement_completed', 
                                f"Completed {successful_engagements} engagements", 
                                'engagement_bot', 'success')
            
            # Track TNT credibility mentions in comments
            tnt_mentions = sum(1 for r in results if r.get('tnt_mentioned'))
            if tnt_mentions > 0:
                self.track_tnt_credibility('engagement_comments', f"{tnt_mentions}_mentions")
                
        except Exception as e:
            self.log_system_event('engagement_error', str(e), 'engagement_bot', 'error')
            print(f"❌ Engagement activities failed: {e}")
    
    def run_connection_requests(self):
        """Send targeted connection requests"""
        print(f"🤝 Running connection requests - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        
        try:
            # Send connection requests with TNT credibility
            results = self.connection_bot.send_daily_connections(max_connections=25)
            
            successful_connections = len([r for r in results if r.get('success')])
            self.update_daily_metrics('connections_sent', successful_connections)
            
            self.log_system_event('connections_sent', 
                                f"Sent {successful_connections} connection requests", 
                                'connection_bot', 'success')
            
        except Exception as e:
            self.log_system_event('connection_error', str(e), 'connection_bot', 'error')
            print(f"❌ Connection requests failed: {e}")
    
    def run_dm_sequences(self):
        """Process DM sequences for accepted connections"""
        print(f"📨 Processing DM sequences - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        
        try:
            # Process multi-step DM sequences with TNT social proof
            results = self.dm_sequences.process_daily_sequences()
            
            messages_sent = results.get('messages_sent', 0)
            responses_received = results.get('responses_received', 0)
            
            self.update_daily_metrics('messages_sent', messages_sent)
            self.update_daily_metrics('message_responses', responses_received)
            
            self.log_system_event('dm_sequences_processed', 
                                f"Sent {messages_sent} messages, received {responses_received} responses", 
                                'dm_sequences', 'success')
            
            # Track TNT social proof usage
            if results.get('tnt_social_proof_used', 0) > 0:
                self.track_tnt_credibility('dm_social_proof', f"{results.get('tnt_social_proof_used')}_uses")
                
        except Exception as e:
            self.log_system_event('dm_sequences_error', str(e), 'dm_sequences', 'error')
            print(f"❌ DM sequences failed: {e}")
    
    def run_lead_capture(self):
        """Process lead capture and calendar bookings"""
        print(f"🎯 Processing lead capture - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        
        try:
            # Process leads and calendar bookings
            results = self.lead_capture.process_daily_leads()
            
            leads_captured = results.get('leads_processed', 0)
            meetings_booked = results.get('meetings_booked', 0)
            
            self.update_daily_metrics('leads_captured', leads_captured)
            self.update_daily_metrics('meetings_booked', meetings_booked)
            
            self.log_system_event('lead_capture_completed', 
                                f"Processed {leads_captured} leads, booked {meetings_booked} meetings", 
                                'lead_capture', 'success')
            
        except Exception as e:
            self.log_system_event('lead_capture_error', str(e), 'lead_capture', 'error')
            print(f"❌ Lead capture failed: {e}")
    
    def track_tnt_credibility(self, content_type: str, metric_used: str):
        """Track TNT case study credibility usage for optimization"""
        today = datetime.now().date()
        
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute('''
                INSERT INTO tnt_credibility_usage (date, content_type, tnt_metric_used)
                VALUES (?, ?, ?)
            ''', (today, content_type, metric_used))
            conn.commit()
            conn.close()
            
            # Update config metrics
            self.config['tnt_authority_metrics'][f'{content_type}_mentions'] = \
                self.config['tnt_authority_metrics'].get(f'{content_type}_mentions', 0) + 1
                
        except Exception as e:
            print(f"❌ Failed to track TNT credibility: {e}")
    
    def generate_daily_report(self):
        """Generate daily performance report"""
        print(f"📊 Generating daily report - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        
        today = datetime.now().date()
        
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Get today's metrics
            cursor = conn.execute('''
                SELECT posts_published, engagements_made, connections_sent, 
                       connections_accepted, messages_sent, message_responses,
                       leads_captured, meetings_booked
                FROM daily_metrics WHERE date = ?
            ''', (today,))
            
            metrics = cursor.fetchone()
            
            if metrics:
                report = {
                    'date': str(today),
                    'posts_published': metrics[0] or 0,
                    'engagements_made': metrics[1] or 0,
                    'connections_sent': metrics[2] or 0,
                    'connections_accepted': metrics[3] or 0,
                    'messages_sent': metrics[4] or 0,
                    'message_responses': metrics[5] or 0,
                    'leads_captured': metrics[6] or 0,
                    'meetings_booked': metrics[7] or 0,
                    'connection_acceptance_rate': (metrics[3] / max(metrics[2], 1)) * 100,
                    'message_response_rate': (metrics[5] / max(metrics[4], 1)) * 100,
                    'tnt_credibility_reinforcements': self.config['tnt_authority_metrics'].get('case_study_mentions', 0)
                }
                
                # Save report
                report_file = f"reports/daily_report_{today.strftime('%Y%m%d')}.json"
                with open(report_file, 'w') as f:
                    json.dump(report, f, indent=2)
                
                print("📈 Daily Report Summary:")
                print(f"   Posts: {report['posts_published']}")
                print(f"   Engagements: {report['engagements_made']}")  
                print(f"   Connections Sent: {report['connections_sent']}")
                print(f"   Messages Sent: {report['messages_sent']}")
                print(f"   Leads Captured: {report['leads_captured']}")
                print(f"   Meetings Booked: {report['meetings_booked']}")
                print(f"   TNT Credibility Uses: {report['tnt_credibility_reinforcements']}")
                
                self.log_system_event('daily_report_generated', f"Report saved: {report_file}", 'orchestrator', 'success')
            
            conn.close()
            
        except Exception as e:
            self.log_system_event('daily_report_error', str(e), 'orchestrator', 'error')
            print(f"❌ Daily report generation failed: {e}")
    
    def run_system(self):
        """Main system execution loop"""
        print("🎯 TNT Limousine Case Study Authority System Starting...")
        print("=" * 50)
        print("Key Success Metrics from TNT Implementation:")
        print("- 40% pipeline increase")
        print("- 15+ hours saved weekly") 
        print("- 95% automation rate")
        print("- Immediate ROI timeline")
        print("- 5-day implementation")
        print("=" * 50)
        
        self.schedule_daily_tasks()
        
        print("⏰ System is now running and monitoring schedule...")
        print("Press Ctrl+C to stop the system")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
                
        except KeyboardInterrupt:
            print("\n🛑 System shutdown requested")
            self.log_system_event('system_shutdown', 'Manual shutdown via keyboard interrupt', 'orchestrator', 'info')
            print("✅ LinkedIn Authority System stopped successfully")

def main():
    """Initialize and run the LinkedIn Authority System"""
    orchestrator = LinkedInAuthorityOrchestrator()
    orchestrator.run_system()

if __name__ == "__main__":
    main()
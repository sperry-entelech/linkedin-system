#!/usr/bin/env python3
"""
Entelech LinkedIn Authority System - Database Initialization
Creates and initializes the database schema with default data
"""

import os
import sqlite3
import json
from datetime import datetime, timedelta
from pathlib import Path

class DatabaseInitializer:
    def __init__(self, db_path='linkedin_authority_master.db'):
        """Initialize database setup"""
        self.db_path = db_path
        self.script_dir = Path(__file__).parent
        self.schema_file = self.script_dir / 'schema.sql'
        
    def create_database(self):
        """Create database and execute schema"""
        try:
            # Remove existing database if it exists
            if os.path.exists(self.db_path):
                backup_path = f"{self.db_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                os.rename(self.db_path, backup_path)
                print(f"✅ Existing database backed up to: {backup_path}")
            
            # Create new database
            conn = sqlite3.connect(self.db_path)
            conn.execute("PRAGMA foreign_keys = ON")
            
            # Read and execute schema
            with open(self.schema_file, 'r') as f:
                schema_sql = f.read()
            
            # Execute schema in parts (SQLite doesn't handle multiple statements well)
            statements = schema_sql.split(';')
            for statement in statements:
                statement = statement.strip()
                if statement:
                    conn.execute(statement)
            
            conn.commit()
            print(f"✅ Database created successfully: {self.db_path}")
            
            return conn
            
        except Exception as e:
            print(f"❌ Error creating database: {str(e)}")
            return None
    
    def insert_sample_data(self, conn):
        """Insert sample data for testing and demonstration"""
        try:
            # Sample prospects data
            sample_prospects = [
                {
                    'linkedin_id': 'sample-ceo-transportation',
                    'first_name': 'John',
                    'last_name': 'Anderson',
                    'job_title': 'CEO',
                    'company_name': 'Richmond Transport Solutions',
                    'industry': 'Transportation',
                    'location': 'Richmond, VA',
                    'lead_score': 85,
                    'qualification_stage': 'high_priority',
                    'connection_status': 'accepted'
                },
                {
                    'linkedin_id': 'sample-owner-construction',
                    'first_name': 'Sarah',
                    'last_name': 'Mitchell',
                    'job_title': 'Owner',
                    'company_name': 'Mitchell Construction',
                    'industry': 'Construction',
                    'location': 'Virginia Beach, VA',
                    'lead_score': 75,
                    'qualification_stage': 'qualified',
                    'connection_status': 'pending'
                },
                {
                    'linkedin_id': 'sample-vp-healthcare',
                    'first_name': 'Michael',
                    'last_name': 'Thompson',
                    'job_title': 'VP Operations',
                    'company_name': 'Central VA Medical Group',
                    'industry': 'Healthcare',
                    'location': 'Charlottesville, VA',
                    'lead_score': 70,
                    'qualification_stage': 'qualified',
                    'connection_status': 'accepted'
                }
            ]
            
            for prospect in sample_prospects:
                conn.execute('''
                    INSERT INTO prospects (
                        linkedin_id, first_name, last_name, job_title, 
                        company_name, industry, location, lead_score, 
                        qualification_stage, connection_status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    prospect['linkedin_id'], prospect['first_name'], prospect['last_name'],
                    prospect['job_title'], prospect['company_name'], prospect['industry'],
                    prospect['location'], prospect['lead_score'], prospect['qualification_stage'],
                    prospect['connection_status']
                ))
            
            # Sample content performance data
            sample_content = [
                {
                    'post_id': 'post_tnt_time_savings_1',
                    'post_type': 'case_study',
                    'content_theme': 'time_savings_focus',
                    'published_at': datetime.now() - timedelta(days=7),
                    'views': 1250,
                    'reactions': 45,
                    'comments': 12,
                    'shares': 3,
                    'engagement_rate': 0.048,
                    'leads_generated': 2,
                    'connections_generated': 5
                },
                {
                    'post_id': 'post_tnt_revenue_impact_1',
                    'post_type': 'metrics_reveal',
                    'content_theme': 'revenue_impact',
                    'published_at': datetime.now() - timedelta(days=14),
                    'views': 980,
                    'reactions': 38,
                    'comments': 8,
                    'shares': 2,
                    'engagement_rate': 0.049,
                    'leads_generated': 1,
                    'connections_generated': 3
                }
            ]
            
            for content in sample_content:
                conn.execute('''
                    INSERT INTO content_performance (
                        post_id, post_type, content_theme, published_at,
                        views, reactions, comments, shares, engagement_rate,
                        leads_generated, connections_generated
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    content['post_id'], content['post_type'], content['content_theme'],
                    content['published_at'], content['views'], content['reactions'],
                    content['comments'], content['shares'], content['engagement_rate'],
                    content['leads_generated'], content['connections_generated']
                ))
            
            # Sample system metrics for last 30 days
            base_date = datetime.now() - timedelta(days=30)
            for i in range(30):
                date = base_date + timedelta(days=i)
                # Skip weekends for realistic data
                if date.weekday() < 5:  # Monday = 0, Sunday = 6
                    conn.execute('''
                        INSERT INTO system_metrics (
                            date, posts_published, engagements_made, connections_sent,
                            connections_accepted, messages_sent, message_responses,
                            leads_captured, meetings_booked, connection_acceptance_rate,
                            message_response_rate, post_engagement_rate
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        date.date(), 1, 25, 25, 6, 15, 3, 1, 0,
                        0.24, 0.20, 0.045
                    ))
            
            conn.commit()
            print("✅ Sample data inserted successfully")
            
        except Exception as e:
            print(f"❌ Error inserting sample data: {str(e)}")
    
    def create_directories(self):
        """Create necessary directories"""
        directories = [
            'logs',
            'backups', 
            'exports',
            'templates/email',
            'static/dashboard'
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
            print(f"✅ Created directory: {directory}")
    
    def validate_database(self, conn):
        """Validate database structure and data"""
        try:
            # Check if all tables exist
            cursor = conn.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """)
            tables = [row[0] for row in cursor.fetchall()]
            
            expected_tables = [
                'prospects', 'content_performance', 'message_sequences',
                'system_metrics', 'lead_capture_events', 'connection_requests',
                'engagement_activities', 'email_communications', 
                'system_settings', 'api_usage_log'
            ]
            
            missing_tables = set(expected_tables) - set(tables)
            if missing_tables:
                print(f"❌ Missing tables: {missing_tables}")
                return False
            
            # Check sample data
            cursor = conn.execute("SELECT COUNT(*) FROM prospects")
            prospect_count = cursor.fetchone()[0]
            
            cursor = conn.execute("SELECT COUNT(*) FROM system_settings")
            settings_count = cursor.fetchone()[0]
            
            print(f"✅ Database validation passed")
            print(f"   - {len(tables)} tables created")
            print(f"   - {prospect_count} sample prospects")
            print(f"   - {settings_count} system settings")
            
            return True
            
        except Exception as e:
            print(f"❌ Database validation failed: {str(e)}")
            return False
    
    def generate_config_summary(self):
        """Generate configuration summary for developer reference"""
        config_summary = {
            "database_info": {
                "file_path": os.path.abspath(self.db_path),
                "schema_version": "1.0.0",
                "created_at": datetime.now().isoformat(),
                "tables_count": 10,
                "sample_data_included": True
            },
            "next_steps": [
                "1. Copy .env.example to .env and fill in API credentials",
                "2. Install Python dependencies: pip install -r requirements.txt",
                "3. Configure LinkedIn API access in config/linkedin_api_config.json",
                "4. Set up Calendly integration in config/integrations_config.json", 
                "5. Test individual components before running master orchestrator",
                "6. Run: python master_orchestrator.py to start the system"
            ],
            "important_files": [
                "config/orchestrator_config.json - Main system configuration",
                "config/linkedin_api_config.json - LinkedIn API settings",
                "config/content_config.json - Content templates and strategy",
                "config/targeting_config.json - Prospect targeting criteria",
                "config/integrations_config.json - Third-party integrations"
            ],
            "sample_credentials_needed": [
                "LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET",
                "LINKEDIN_ACCESS_TOKEN (from OAuth flow)",
                "CALENDLY_PERSONAL_ACCESS_TOKEN",
                "Email SMTP credentials for notifications"
            ]
        }
        
        with open('DATABASE_SETUP_SUMMARY.json', 'w') as f:
            json.dump(config_summary, f, indent=2)
        
        print("✅ Configuration summary saved to DATABASE_SETUP_SUMMARY.json")

def main():
    """Main initialization function"""
    print("🚀 Entelech LinkedIn Authority System - Database Initialization")
    print("=" * 60)
    
    initializer = DatabaseInitializer()
    
    # Create necessary directories
    print("\n📁 Creating directories...")
    initializer.create_directories()
    
    # Create database
    print(f"\n🗄️ Creating database...")
    conn = initializer.create_database()
    
    if conn:
        # Insert sample data
        print(f"\n📊 Inserting sample data...")
        initializer.insert_sample_data(conn)
        
        # Validate database
        print(f"\n✅ Validating database...")
        if initializer.validate_database(conn):
            print(f"\n🎉 Database initialization completed successfully!")
        else:
            print(f"\n❌ Database validation failed")
            
        # Generate configuration summary
        print(f"\n📋 Generating setup summary...")
        initializer.generate_config_summary()
        
        conn.close()
        
        print("\n" + "=" * 60)
        print("✅ SETUP COMPLETE")
        print("\nNext steps:")
        print("1. Configure API credentials in .env file")
        print("2. Update configuration files in config/ directory")
        print("3. Install dependencies: pip install -r requirements.txt")
        print("4. Test components individually before full deployment")
        print("5. Run: python master_orchestrator.py")
        print("\nFor detailed setup instructions, see docs/DEVELOPER_HANDOFF.md")
        
    else:
        print("❌ Database initialization failed")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Entelech LinkedIn Authority System - Component Testing Script
Tests all system components individually before full deployment
"""

import os
import sys
import json
import sqlite3
from datetime import datetime
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

class ComponentTester:
    def __init__(self):
        """Initialize component tester"""
        self.project_root = Path(__file__).parent.parent
        self.config_dir = self.project_root / 'config'
        self.test_results = {}
        
        print("🧪 LinkedIn Authority System - Component Testing")
        print("=" * 50)
    
    def test_database_connection(self):
        """Test database connectivity and basic operations"""
        print("\n🗄️ Testing database connection...")
        
        try:
            db_path = self.project_root / 'linkedin_authority_master.db'
            if not db_path.exists():
                print("❌ Database file not found. Run database initialization first.")
                return False
            
            conn = sqlite3.connect(db_path)
            
            # Test basic query
            cursor = conn.execute("SELECT COUNT(*) FROM prospects")
            count = cursor.fetchone()[0]
            
            # Test insert (will rollback)
            test_data = ('test-linkedin-id', 'Test', 'User', 'CEO', 'Test Company')
            conn.execute('''
                INSERT INTO prospects (linkedin_id, first_name, last_name, job_title, company_name)
                VALUES (?, ?, ?, ?, ?)
            ''', test_data)
            
            # Rollback test insert
            conn.rollback()
            conn.close()
            
            print(f"✅ Database connection successful ({count} prospects found)")
            return True
            
        except Exception as e:
            print(f"❌ Database test failed: {e}")
            return False
    
    def test_configuration_files(self):
        """Test that all configuration files are valid and complete"""
        print("\n📋 Testing configuration files...")
        
        config_tests = {
            'orchestrator_config.json': ['scheduling', 'tnt_metrics', 'performance_targets'],
            'linkedin_api_config.json': ['api_settings', 'rate_limits', 'posting_settings'],
            'content_config.json': ['content_strategy', 'content_templates', 'hashtag_strategy'],
            'targeting_config.json': ['prospect_targeting', 'qualification_criteria'],
            'integrations_config.json': ['calendly_integration', 'email_integration']
        }
        
        all_valid = True
        for config_file, required_keys in config_tests.items():
            config_path = self.config_dir / config_file
            
            if not config_path.exists():
                print(f"❌ Missing: {config_file}")
                all_valid = False
                continue
            
            try:
                with open(config_path, 'r') as f:
                    config_data = json.load(f)
                
                missing_keys = [key for key in required_keys if key not in config_data]
                if missing_keys:
                    print(f"❌ {config_file}: Missing keys: {missing_keys}")
                    all_valid = False
                else:
                    print(f"✅ {config_file}: All required keys present")
                    
            except json.JSONDecodeError as e:
                print(f"❌ {config_file}: Invalid JSON - {e}")
                all_valid = False
            except Exception as e:
                print(f"❌ {config_file}: Error - {e}")
                all_valid = False
        
        return all_valid
    
    def test_environment_variables(self):
        """Test environment variable configuration"""
        print("\n🔧 Testing environment variables...")
        
        env_file = self.project_root / '.env'
        if not env_file.exists():
            print("❌ .env file not found. Copy .env.example to .env and configure.")
            return False
        
        # Load environment variables
        try:
            from dotenv import load_dotenv
            load_dotenv(env_file)
            
            # Check critical environment variables
            critical_vars = [
                'LINKEDIN_CLIENT_ID',
                'LINKEDIN_CLIENT_SECRET',
                'CALENDLY_PERSONAL_ACCESS_TOKEN',
                'SMTP_USERNAME'
            ]
            
            missing_vars = []
            placeholder_vars = []
            
            for var in critical_vars:
                value = os.getenv(var)
                if not value:
                    missing_vars.append(var)
                elif 'your-' in value.lower() or 'placeholder' in value.lower():
                    placeholder_vars.append(var)
                else:
                    print(f"✅ {var}: Configured")
            
            if missing_vars:
                print(f"❌ Missing environment variables: {missing_vars}")
                return False
            
            if placeholder_vars:
                print(f"⚠️  Placeholder values detected: {placeholder_vars}")
                print("   Update these with real credentials before production use")
            
            print("✅ Environment variables loaded successfully")
            return True
            
        except ImportError:
            print("❌ python-dotenv not installed. Run: pip install python-dotenv")
            return False
        except Exception as e:
            print(f"❌ Environment variable test failed: {e}")
            return False
    
    def test_api_imports(self):
        """Test that all required modules can be imported"""
        print("\n📦 Testing API module imports...")
        
        test_imports = {
            'requests': 'HTTP requests',
            'schedule': 'Task scheduling', 
            'sqlite3': 'Database operations',
            'flask': 'Web dashboard',
            'pandas': 'Data processing',
            'datetime': 'Date/time handling',
            'json': 'JSON processing'
        }
        
        failed_imports = []
        
        for module, description in test_imports.items():
            try:
                __import__(module)
                print(f"✅ {module}: {description}")
            except ImportError as e:
                print(f"❌ {module}: {description} - {e}")
                failed_imports.append(module)
        
        if failed_imports:
            print(f"❌ Failed to import: {', '.join(failed_imports)}")
            print("Run: pip install -r requirements.txt")
            return False
        
        return True
    
    def test_linkedin_api_mock(self):
        """Test LinkedIn API configuration (mock test - no actual API calls)"""
        print("\n🔗 Testing LinkedIn API configuration...")
        
        try:
            # Load LinkedIn config
            config_file = self.config_dir / 'linkedin_api_config.json'
            with open(config_file, 'r') as f:
                linkedin_config = json.load(f)
            
            # Check required configuration fields
            api_settings = linkedin_config.get('api_settings', {})
            required_fields = ['client_id', 'client_secret', 'redirect_uri', 'scope']
            
            missing_fields = [field for field in required_fields if not api_settings.get(field)]
            if missing_fields:
                print(f"❌ LinkedIn API config missing: {missing_fields}")
                return False
            
            # Check rate limits
            rate_limits = linkedin_config.get('rate_limits', {})
            if not rate_limits:
                print("❌ LinkedIn rate limits not configured")
                return False
            
            print("✅ LinkedIn API configuration appears valid")
            print("   (Note: Actual API credentials will be tested during live operation)")
            return True
            
        except Exception as e:
            print(f"❌ LinkedIn API configuration test failed: {e}")
            return False
    
    def test_calendly_integration_mock(self):
        """Test Calendly integration configuration (mock test)"""
        print("\n📅 Testing Calendly integration configuration...")
        
        try:
            # Load integrations config
            config_file = self.config_dir / 'integrations_config.json'
            with open(config_file, 'r') as f:
                integrations_config = json.load(f)
            
            # Check Calendly configuration
            calendly_config = integrations_config.get('calendly_integration', {})
            api_settings = calendly_config.get('api_settings', {})
            
            required_fields = ['personal_access_token', 'api_base_url', 'user_uri']
            missing_fields = [field for field in required_fields if not api_settings.get(field)]
            
            if missing_fields:
                print(f"❌ Calendly config missing: {missing_fields}")
                return False
            
            # Check event types
            event_types = calendly_config.get('event_types', {})
            if not event_types.get('automation_audit'):
                print("❌ Automation audit event type not configured")
                return False
            
            print("✅ Calendly integration configuration appears valid")
            return True
            
        except Exception as e:
            print(f"❌ Calendly integration test failed: {e}")
            return False
    
    def test_content_templates(self):
        """Test content template loading and validation"""
        print("\n📝 Testing content templates...")
        
        try:
            config_file = self.config_dir / 'content_config.json'
            with open(config_file, 'r') as f:
                content_config = json.load(f)
            
            # Check content templates
            content_templates = content_config.get('content_templates', {})
            
            required_themes = ['time_savings_focus', 'revenue_impact', 'industry_expertise', 'behind_the_scenes']
            missing_themes = [theme for theme in required_themes if theme not in content_templates]
            
            if missing_themes:
                print(f"❌ Missing content themes: {missing_themes}")
                return False
            
            # Validate template structure
            total_templates = 0
            for theme, templates in content_templates.items():
                if not isinstance(templates, list) or len(templates) == 0:
                    print(f"❌ No templates found for theme: {theme}")
                    return False
                
                for template in templates:
                    if not template.get('template_id') or not template.get('content'):
                        print(f"❌ Invalid template structure in theme: {theme}")
                        return False
                
                total_templates += len(templates)
            
            print(f"✅ Content templates valid ({total_templates} templates across {len(required_themes)} themes)")
            return True
            
        except Exception as e:
            print(f"❌ Content templates test failed: {e}")
            return False
    
    def test_targeting_configuration(self):
        """Test prospect targeting configuration"""
        print("\n🎯 Testing targeting configuration...")
        
        try:
            config_file = self.config_dir / 'targeting_config.json'
            with open(config_file, 'r') as f:
                targeting_config = json.load(f)
            
            # Check prospect targeting
            prospect_targeting = targeting_config.get('prospect_targeting', {})
            primary_targets = prospect_targeting.get('primary_targets', {})
            
            required_fields = ['job_titles', 'industries', 'company_sizes', 'locations']
            missing_fields = [field for field in required_fields if not primary_targets.get(field)]
            
            if missing_fields:
                print(f"❌ Targeting configuration missing: {missing_fields}")
                return False
            
            # Check qualification criteria
            qualification = targeting_config.get('qualification_criteria', {})
            if not qualification:
                print("❌ Qualification criteria not configured")
                return False
            
            # Count targeting options
            job_titles = len(primary_targets.get('job_titles', []))
            industries = len(primary_targets.get('industries', []))
            locations = len(primary_targets.get('locations', []))
            
            print(f"✅ Targeting configuration valid")
            print(f"   - {job_titles} job titles, {industries} industries, {locations} locations")
            return True
            
        except Exception as e:
            print(f"❌ Targeting configuration test failed: {e}")
            return False
    
    def generate_test_report(self):
        """Generate comprehensive test report"""
        print("\n📊 Generating test report...")
        
        # Calculate overall success rate
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        report = {
            "test_completed_at": datetime.now().isoformat(),
            "overall_status": "PASS" if success_rate == 100 else "FAIL",
            "success_rate": f"{success_rate:.1f}%",
            "tests_passed": passed_tests,
            "tests_total": total_tests,
            "test_results": self.test_results,
            "failed_tests": [test for test, result in self.test_results.items() if not result],
            "recommendations": []
        }
        
        # Add recommendations based on failed tests
        if not self.test_results.get('database_connection', True):
            report["recommendations"].append("Run 'python database/init_database.py' to initialize database")
        
        if not self.test_results.get('environment_variables', True):
            report["recommendations"].append("Configure .env file with actual API credentials")
        
        if not self.test_results.get('api_imports', True):
            report["recommendations"].append("Install missing dependencies with 'pip install -r requirements.txt'")
        
        if success_rate < 100:
            report["recommendations"].append("Resolve failed tests before running the full system")
        else:
            report["recommendations"].append("All tests passed! System is ready for production deployment")
        
        # Save report
        report_file = self.project_root / 'COMPONENT_TEST_REPORT.json'
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"✅ Test report saved to: {report_file}")
        return report
    
    def run_all_tests(self):
        """Execute all component tests"""
        test_suite = [
            ("Database Connection", self.test_database_connection),
            ("Configuration Files", self.test_configuration_files),
            ("Environment Variables", self.test_environment_variables),
            ("API Imports", self.test_api_imports),
            ("LinkedIn API Config", self.test_linkedin_api_mock),
            ("Calendly Integration", self.test_calendly_integration_mock),
            ("Content Templates", self.test_content_templates),
            ("Targeting Configuration", self.test_targeting_configuration)
        ]
        
        print("Running comprehensive system tests...\n")
        
        for test_name, test_function in test_suite:
            try:
                result = test_function()
                self.test_results[test_name.lower().replace(' ', '_')] = result
            except Exception as e:
                print(f"❌ {test_name}: Unexpected error - {e}")
                self.test_results[test_name.lower().replace(' ', '_')] = False
        
        # Generate final report
        report = self.generate_test_report()
        
        print("\n" + "=" * 50)
        print(f"🧪 TEST RESULTS: {report['overall_status']}")
        print(f"Success Rate: {report['success_rate']}")
        print(f"Tests Passed: {report['tests_passed']}/{report['tests_total']}")
        
        if report['failed_tests']:
            print(f"\nFailed Tests: {', '.join(report['failed_tests'])}")
        
        if report['recommendations']:
            print(f"\nRecommendations:")
            for i, rec in enumerate(report['recommendations'], 1):
                print(f"{i}. {rec}")
        
        return report['overall_status'] == 'PASS'

def main():
    """Main testing function"""
    tester = ComponentTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n✅ All tests passed! The system is ready for deployment.")
        print("Run 'python master_orchestrator.py' to start the LinkedIn Authority System.")
    else:
        print("\n❌ Some tests failed. Please resolve the issues before deployment.")
        sys.exit(1)

if __name__ == "__main__":
    main()
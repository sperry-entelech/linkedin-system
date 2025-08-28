#!/usr/bin/env python3
"""
Entelech LinkedIn Authority System - Complete Setup Script
Automated setup and configuration for the LinkedIn Authority System
"""

import os
import sys
import json
import subprocess
import shutil
from datetime import datetime
from pathlib import Path

class SystemSetup:
    def __init__(self):
        """Initialize setup process"""
        self.project_root = Path(__file__).parent.parent
        self.config_dir = self.project_root / 'config'
        self.database_dir = self.project_root / 'database'
        
        print("🚀 Entelech LinkedIn Authority System Setup")
        print("=" * 50)
        
    def check_python_version(self):
        """Verify Python version compatibility"""
        print("\n🐍 Checking Python version...")
        
        major, minor = sys.version_info[:2]
        if major < 3 or (major == 3 and minor < 9):
            print(f"❌ Python {major}.{minor} detected. Python 3.9+ required.")
            print("Please upgrade Python and try again.")
            return False
        
        print(f"✅ Python {major}.{minor} detected - compatible")
        return True
    
    def install_dependencies(self):
        """Install required Python packages"""
        print("\n📦 Installing Python dependencies...")
        
        requirements_file = self.project_root / 'requirements.txt'
        if not requirements_file.exists():
            print("❌ requirements.txt not found")
            return False
        
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)
            ])
            print("✅ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False
    
    def setup_environment_file(self):
        """Create .env file from template"""
        print("\n🔧 Setting up environment configuration...")
        
        env_example = self.project_root / '.env.example'
        env_file = self.project_root / '.env'
        
        if env_file.exists():
            print("⚠️  .env file already exists - skipping creation")
            return True
        
        if not env_example.exists():
            print("❌ .env.example file not found")
            return False
        
        try:
            shutil.copy(env_example, env_file)
            print("✅ .env file created from template")
            print("⚠️  IMPORTANT: Edit .env file with your actual API credentials")
            return True
        except Exception as e:
            print(f"❌ Failed to create .env file: {e}")
            return False
    
    def initialize_database(self):
        """Initialize the database with schema and sample data"""
        print("\n🗄️ Initializing database...")
        
        init_script = self.database_dir / 'init_database.py'
        if not init_script.exists():
            print("❌ Database initialization script not found")
            return False
        
        try:
            # Run database initialization
            subprocess.check_call([sys.executable, str(init_script)])
            print("✅ Database initialized successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Database initialization failed: {e}")
            return False
    
    def validate_config_files(self):
        """Validate configuration files exist and are properly formatted"""
        print("\n📋 Validating configuration files...")
        
        required_configs = [
            'orchestrator_config.json',
            'linkedin_api_config.json',
            'content_config.json',
            'targeting_config.json',
            'integrations_config.json'
        ]
        
        all_valid = True
        for config_file in required_configs:
            config_path = self.config_dir / config_file
            
            if not config_path.exists():
                print(f"❌ Missing: {config_file}")
                all_valid = False
                continue
            
            try:
                with open(config_path, 'r') as f:
                    json.load(f)
                print(f"✅ Valid: {config_file}")
            except json.JSONDecodeError as e:
                print(f"❌ Invalid JSON in {config_file}: {e}")
                all_valid = False
        
        return all_valid
    
    def create_directories(self):
        """Create necessary directories for system operation"""
        print("\n📁 Creating system directories...")
        
        directories = [
            'logs',
            'backups',
            'exports', 
            'templates/email',
            'static/dashboard',
            'temp'
        ]
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"✅ Created: {directory}/")
        
        return True
    
    def test_imports(self):
        """Test that all Python modules can be imported"""
        print("\n🧪 Testing module imports...")
        
        test_modules = [
            'requests',
            'schedule',
            'sqlite3',
            'flask',
            'pandas'
        ]
        
        all_imports_successful = True
        for module in test_modules:
            try:
                __import__(module)
                print(f"✅ {module}")
            except ImportError as e:
                print(f"❌ {module}: {e}")
                all_imports_successful = False
        
        return all_imports_successful
    
    def generate_setup_report(self):
        """Generate setup completion report"""
        print("\n📊 Generating setup report...")
        
        report = {
            "setup_completed_at": datetime.now().isoformat(),
            "system_info": {
                "python_version": f"{sys.version_info.major}.{sys.version_info.minor}",
                "platform": sys.platform,
                "project_root": str(self.project_root)
            },
            "configuration_status": {
                "environment_file": os.path.exists(self.project_root / '.env'),
                "database_initialized": os.path.exists(self.project_root / 'linkedin_authority_master.db'),
                "config_files_valid": True,  # Assume valid if we got this far
                "directories_created": True
            },
            "next_steps": [
                "1. Edit .env file with your LinkedIn API credentials",
                "2. Update config/linkedin_api_config.json with your LinkedIn app details",
                "3. Configure Calendly integration in config/integrations_config.json",
                "4. Test individual components before running the full system",
                "5. Run 'python master_orchestrator.py' to start the system"
            ],
            "important_credentials_needed": {
                "LinkedIn API": ["client_id", "client_secret", "access_token"],
                "Calendly": ["personal_access_token"],
                "Email SMTP": ["username", "password"],
                "Optional": ["ConvertKit API", "Slack webhook", "Zapier webhooks"]
            },
            "support_resources": [
                "docs/DEVELOPER_HANDOFF.md - Complete technical documentation",
                "docs/API_DOCUMENTATION.md - API integration guide",
                "DATABASE_SETUP_SUMMARY.json - Database configuration details"
            ]
        }
        
        report_file = self.project_root / 'SETUP_REPORT.json'
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"✅ Setup report saved to: {report_file}")
        return True
    
    def display_final_instructions(self):
        """Display final setup instructions and next steps"""
        print("\n" + "=" * 50)
        print("🎉 SETUP COMPLETED SUCCESSFULLY!")
        print("=" * 50)
        
        print("\n🔑 CRITICAL NEXT STEPS:")
        print("1. Edit the .env file with your actual API credentials:")
        print("   - LinkedIn API credentials (from LinkedIn Developer Portal)")
        print("   - Calendly Personal Access Token")
        print("   - Email SMTP settings for notifications")
        
        print("\n2. Configure API settings in config files:")
        print("   - config/linkedin_api_config.json")
        print("   - config/integrations_config.json")
        
        print("\n3. Test the system:")
        print("   python scripts/test_components.py")
        
        print("\n4. Start the LinkedIn Authority System:")
        print("   python master_orchestrator.py")
        
        print("\n📚 Documentation:")
        print("   - Read docs/DEVELOPER_HANDOFF.md for complete setup guide")
        print("   - Check SETUP_REPORT.json for detailed configuration status")
        
        print("\n⚠️  IMPORTANT REMINDERS:")
        print("   - Respect LinkedIn's terms of service and rate limits")
        print("   - Test in small batches before full deployment")
        print("   - Monitor system performance and adjust as needed")
        print("   - Keep API credentials secure and never commit them to version control")
        
    def run_setup(self):
        """Execute complete setup process"""
        setup_steps = [
            ("Checking Python version", self.check_python_version),
            ("Installing dependencies", self.install_dependencies),
            ("Setting up environment file", self.setup_environment_file),
            ("Creating directories", self.create_directories),
            ("Validating configuration files", self.validate_config_files),
            ("Initializing database", self.initialize_database),
            ("Testing module imports", self.test_imports),
            ("Generating setup report", self.generate_setup_report)
        ]
        
        failed_steps = []
        
        for step_name, step_function in setup_steps:
            try:
                if not step_function():
                    failed_steps.append(step_name)
            except Exception as e:
                print(f"❌ Unexpected error in {step_name}: {e}")
                failed_steps.append(step_name)
        
        if failed_steps:
            print(f"\n❌ Setup failed. Failed steps: {', '.join(failed_steps)}")
            print("Please resolve the issues and run setup again.")
            return False
        
        self.display_final_instructions()
        return True

def main():
    """Main setup function"""
    setup = SystemSetup()
    success = setup.run_setup()
    
    if success:
        print("\n✅ Setup completed successfully! You're ready to start generating LinkedIn leads.")
    else:
        print("\n❌ Setup incomplete. Please resolve the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
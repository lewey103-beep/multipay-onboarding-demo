#!/usr/bin/env python3
import os, sys, subprocess, json, webbrowser, time
from pathlib import Path

class MacLauncher:
    def __init__(self):
        self.project_dir = Path('/Users/andymacmini/Desktop/CQ')
        os.chdir(self.project_dir)
    
    def print_banner(self):
        print("\n" + "="*60)
        print("🤖 AI STOCK PICKER - MAC LAUNCHER")
        print("="*60 + "\n")
    
    def install_deps(self):
        print("📦 Checking dependencies...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'yfinance', 'pandas', 'apscheduler', 'flask', 'plotly'], timeout=60)
            print("✅ Dependencies installed\n")
            return True
        except Exception as e:
            print(f"❌ Error: {e}\n")
            return False
    
    def setup_email(self):
        config_file = self.project_dir / 'config.json'
        if config_file.exists():
            print("✅ Email configuration found\n")
            return True
        
        print("📧 EMAIL SETUP REQUIRED")
        print("-" * 60)
        print("\nGet Gmail app password: https://myaccount.google.com/apppasswords\n")
        
        try:
            email = input("Gmail address: ").strip()
            password = input("App password (16 chars): ").strip()
            recipient = input("Recipient email: ").strip()
            
            config = {'sender_email': email, 'sender_password': password, 'recipient_email': recipient}
            with open(config_file, 'w') as f:
                json.dump(config, f)
            
            print("\n✅ Configuration saved!\n")
            return True
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
            return False
    
    def start_dashboard(self, port=5000):
        print(f"🌐 Starting Dashboard (port {port})...")
        subprocess.Popen([sys.executable, '-c', f'import sys; sys.path.insert(0, "{self.project_dir}"); from dashboard import app; app.run(debug=False, port={port}, use_reloader=False)'])
        return port
    
    def start_scheduler(self):
        print("📅 Starting Scheduler...")
        subprocess.Popen([sys.executable, '-c', f'import sys, json; sys.path.insert(0, "{self.project_dir}"); config = json.load(open("{self.project_dir}/config.json")); from stock_picker import StockPicker; picker = StockPicker(email_config=config); picker.start_scheduler(); import time; [time.sleep(1) for _ in iter(int, 1)]'])
    
    def open_browser(self, port):
        time.sleep(2)
        print(f"🌐 Opening browser...")
        webbrowser.open(f'http://localhost:{port}')
    
    def show_success(self, port):
        print("\n" + "="*60)
        print("🎉 SYSTEM LAUNCHED SUCCESSFULLY! 🎉")
        print("="*60 + "\n")
        print(f"📊 Dashboard: http://localhost:{port}")
        print("📅 Scheduler: Running (Monday 9 AM)")
        print("📧 Emails: Enabled\n")
        print("🛑 To stop: Press Ctrl+C\n" + "="*60 + "\n")
    
    def run(self):
        try:
            self.print_banner()
            if not self.install_deps():
                sys.exit(1)
            if not self.setup_email():
                sys.exit(1)
            Path(self.project_dir / 'templates').mkdir(exist_ok=True)
            print("🚀 LAUNCHING SERVICES...")
            print("-" * 60 + "\n")
            port = 5000
            self.start_dashboard(port)
            self.start_scheduler()
            self.open_browser(port)
            self.show_success(port)
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n👋 Shutting down gracefully...\n")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
            sys.exit(1)

if __name__ == '__main__':
    launcher = MacLauncher()
    launcher.run()

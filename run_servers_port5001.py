#!/usr/bin/env python3
"""
Alternative server runner using port 5001 to avoid macOS AirPlay conflicts
Starts both the FastAPI backend and Flask Web UI
"""

import subprocess
import sys
import time
import signal
import os
from pathlib import Path
import requests

# ANSI color codes
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

class ServerManager:
    def __init__(self):
        self.processes = []
        self.base_dir = Path(__file__).parent
        
    def start_api_server(self):
        """Start the FastAPI backend server"""
        print(f"{BLUE}Starting FastAPI backend on port 8000...{RESET}")
        
        api_script = self.base_dir / "sample-code" / "travel-api-server.py"
        if not api_script.exists():
            print(f"{RED}Error: API server script not found at {api_script}{RESET}")
            return None
            
        process = subprocess.Popen(
            [sys.executable, str(api_script)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait for API to be ready
        for i in range(10):
            try:
                response = requests.get("http://localhost:8001/health", timeout=2)
                if response.status_code == 200:
                    print(f"{GREEN}✓ API server running at http://localhost:8001{RESET}")
                    print(f"  API Docs: http://localhost:8001/docs")
                    return process
            except:
                time.sleep(1)
        
        print(f"{RED}Failed to start API server{RESET}")
        if process.poll() is None:
            process.terminate()
        return None
    
    def start_web_ui(self):
        """Start the Flask Web UI on port 5001"""
        print(f"{BLUE}Starting Flask Web UI on port 5001...{RESET}")
        
        ui_dir = self.base_dir / "web_ui"
        if not ui_dir.exists():
            print(f"{RED}Error: Web UI directory not found at {ui_dir}{RESET}")
            return None
        
        app_script = ui_dir / "app.py"
        if not app_script.exists():
            print(f"{RED}Error: Web UI app.py not found{RESET}")
            return None
        
        # Set PORT environment variable to avoid macOS AirPlay conflict
        env = {**os.environ, 'FLASK_ENV': 'development', 'PORT': '5001'}
        
        process = subprocess.Popen(
            [sys.executable, str(app_script)],
            cwd=str(ui_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env
        )
        
        # Give the server time to start
        time.sleep(3)
        
        # Test if server is running
        for i in range(5):
            try:
                response = requests.get("http://localhost:5001", timeout=2)
                if response.status_code == 200:
                    print(f"{GREEN}✓ Web UI running at http://localhost:5001{RESET}")
                    return process
            except:
                time.sleep(1)
        
        if process.poll() is None:
            print(f"{GREEN}✓ Web UI started at http://localhost:5001{RESET}")
            return process
        else:
            print(f"{RED}Failed to start Web UI{RESET}")
            return None
    
    def run(self):
        """Start both servers and wait"""
        print(f"{YELLOW}{'='*50}{RESET}")
        print(f"{YELLOW}Starting Itinerizer Services (Port 5001)...{RESET}")
        print(f"{YELLOW}{'='*50}{RESET}\n")
        
        # Start API server
        api_process = self.start_api_server()
        if not api_process:
            print(f"{YELLOW}Warning: API server not started, but continuing...{RESET}")
        else:
            self.processes.append(api_process)
        
        print()  # Empty line for spacing
        
        # Start Web UI
        ui_process = self.start_web_ui()
        if not ui_process:
            print(f"{RED}Failed to start Web UI - this is required{RESET}")
            self.cleanup()
            sys.exit(1)
        self.processes.append(ui_process)
        
        print(f"\n{YELLOW}{'='*50}{RESET}")
        print(f"{YELLOW}Itinerizer is ready!{RESET}")
        print(f"{YELLOW}{'='*50}{RESET}")
        print(f"Web UI:   {GREEN}http://localhost:5001{RESET}")
        print(f"API Docs: {GREEN}http://localhost:8001/docs{RESET}")
        print(f"\n{YELLOW}Note: Using port 5001 to avoid macOS AirPlay conflicts{RESET}")
        print(f"{YELLOW}Press Ctrl+C to stop all servers{RESET}\n")
        
        # Wait for interrupt
        try:
            while True:
                time.sleep(1)
                # Check if processes are still running
                for process in self.processes:
                    if process.poll() is not None:
                        print(f"{RED}A server has stopped unexpectedly{RESET}")
                        self.cleanup()
                        sys.exit(1)
        except KeyboardInterrupt:
            print(f"\n{YELLOW}Shutting down servers...{RESET}")
            self.cleanup()
    
    def cleanup(self):
        """Terminate all processes"""
        for process in self.processes:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
        if self.processes:
            print(f"{GREEN}All servers stopped{RESET}")

def main():
    """Main entry point"""
    # Check Python version
    if sys.version_info < (3, 7):
        print(f"{RED}Error: Python 3.7+ is required{RESET}")
        sys.exit(1)
    
    # Run the server manager
    manager = ServerManager()
    manager.run()

if __name__ == "__main__":
    main()
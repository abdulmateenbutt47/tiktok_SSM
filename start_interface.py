#!/usr/bin/env python3
"""
Quick start script for TikTok SMM Panel Interface
"""

import subprocess
import time
import sys
import os
from pathlib import Path

def start_backend():
    """Start the FastAPI backend server"""
    print("🚀 Starting FastAPI backend server...")
    try:
        # Start backend in background
        backend_process = subprocess.Popen([
            "conda", "run", "-n", "tiktok", "uvicorn", 
            "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait a bit for server to start
        time.sleep(3)
        
        # Check if server is running
        import requests
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                print("✅ Backend server started successfully!")
                return backend_process
            else:
                print("❌ Backend server failed to start")
                return None
        except:
            print("❌ Backend server failed to start")
            return None
            
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        return None

def start_interface():
    """Start the interface server"""
    print("🌐 Starting interface server...")
    try:
        # Start interface server
        interface_process = subprocess.Popen([
            "python", "serve_interface.py"
        ])
        
        print("✅ Interface server started!")
        return interface_process
        
    except Exception as e:
        print(f"❌ Error starting interface: {e}")
        return None

def main():
    """Main function"""
    print("🎵 TikTok SMM Panel - Quick Start")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("app").exists():
        print("❌ Error: Please run this script from the project root directory")
        sys.exit(1)
    
    # Start backend
    backend_process = start_backend()
    if not backend_process:
        print("❌ Failed to start backend. Exiting.")
        sys.exit(1)
    
    # Start interface
    interface_process = start_interface()
    if not interface_process:
        print("❌ Failed to start interface. Exiting.")
        backend_process.terminate()
        sys.exit(1)
    
    print("\n🎉 Both servers started successfully!")
    print("=" * 50)
    print("📱 Interface URL: http://localhost:8082/interface.html")
    print("📚 API Docs: http://localhost:8000/docs")
    print("=" * 50)
    print("💡 Press Ctrl+C to stop both servers")
    print("=" * 50)
    
    try:
        # Keep running until user interrupts
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping servers...")
        backend_process.terminate()
        interface_process.terminate()
        print("✅ Servers stopped")

if __name__ == "__main__":
    main() 
#!/usr/bin/env python3
"""
Simple HTTP server to serve the TikTok SMM Panel interface
"""

import http.server
import socketserver
import webbrowser
import os
from pathlib import Path

def serve_interface():
    """Serve the HTML interface on localhost"""
    
    # Get the directory of this script
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Check if interface.html exists
    if not os.path.exists('interface.html'):
        print("❌ Error: interface.html not found!")
        print("Please make sure interface.html is in the same directory as this script.")
        return
    
    PORT = 8082
    
    # Create HTTP server
    Handler = http.server.SimpleHTTPRequestHandler
    
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print("🌐 TikTok SMM Panel Interface Server")
        print("=" * 50)
        print(f"📁 Serving files from: {os.getcwd()}")
        print(f"🌍 Server running at: http://localhost:{PORT}")
        print(f"📱 Interface URL: http://localhost:{PORT}/interface.html")
        print("=" * 50)
        print("💡 Make sure your FastAPI backend is running on http://localhost:8000")
        print("🔄 Press Ctrl+C to stop the server")
        print("=" * 50)
        
        # Try to open the browser automatically
        try:
            import time
            webbrowser.open(f'http://localhost:{PORT}/interface.html?v={int(time.time())}')
            print("✅ Browser opened automatically!")
        except:
            print("⚠️  Could not open browser automatically.")
            print("   Please manually open: http://localhost:8082/interface.html")
        
        print("\n🚀 Starting server...")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Server stopped by user")
        except Exception as e:
            print(f"\n❌ Server error: {e}")

if __name__ == "__main__":
    serve_interface() 
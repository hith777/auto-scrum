#!/usr/bin/env python3
"""
OAuth authorization helper for ClickUp
"""

import argparse
import http.server
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.parse as urlparse
import webbrowser
import requests
from pathlib import Path

AUTH_URL = "https://app.clickup.com/api"
TOKEN_URL = "https://api.clickup.com/api/v2/oauth/token"
NGROK_API = "http://127.0.0.1:4040/api/tunnels"


def find_free_port(preferred=8000):
    """Find available port"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", preferred))
            return preferred
        except OSError:
            s.bind(("", 0))
            return s.getsockname()[1]


class OAuthHandler(http.server.BaseHTTPRequestHandler):
    """Handle OAuth callback"""
    server_version = "ClickUpOAuth/1.0"
    code_received = None
    
    def do_GET(self):
        parsed = urlparse.urlparse(self.path)
        qs = urlparse.parse_qs(parsed.query)
        code = qs.get("code", [""])[0]
        
        if code:
            OAuthHandler.code_received = code
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            html_response = """
                <html>
                <body style="font-family: Arial; text-align: center; padding: 50px;">
                    <h1>Authorization Successful!</h1>
                    <p>You can close this window and return to the terminal.</p>
                </body>
                </html>
            """
            self.wfile.write(html_response.encode('utf-8'))
        else:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Missing code parameter")
    
    def log_message(self, format, *args):
        return  # Suppress logs


def start_server(port):
    """Start local HTTP server"""
    srv = http.server.HTTPServer(("0.0.0.0", port), OAuthHandler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


def start_ngrok(port):
    """Start ngrok tunnel"""
    try:
        proc = subprocess.Popen(
            ["ngrok", "http", str(port)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
    except FileNotFoundError:
        print("ERROR: ngrok not found")
        print("Install from: https://ngrok.com/download")
        sys.exit(1)
    
    # Wait for ngrok to start
    public_url = None
    for _ in range(40):
        try:
            resp = requests.get(NGROK_API, timeout=1.0)
            data = resp.json()
            for tunnel in data.get("tunnels", []):
                if tunnel.get("public_url", "").startswith("https://"):
                    public_url = tunnel["public_url"]
                    break
            if public_url:
                break
        except:
            pass
        time.sleep(0.5)
    
    if not public_url:
        print("ERROR: Could not start ngrok tunnel")
        proc.terminate()
        sys.exit(1)
    
    return proc, public_url


def exchange_code(client_id, client_secret, code, redirect_uri):
    """Exchange authorization code for access token"""
    payload = {
        "client_id": client_id,
        "client_secret": client_secret,
        "code": code,
        "redirect_uri": redirect_uri
    }
    
    resp = requests.post(
        TOKEN_URL,
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload),
        timeout=15
    )
    
    if resp.status_code >= 400:
        raise RuntimeError(f"Token exchange failed: {resp.status_code} {resp.text}")
    
    data = resp.json()
    token = data.get("access_token")
    if not token:
        raise RuntimeError(f"No access token in response: {data}")
    
    return token


def save_token(token):
    """Save token to .env file"""
    env_path = Path(".env")
    
    # Read existing .env
    existing = {}
    if env_path.exists():
        with open(env_path, 'r') as f:
            for line in f:
                if '=' in line and not line.strip().startswith('#'):
                    k, v = line.strip().split('=', 1)
                    existing[k] = v
    
    # Update token
    existing['CLICKUP_API_TOKEN'] = token
    
    # Write back
    with open(env_path, 'w') as f:
        for k, v in existing.items():
            f.write(f"{k}={v}\n")
    
    return env_path


def main():
    parser = argparse.ArgumentParser(description="ClickUp OAuth Authorization Helper")
    parser.add_argument("--client-id", required=True, help="ClickUp Client ID")
    parser.add_argument("--client-secret", required=True, help="ClickUp Client Secret")
    parser.add_argument("--port", type=int, default=8000, help="Local server port")
    parser.add_argument("--no-open", action="store_true", help="Don't auto-open browser")
    args = parser.parse_args()
    
    print("=" * 60)
    print("ClickUp OAuth Authorization")
    print("=" * 60)
    print()
    
    # Start local server
    port = find_free_port(args.port)
    srv = start_server(port)
    print(f"INFO: Local server started on port {port}")
    
    # Start ngrok
    print("INFO: Starting ngrok tunnel...")
    ngrok_proc, public_url = start_ngrok(port)
    print(f"INFO: Ngrok tunnel: {public_url}")
    print()
    
    # Build authorization URL
    redirect_uri = public_url.rstrip("/")
    auth_url = f"{AUTH_URL}?client_id={args.client_id}&redirect_uri={redirect_uri}"
    
    print("Please authorize the app:")
    print(f"  {auth_url}")
    print()
    
    if not args.no_open:
        print("INFO: Opening browser...")
        webbrowser.open(auth_url)
    
    print("Waiting for authorization...")
    
    # Wait for code
    for _ in range(600):  # 5 minutes max
        if OAuthHandler.code_received:
            break
        time.sleep(0.5)
    
    if not OAuthHandler.code_received:
        print("\nERROR: Timed out waiting for authorization")
        ngrok_proc.terminate()
        sys.exit(1)
    
    code = OAuthHandler.code_received
    print(f"INFO: Received authorization code")
    print()
    
    # Exchange for token
    print("INFO: Exchanging code for access token...")
    try:
        token = exchange_code(args.client_id, args.client_secret, code, redirect_uri)
        print("INFO: Access token obtained")
    except Exception as e:
        print(f"ERROR: Failed to get access token: {e}")
        ngrok_proc.terminate()
        sys.exit(1)
    
    # Save token
    env_path = save_token(token)
    print(f"INFO: Token saved to {env_path}")
    print()
    
    # Cleanup
    ngrok_proc.terminate()
    srv.shutdown()
    
    print("=" * 60)
    print("Authorization Complete!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("  1. Run: python scripts/configure.py")
    print("  2. Test: python main.py test")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nAuthorization cancelled")
        sys.exit(1)

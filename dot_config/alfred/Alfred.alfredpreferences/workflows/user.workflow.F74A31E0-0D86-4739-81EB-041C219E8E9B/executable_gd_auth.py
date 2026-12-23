#!/usr/bin/python3
"""One-time Google sign-in for the Alfred "gd" Drive search.

Asks only for read access to file names and other metadata
(drive.metadata.readonly), then keeps the OAuth client and refresh token in the
macOS Keychain (service "alfred-gd"). Nothing secret is written to disk or to
the dotfiles repository.

Usage: gd_auth.py [path to an OAuth "Desktop app" client JSON]
       (default: ~/.config/google-drive-mcp/gcp-oauth.keys.json)
"""
import base64, hashlib, http.server, json, os, secrets, subprocess, sys, threading
import urllib.parse, urllib.request

SCOPE = "https://www.googleapis.com/auth/drive.metadata.readonly"
SERVICE, ACCOUNT = "alfred-gd", "oauth"
client_file = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1
                                 else "~/.config/google-drive-mcp/gcp-oauth.keys.json")
client = json.load(open(client_file))
client = client.get("installed") or client.get("web")

verifier = secrets.token_urlsafe(64)
challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
state = secrets.token_urlsafe(16)
result = {}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if "code" not in qs and "error" not in qs:
            self.send_response(404); self.end_headers(); return
        result.update({k: v[0] for k, v in qs.items()})
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write("サインインが終わりました。このタブは閉じてかまいません。".encode())
        threading.Thread(target=self.server.shutdown, daemon=True).start()

    def log_message(self, *args):
        pass


server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
redirect_uri = f"http://localhost:{server.server_port}"
auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
    "client_id": client["client_id"], "redirect_uri": redirect_uri, "response_type": "code",
    "scope": SCOPE, "access_type": "offline", "prompt": "consent", "state": state,
    "code_challenge": challenge, "code_challenge_method": "S256",
})
print("ブラウザで Google のサインインを開きます。終わるまで待っています（5分まで）…")
subprocess.run(["open", auth_url], check=False)
timer = threading.Timer(300, server.shutdown); timer.start()
server.serve_forever(); timer.cancel()

if result.get("state") != state or "code" not in result:
    sys.exit(f"サインインできませんでした: {result.get('error', 'タイムアウト')}")

body = urllib.parse.urlencode({
    "code": result["code"], "client_id": client["client_id"], "client_secret": client["client_secret"],
    "redirect_uri": redirect_uri, "grant_type": "authorization_code", "code_verifier": verifier,
}).encode()
token = json.load(urllib.request.urlopen(client.get("token_uri", "https://oauth2.googleapis.com/token"), body))
if "refresh_token" not in token:
    sys.exit("リフレッシュトークンが返りませんでした。もう一度実行してください。")

blob = base64.b64encode(json.dumps({
    "client_id": client["client_id"], "client_secret": client["client_secret"],
    "token_uri": client.get("token_uri", "https://oauth2.googleapis.com/token"),
    "refresh_token": token["refresh_token"], "scope": SCOPE,
}).encode()).decode()
# Pass the secret on stdin (security -i), not on the command line.
cmd = f"add-generic-password -U -s {SERVICE} -a {ACCOUNT} -T /usr/bin/security -w {blob}\n"
subprocess.run(["/usr/bin/security", "-i"], input=cmd, text=True, check=True, capture_output=True)
print("キーチェーンに保存しました。Alfred で「gd 語」と打って試せます。")

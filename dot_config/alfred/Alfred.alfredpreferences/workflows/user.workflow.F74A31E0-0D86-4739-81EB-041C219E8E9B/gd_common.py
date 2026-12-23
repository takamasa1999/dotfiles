"""Shared helpers for the gd workflow: Keychain credentials, access token, Drive API."""
import base64, json, os, subprocess, time, urllib.error, urllib.parse, urllib.request

SERVICE, ACCOUNT = "alfred-gd", "oauth"
API = "https://www.googleapis.com/drive/v3"
CACHE = os.environ.get("alfred_workflow_cache") or os.path.expanduser("~/Library/Caches/alfred-gd")


class NotSignedIn(Exception):
    pass


def cache_path(name):
    os.makedirs(CACHE, exist_ok=True)
    return os.path.join(CACHE, name)


def load_json(name, default):
    try:
        return json.load(open(cache_path(name)))
    except (OSError, ValueError):
        return default


def save_json(name, data, private=False):
    path = cache_path(name)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600 if private else 0o644)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f, ensure_ascii=False)


def credentials():
    r = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", SERVICE, "-a", ACCOUNT, "-w"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise NotSignedIn("gd はまだサインインしていません")
    return json.loads(base64.b64decode(r.stdout.strip()))


def access_token():
    tok = load_json("token.json", {})
    if tok.get("expires_at", 0) > time.time() + 60:
        return tok["access_token"]
    c = credentials()
    body = urllib.parse.urlencode({"client_id": c["client_id"], "client_secret": c["client_secret"],
                                   "refresh_token": c["refresh_token"], "grant_type": "refresh_token"}).encode()
    try:
        tok = json.load(urllib.request.urlopen(c["token_uri"], body, timeout=10))
    except urllib.error.HTTPError as e:
        raise NotSignedIn(f"Google のサインインが切れています（{e.code}）")
    save_json("token.json", {"access_token": tok["access_token"],
                             "expires_at": time.time() + tok.get("expires_in", 3600)}, private=True)
    return tok["access_token"]


def api(path, params, token):
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    return json.load(urllib.request.urlopen(req, timeout=10))


# --- Local Drive for desktop folders -------------------------------------------------------------
import ctypes, glob, unicodedata

_libc = ctypes.CDLL(None, use_errno=True)
_libc.getxattr.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_void_p, ctypes.c_size_t,
                           ctypes.c_uint32, ctypes.c_int]
_libc.getxattr.restype = ctypes.c_ssize_t
XATTR_ID = b"com.google.drivefs.item-id#S"


def item_id(path):
    """Drive file id that Drive for desktop stores on every local item ('' if none)."""
    buf = ctypes.create_string_buffer(256)
    n = _libc.getxattr(os.fsencode(path), XATTR_ID, buf, 256, 0, 0x0001)  # XATTR_NOFOLLOW
    return buf.raw[:n].decode() if n > 0 else ""


def drive_root():
    """~/Library/CloudStorage/GoogleDrive-<account> (the one that has My Drive)."""
    for d in sorted(glob.glob(os.path.expanduser("~/Library/CloudStorage/GoogleDrive-*"))):
        if os.path.isdir(os.path.join(d, "My Drive")):
            return d
    return None


def local_roots():
    """Drive id -> local folder, for My Drive, member shared drives and shortcut targets."""
    root = drive_root()
    if not root:
        return {}
    roots = {}
    my = os.path.join(root, "My Drive")
    roots[item_id(my) or "root"] = my
    for d in glob.glob(os.path.join(root, "Shared drives", "*")):
        i = item_id(d)
        if i:
            roots[i] = d
    for d in glob.glob(os.path.join(root, ".shortcut-targets-by-id", "*", "*")):
        roots[os.path.basename(os.path.dirname(d))] = d
    return roots


def nfc(s):
    return unicodedata.normalize("NFC", s)

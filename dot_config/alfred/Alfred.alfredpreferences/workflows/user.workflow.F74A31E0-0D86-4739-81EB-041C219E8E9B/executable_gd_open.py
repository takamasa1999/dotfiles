#!/usr/bin/python3
"""Open a gd result in Finder when it is on this Mac, otherwise in the browser.

Walks up the item's parents with the Drive API until it reaches a folder that
Drive for desktop keeps on this Mac (My Drive, a shared drive you are a member
of, or a shortcut target), then walks back down the local folders, matching
each step by the Drive id that Drive for desktop stores on every local item.
Folders open in Finder; files are revealed (selected) in Finder.
"""
import os, subprocess, sys, time, urllib.error

from gd_common import NotSignedIn, access_token, api, item_id, load_json, local_roots, nfc, save_json

FIELDS = "id,name,mimeType,parents,webViewLink,shortcutDetails"
GOOGLE_EXT = {
    "application/vnd.google-apps.document": ".gdoc", "application/vnd.google-apps.spreadsheet": ".gsheet",
    "application/vnd.google-apps.presentation": ".gslides", "application/vnd.google-apps.form": ".gform",
    "application/vnd.google-apps.drawing": ".gdraw", "application/vnd.google-apps.site": ".gsite",
    "application/vnd.google-apps.script": ".gscript", "application/vnd.google-apps.jam": ".gjam",
    "application/vnd.google-apps.map": ".gmap",
}
FOLDER = "application/vnd.google-apps.folder"
DAY = 86400


def meta(file_id, token, cache):
    hit = cache.get(file_id)
    if hit and hit["t"] > time.time() - DAY:
        return hit["m"]
    m = api(f"files/{file_id}", {"fields": FIELDS, "supportsAllDrives": "true"}, token)
    cache[file_id] = {"t": time.time(), "m": m}
    return m


def child(folder, m):
    """The entry in a local folder that is Drive item m (by name first, then by stored id)."""
    names = {nfc(m["name"]), nfc(m["name"]) + GOOGLE_EXT.get(m.get("mimeType"), "")}
    try:
        entries = os.listdir(folder)
    except OSError:
        return None
    for e in entries:
        p = os.path.join(folder, e)
        if nfc(e) in names and item_id(p) in (m["id"], ""):
            return p
    for e in entries:                      # renamed locally (e.g. characters macOS does not allow)
        p = os.path.join(folder, e)
        if item_id(p) == m["id"]:
            return p
    return None


def local_path(file_id, token):
    roots = local_roots()
    cache = load_json("meta.json", {})
    try:
        node = meta(file_id, token, cache)
        if node.get("mimeType") == "application/vnd.google-apps.shortcut":
            node = meta(node["shortcutDetails"]["targetId"], token, cache)
        leaf = node
        chain = []                          # from the item up to (not including) a local root
        while node["id"] not in roots:
            chain.append(node)
            parents = node.get("parents") or []
            if not parents or len(chain) > 30:
                return None, leaf
            if parents[0] in roots:
                node = {"id": parents[0]}
                break
            node = meta(parents[0], token, cache)
        path = roots[node["id"]]
        for m in reversed(chain):
            path = child(path, m)
            if not path:
                return None, leaf
        return path, leaf
    except (urllib.error.URLError, KeyError, ValueError):
        return None, {"id": file_id}
    finally:
        save_json("meta.json", cache)


def main():
    file_id = sys.argv[1] if len(sys.argv) > 1 else ""
    link = os.environ.get("link", "")
    try:
        token = access_token()
    except NotSignedIn:
        subprocess.run(["open", link]) if link else None
        return
    path, leaf = local_path(file_id, token)
    if path:
        if leaf.get("mimeType") == FOLDER or os.path.isdir(path):
            subprocess.run(["open", path])
        else:
            subprocess.run(["open", "-R", path])
        print("Finder で開きました")
    else:
        subprocess.run(["open", link or leaf.get("webViewLink") or f"https://drive.google.com/open?id={file_id}"])
        print("Mac に無いのでブラウザで開きました")


if __name__ == "__main__":
    main()

#!/usr/bin/python3
"""Alfred Script Filter: search Google Drive by file name (gd <words>).

Searches every drive the account can see (My Drive, shared drives, items shared
with me) through the Drive API, using the read-only token that gd_auth.py keeps
in the Keychain. Standard library only.

  ↩  open in Finder (browser if the item is not on this Mac)
  ⌘↩ open in the browser      ⌥↩ copy the link
"""
import json, os, sys, time, urllib.error

from gd_common import NotSignedIn, access_token, api, drive_root, local_roots

DRIVE_ICONS = "/Applications/Google Drive.app/Contents/Resources"
GOOGLE_ICONS = {
    "application/vnd.google-apps.document": "gdoc.icns",
    "application/vnd.google-apps.spreadsheet": "gsheet.icns",
    "application/vnd.google-apps.presentation": "gslides.icns",
    "application/vnd.google-apps.form": "gform.icns",
    "application/vnd.google-apps.drawing": "gdraw.icns",
    "application/vnd.google-apps.site": "gsite.icns",
    "application/vnd.google-apps.script": "gscript.icns",
    "application/vnd.google-apps.jam": "gjam.icns",
    "application/vnd.google-apps.map": "gmap.icns",
}
UTIS = {
    "application/vnd.google-apps.folder": "public.folder",
    "application/pdf": "com.adobe.pdf",
    "application/zip": "public.zip-archive",
    "text/plain": "public.plain-text",
    "text/csv": "public.comma-separated-values-text",
    "text/markdown": "net.daringfireball.markdown",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "org.openxmlformats.spreadsheetml.sheet",
    "application/vnd.ms-excel": "com.microsoft.excel.xls",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "org.openxmlformats.wordprocessingml.document",
    "application/msword": "com.microsoft.word.doc",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": "org.openxmlformats.presentationml.presentation",
    "application/vnd.ms-powerpoint": "com.microsoft.powerpoint.ppt",
}


def out(items):
    print(json.dumps({"items": items}, ensure_ascii=False))
    sys.exit(0)


def note(title, subtitle=""):
    out([{"title": title, "subtitle": subtitle, "valid": False}])


def drive_names():
    """Member shared drive id -> name, read from the local Drive folders (no API call)."""
    root_dir = os.path.join(drive_root() or "", "Shared drives")
    return {i: os.path.basename(p) for i, p in local_roots().items() if os.path.dirname(p) == root_dir}


def icon(f):
    mime = f.get("mimeType", "")
    if mime == "application/vnd.google-apps.shortcut":
        mime = f.get("shortcutDetails", {}).get("targetMimeType", mime)
    if mime in GOOGLE_ICONS and os.path.exists(os.path.join(DRIVE_ICONS, GOOGLE_ICONS[mime])):
        return {"path": os.path.join(DRIVE_ICONS, GOOGLE_ICONS[mime])}
    uti = UTIS.get(mime) or ("public.image" if mime.startswith("image/") else
                             "public.movie" if mime.startswith("video/") else
                             "public.audio" if mime.startswith("audio/") else "public.data")
    return {"type": "filetype", "path": uti}


def main():
    words = " ".join(sys.argv[1:]).split()
    if not words:
        note("Google ドライブを名前で検索", "共有されたものも含めて探します")
    esc = lambda w: w.replace("\\", "\\\\").replace("'", "\\'")
    q = " and ".join(f"name contains '{esc(w)}'" for w in words) + " and trashed = false"
    try:
        token = access_token()
    except NotSignedIn as e:
        note(str(e), "ターミナルで gd-auth を実行してください")
    params = {"q": q, "corpora": "allDrives", "includeItemsFromAllDrives": "true", "supportsAllDrives": "true",
              "pageSize": "30", "orderBy": "viewedByMeTime desc",
              "fields": "files(id,name,mimeType,webViewLink,driveId,parents,modifiedTime,ownedByMe,shortcutDetails)"}
    files = None
    for attempt in range(2):
        try:
            files = api("files", params, token).get("files", [])
            break
        except urllib.error.HTTPError as e:
            if e.code == 400 and "orderBy" in params:
                params.pop("orderBy")       # some query shapes do not allow sorting
            elif e.code in (403, 429) and attempt == 0:
                time.sleep(0.7)             # short rate limit: wait once and retry
            else:
                note("Google ドライブに問い合わせられませんでした", f"HTTP {e.code}")
        except urllib.error.URLError as e:
            note("Google ドライブにつながりません", str(e.reason))
    if files is None:
        note("Google ドライブに問い合わせられませんでした", "少し待ってからもう一度試してください")
    if not files:
        note(f"「{' '.join(words)}」は見つかりませんでした", "名前は単語の頭から一致します。別の語でも試してください")

    # A shortcut and the item it points to would show twice; keep the real item.
    real_ids = {f["id"] for f in files if f.get("mimeType") != "application/vnd.google-apps.shortcut"}
    files = [f for f in files if f.get("shortcutDetails", {}).get("targetId") not in real_ids]

    names = drive_names()
    items = []
    for f in files:
        place = (names.get(f["driveId"]) or "共有ドライブ（メンバーでない）") if f.get("driveId") else \
                ("My Drive" if f.get("ownedByMe") else "共有アイテム")
        link = f.get("webViewLink", "")
        items.append({
            "uid": f["id"], "title": f["name"], "arg": f["id"], "quicklookurl": link,
            "subtitle": f"{place} · 更新 {f.get('modifiedTime', '')[:10]}",
            "icon": icon(f),
            "variables": {"link": link},
            "mods": {"cmd": {"arg": link, "subtitle": "ブラウザで開く"},
                     "alt": {"arg": link, "subtitle": "リンクをコピー"}},
        })
    out(items)


if __name__ == "__main__":
    main()

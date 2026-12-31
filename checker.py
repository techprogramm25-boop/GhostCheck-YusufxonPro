import os
import re
import sys
import json
import urllib.parse
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import tkinter as tk
from tkinter import filedialog

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE_DIR, "state.json")

MESSAGES = {
    "uz": {
        "enabled": "[ON] Plagin yoqildi.",
        "disabled": "[OFF] Plagin ochirildi.",
        "select_folder": "Tekshiriladigan papkani tanlang",
        "no_folder": "Papka tanlanmadi. Jarayon bekor qilindi.",
        "ok": "OK: {target} — real xato topilmadi.",
        "found": "Xato topildi ({count} ta). Hisobot: {path}",
        "notif_title": "Link & Bug Checker",
        "notif_body": "{count} ta xato topildi. 'xatoalar' papkasini tekshiring.",
        "report_header": "LINK & BUG CHECKER HISOBOTI",
        "target": "Obyekt",
        "time": "Vaqt",
        "total_issues": "Jami xatolar",
        "issues_title": "Topilgan muammolar:",
        "err_connect": "Saytga ulanib bolmadi: {url} ({err})",
        "err_http": "HTTP {code}: {url}",
        "err_invalid_link": "Bosh yoki yaroqsiz havola: {val}",
        "err_empty_img": "Manbasiz rasm (src bosh)",
        "err_check": "[{kind}] HTTP {code}: {url}",
        "err_net": "[{kind}] Tekshiruv xatosi: {url} ({err})",
        "err_local_img": "{file} -> lokal rasm topilmadi: {img}",
        "err_local_empty_img": "{file} -> manbasiz rasm",
    },
    "en": {
        "enabled": "[ON] Plugin enabled.",
        "disabled": "[OFF] Plugin disabled.",
        "select_folder": "Select a folder to scan",
        "no_folder": "No folder selected. Cancelled.",
        "ok": "OK: {target} — no real issues found.",
        "found": "Issues found ({count}). Report: {path}",
        "notif_title": "Link & Bug Checker",
        "notif_body": "{count} issues found. Check the 'xatoalar' folder.",
        "report_header": "LINK & BUG CHECKER REPORT",
        "target": "Target",
        "time": "Timestamp",
        "total_issues": "Total issues",
        "issues_title": "Detected issues:",
        "err_connect": "Failed to connect: {url} ({err})",
        "err_http": "HTTP {code}: {url}",
        "err_invalid_link": "Empty or invalid link: {val}",
        "err_empty_img": "Image missing src attribute",
        "err_check": "[{kind}] HTTP {code}: {url}",
        "err_net": "[{kind}] Check error: {url} ({err})",
        "err_local_img": "{file} -> missing local image: {img}",
        "err_local_empty_img": "{file} -> image missing src",
    },
}


def load_state() -> dict:
    if not os.path.exists(STATE_FILE):
        state = {"enabled": True, "lang": "uz"}
        save_state(state)
        return state
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {
            "enabled": bool(data.get("enabled", True)),
            "lang": "en" if data.get("lang") == "en" else "uz",
        }
    except Exception:
        return {"enabled": True, "lang": "uz"}


def save_state(state: dict) -> None:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def resolve_lang(choice: str | None, fallback: str) -> str:
    if not choice:
        return fallback
    val = choice.strip().lower()
    if val in ("2", "en", "eng", "english"):
        return "en"
    if val in ("1", "uz", "uzb", "ozbek", "o'zbek", "uzbek"):
        return "uz"
    return fallback


def notify_windows(title: str, message: str) -> None:
    safe_title = title.replace("'", "''")
    safe_msg = message.replace("'", "''")
    ps_cmd = (
        "[reflection.assembly]::loadwithpartialname('System.Windows.Forms') | Out-Null; "
        "$n = New-Object System.Windows.Forms.NotifyIcon; "
        "$n.Icon = [System.Drawing.SystemIcons]::Warning; "
        "$n.Visible = $true; "
        f"$n.ShowBalloonTip(5000, '{safe_title}', '{safe_msg}', [System.Windows.Forms.ToolTipIcon]::Warning)"
    )
    os.system(f'powershell -WindowStyle Hidden -Command "{ps_cmd}"')


def fetch_url(url: str, method: str = "GET", timeout: int = 8) -> tuple[int, str]:
    req = urllib.request.Request(
        url,
        method=method,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) LinkChecker/2.0",
            "Accept": "*/*",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        status = getattr(resp, "status", 200)
        body = resp.read().decode("utf-8", errors="ignore") if method == "GET" else ""
        return status, body


def probe_url(kind: str, full_url: str, msg: dict) -> str | None:
    try:
        code, _ = fetch_url(full_url, method="HEAD", timeout=6)
        if code >= 400:
            return msg["err_check"].format(kind=kind, code=code, url=full_url)
        return None
    except urllib.error.HTTPError as e:
        if e.code in (403, 405):
            try:
                code, _ = fetch_url(full_url, method="GET", timeout=7)
                if code >= 400:
                    return msg["err_check"].format(kind=kind, code=code, url=full_url)
                return None
            except urllib.error.HTTPError as ge:
                return msg["err_check"].format(kind=kind, code=ge.code, url=full_url)
            except Exception as ge:
                return msg["err_net"].format(kind=kind, url=full_url, err=ge)
        return msg["err_check"].format(kind=kind, code=e.code, url=full_url)
    except Exception as e:
        return msg["err_net"].format(kind=kind, url=full_url, err=e)


def check_real_target(target_url: str, msg: dict) -> tuple[str, list[str]]:
    issues: list[str] = []
    if not target_url.startswith(("http://", "https://")):
        target_url = "https://" + target_url

    try:
        status, html = fetch_url(target_url, method="GET", timeout=10)
        if status >= 400:
            issues.append(msg["err_http"].format(code=status, url=target_url))
            return target_url, issues
    except urllib.error.HTTPError as e:
        issues.append(msg["err_http"].format(code=e.code, url=target_url))
        return target_url, issues
    except Exception as e:
        issues.append(msg["err_connect"].format(url=target_url, err=e))
        return target_url, issues

    raw_links = re.findall(r'href=["\']([^"\']*)["\']', html, flags=re.I)
    raw_imgs = re.findall(r'src=["\']([^"\']*)["\']', html, flags=re.I)

    tasks: list[tuple[str, str]] = []
    seen: set[str] = set()

    for link in raw_links:
        clean = link.strip()
        if not clean or clean == "#" or clean.startswith(("mailto:", "tel:", "javascript:")):
            issues.append(msg["err_invalid_link"].format(val=clean or "(empty)"))
            continue
        full_url = urllib.parse.urljoin(target_url, clean)
        if full_url.startswith(("http://", "https://")) and full_url not in seen:
            seen.add(full_url)
            tasks.append(("LINK", full_url))

    for img in raw_imgs:
        clean = img.strip()
        if not clean:
            issues.append(msg["err_empty_img"])
            continue
        if clean.startswith("data:"):
            continue
        full_url = urllib.parse.urljoin(target_url, clean)
        if full_url.startswith(("http://", "https://")) and full_url not in seen:
            seen.add(full_url)
            tasks.append(("IMG", full_url))

    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = [pool.submit(probe_url, kind, url, msg) for kind, url in tasks]
        for fut in as_completed(futures):
            res = fut.result()
            if res:
                issues.append(res)

    return target_url, issues


def check_folder(folder_path: str, msg: dict) -> tuple[str, list[str]]:
    issues: list[str] = []
    remote_tasks: list[tuple[str, str]] = []

    for root, _, files in os.walk(folder_path):
        for fname in files:
            if not fname.lower().endswith((".html", ".htm")):
                continue
            path = os.path.join(root, fname)
            with open(path, "r", encoding="utf-8", errors="ignore") as fp:
                content = fp.read()

            imgs = re.findall(r'src=["\']([^"\']*)["\']', content, flags=re.I)
            for img in imgs:
                clean = img.strip()
                if not clean:
                    issues.append(msg["err_local_empty_img"].format(file=fname))
                elif clean.startswith(("http://", "https://")):
                    remote_tasks.append((f"IMG:{fname}", clean))
                elif not clean.startswith("data:"):
                    full_img = os.path.normpath(os.path.join(os.path.dirname(path), clean))
                    if not os.path.exists(full_img):
                        issues.append(msg["err_local_img"].format(file=fname, img=clean))

    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = [pool.submit(probe_url, kind, url, msg) for kind, url in remote_tasks]
        for fut in as_completed(futures):
            res = fut.result()
            if res:
                issues.append(res)

    return folder_path, issues


def main() -> None:
    state = load_state()
    args = sys.argv[1:]

    if "--on" in args:
        state["enabled"] = True
        save_state(state)
        print(MESSAGES[state["lang"]]["enabled"])

    if "--off" in args:
        state["enabled"] = False
        save_state(state)
        print(MESSAGES[state["lang"]]["disabled"])
        return

    if "--check-state" in args:
        sys.exit(0 if state["enabled"] else 2)

    if not state["enabled"]:
        print(MESSAGES[state["lang"]]["disabled"])
        sys.exit(2)

    lang_choice = None
    target_raw = ""
    i = 0
    while i < len(args):
        if args[i] == "--lang" and i + 1 < len(args):
            lang_choice = args[i + 1]
            i += 2
        else:
            target_raw = args[i].strip()
            i += 1

    lang = resolve_lang(lang_choice, state["lang"])
    state["lang"] = lang
    save_state(state)
    msg = MESSAGES[lang]

    if target_raw == "" or target_raw.lower() in ("no", "yoq", "yo'q", "n"):
        root = tk.Tk()
        root.withdraw()
        folder = filedialog.askdirectory(title=msg["select_folder"])
        if not folder:
            print(msg["no_folder"])
            return
        target, issues = check_folder(folder, msg)
    else:
        target, issues = check_real_target(target_raw, msg)

    if not issues:
        print(msg["ok"].format(target=target))
        return

    out_dir = os.path.join(BASE_DIR, "xatoalar")
    os.makedirs(out_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    report_path = os.path.join(out_dir, f"report_{lang}_{stamp}.txt")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"=== {msg['report_header']} ({lang.upper()}) ===\n")
        f.write(f"{msg['target']}: {target}\n")
        f.write(f"{msg['time']}: {datetime.now().isoformat(timespec='seconds')}\n")
        f.write(f"{msg['total_issues']}: {len(issues)}\n\n")
        f.write(f"{msg['issues_title']}\n")
        for item in issues:
            f.write(f"- {item}\n")

    print(msg["found"].format(count=len(issues), path=report_path))
    notify_windows(msg["notif_title"], msg["notif_body"].format(count=len(issues)))


if __name__ == "__main__":
    main()

import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import tkinter as tk
from tkinter import filedialog

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE_DIR, "state.json")

REAL_BROKEN_CODES = {404, 410, 500, 502, 503, 504}
BOT_BLOCK_CODES = {401, 403, 405, 429, 999}

MESSAGES = {
    "uz": {
        "enabled": "[ON] Plagin yoqildi.",
        "disabled": "[OFF] Plagin ochirildi.",
        "select_folder": "Tekshiriladigan papkani tanlang",
        "no_folder": "Papka tanlanmadi.",
        "ok": "OK: {target} — haqiqiy xato topilmadi (hisobot yozilmadi).",
        "found": "HAQIQIY XATO: {count} ta. Hisobot: {path}",
        "notif_title": "Link & Bug Checker",
        "notif_body": "{count} ta haqiqiy xato topildi. 'xatoalar' papkasini koring.",
        "header": "ANIQ TEKSHIRUV HISOBOTI (UZ)",
        "target": "Obyekt",
        "time": "Vaqt",
        "errors": "Haqiqiy xatolar",
        "warnings": "Bot himoyasi / ogohlantirishlar (xato emas)",
        "err_page": "[PAGE] HTTP {code}: {url}",
        "err_net_page": "[PAGE] Saytga ulanib bolmadi: {url} ({err})",
        "err_broken": "[{kind}] HTTP {code}: {url}",
        "err_local_img": "[IMG] {file} -> lokal fayl topilmadi: {img}",
        "warn_bot": "[{kind}] Himoya/cheklov (HTTP {code}): {url}",
        "warn_www_ssl": "[SSL] '{orig}' sertifikati mos emas, lekin asosiy manzil '{alt}' ishlayapti.",
    },
    "en": {
        "enabled": "[ON] Plugin enabled.",
        "disabled": "[OFF] Plugin disabled.",
        "select_folder": "Select a folder to scan",
        "no_folder": "No folder selected.",
        "ok": "OK: {target} — no real errors found (no report written).",
        "found": "REAL ERRORS: {count}. Report: {path}",
        "notif_title": "Link & Bug Checker",
        "notif_body": "{count} real errors found. Check 'xatoalar'.",
        "header": "VERIFIED CHECK REPORT (EN)",
        "target": "Target",
        "time": "Timestamp",
        "errors": "Real errors",
        "warnings": "Bot protection / warnings (not errors)",
        "err_page": "[PAGE] HTTP {code}: {url}",
        "err_net_page": "[PAGE] Connection failed: {url} ({err})",
        "err_broken": "[{kind}] HTTP {code}: {url}",
        "err_local_img": "[IMG] {file} -> missing local file: {img}",
        "warn_bot": "[{kind}] Protected/rate-limited (HTTP {code}): {url}",
        "warn_www_ssl": "[SSL] Certificate mismatch for '{orig}', but root '{alt}' responds.",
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


def request_url(
    url: str,
    method: str = "GET",
    timeout: int = 8,
    insecure_ssl: bool = False,
) -> tuple[int, str]:
    ctx = ssl._create_unverified_context() if insecure_ssl else ssl.create_default_context()
    req = urllib.request.Request(
        url,
        method=method,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/*,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        code = getattr(resp, "status", 200)
        body = resp.read().decode("utf-8", errors="ignore") if method == "GET" else ""
        return code, body


def verify_asset(kind: str, url: str, msg: dict) -> tuple[str | None, str | None]:
    for method in ("HEAD", "GET"):
        try:
            code, _ = request_url(url, method=method, timeout=7, insecure_ssl=False)
            if code in REAL_BROKEN_CODES:
                return msg["err_broken"].format(kind=kind, code=code, url=url), None
            if code in BOT_BLOCK_CODES:
                return None, msg["warn_bot"].format(kind=kind, code=code, url=url)
            return None, None
        except urllib.error.HTTPError as e:
            if e.code in REAL_BROKEN_CODES:
                if method == "HEAD":
                    continue
                return msg["err_broken"].format(kind=kind, code=e.code, url=url), None
            if e.code in BOT_BLOCK_CODES:
                return None, msg["warn_bot"].format(kind=kind, code=e.code, url=url)
            return None, None
        except urllib.error.URLError as e:
            reason_str = str(getattr(e, "reason", e))
            if "CERTIFICATE_VERIFY_FAILED" in reason_str or "Hostname mismatch" in reason_str:
                try:
                    code, _ = request_url(url, method="GET", timeout=7, insecure_ssl=True)
                    if code in REAL_BROKEN_CODES:
                        return msg["err_broken"].format(kind=kind, code=code, url=url), None
                    return None, msg["warn_bot"].format(kind=kind, code=code, url=url)
                except Exception:
                    return None, None
            if method == "HEAD":
                continue
            return None, None
        except Exception:
            if method == "HEAD":
                continue
            return None, None
    return None, None


def _strip_www_url(url: str) -> str | None:
    parsed = urllib.parse.urlparse(url)
    if parsed.netloc.lower().startswith("www."):
        new_netloc = parsed.netloc[4:]
        return urllib.parse.urlunparse(parsed._replace(netloc=new_netloc))
    return None


def check_url_accurate(target_url: str, msg: dict) -> tuple[str, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not target_url.startswith(("http://", "https://")):
        target_url = "https://" + target_url

    active_url = target_url
    html = ""

    try:
        code, html = request_url(active_url, method="GET", timeout=10, insecure_ssl=False)
        if code in REAL_BROKEN_CODES:
            errors.append(msg["err_page"].format(code=code, url=active_url))
            return active_url, errors, warnings
        if code in BOT_BLOCK_CODES:
            warnings.append(msg["warn_bot"].format(kind="PAGE", code=code, url=active_url))
            return active_url, errors, warnings
    except urllib.error.HTTPError as e:
        if e.code in REAL_BROKEN_CODES:
            errors.append(msg["err_page"].format(code=e.code, url=active_url))
        else:
            warnings.append(msg["warn_bot"].format(kind="PAGE", code=e.code, url=active_url))
        return active_url, errors, warnings
    except urllib.error.URLError as e:
        reason_str = str(getattr(e, "reason", e))
        is_ssl_err = "CERTIFICATE_VERIFY_FAILED" in reason_str or "Hostname mismatch" in reason_str
        alt_url = _strip_www_url(target_url) if is_ssl_err else None
        if alt_url:
            try:
                code, html = request_url(alt_url, method="GET", timeout=10, insecure_ssl=False)
                if code < 400:
                    warnings.append(msg["warn_www_ssl"].format(orig=target_url, alt=alt_url))
                    active_url = alt_url
                else:
                    errors.append(msg["err_page"].format(code=code, url=alt_url))
                    return alt_url, errors, warnings
            except Exception as alt_err:
                errors.append(msg["err_net_page"].format(url=target_url, err=f"{e} | fallback: {alt_err}"))
                return target_url, errors, warnings
        else:
            errors.append(msg["err_net_page"].format(url=target_url, err=e))
            return target_url, errors, warnings
    except Exception as e:
        errors.append(msg["err_net_page"].format(url=active_url, err=e))
        return active_url, errors, warnings

    raw_links = re.findall(r'href=["\']([^"\']*)["\']', html, flags=re.I)
    raw_imgs = re.findall(r'src=["\']([^"\']*)["\']', html, flags=re.I)

    tasks: list[tuple[str, str]] = []
    seen: set[str] = set()

    for link in raw_links:
        clean = link.strip()
        if not clean or clean.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        full = urllib.parse.urljoin(active_url, clean)
        if full.startswith(("http://", "https://")) and full not in seen:
            seen.add(full)
            tasks.append(("LINK", full))

    for img in raw_imgs:
        clean = img.strip()
        if not clean or clean.startswith("data:"):
            continue
        full = urllib.parse.urljoin(active_url, clean)
        if full.startswith(("http://", "https://")) and full not in seen:
            seen.add(full)
            tasks.append(("IMG", full))

    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = [pool.submit(verify_asset, kind, url, msg) for kind, url in tasks]
        for fut in as_completed(futures):
            err, warn = fut.result()
            if err:
                errors.append(err)
            if warn:
                warnings.append(warn)

    return active_url, errors, warnings


def check_folder_accurate(folder_path: str, msg: dict) -> tuple[str, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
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
                if not clean or clean.startswith("data:"):
                    continue
                if clean.startswith(("http://", "https://")):
                    remote_tasks.append((f"IMG:{fname}", clean))
                else:
                    full_img = os.path.normpath(os.path.join(os.path.dirname(path), clean))
                    if not os.path.exists(full_img):
                        errors.append(msg["err_local_img"].format(file=fname, img=clean))

    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(verify_asset, kind, url, msg) for kind, url in remote_tasks]
        for fut in as_completed(futures):
            err, warn = fut.result()
            if err:
                errors.append(err)
            if warn:
                warnings.append(warn)

    return folder_path, errors, warnings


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
        target, errors, warnings = check_folder_accurate(folder, msg)
    else:
        target, errors, warnings = check_url_accurate(target_raw, msg)

    if not errors:
        print(msg["ok"].format(target=target))
        if warnings:
            print(f"({len(warnings)} ta ogohlantirish/eslatma bor, lekin haqiqiy xato emas)")
        return

    out_dir = os.path.join(BASE_DIR, "xatoalar")
    os.makedirs(out_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    report_path = os.path.join(out_dir, f"report_{lang}_{stamp}.txt")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"=== {msg['header']} ===\n")
        f.write(f"{msg['target']}: {target}\n")
        f.write(f"{msg['time']}: {datetime.now().isoformat(timespec='seconds')}\n\n")
        f.write(f"{msg['errors']} ({len(errors)}):\n")
        for item in errors:
            f.write(f"- {item}\n")
        if warnings:
            f.write(f"\n{msg['warnings']} ({len(warnings)}):\n")
            for item in warnings:
                f.write(f"- {item}\n")

    print(msg["found"].format(count=len(errors), path=report_path))
    notify_windows(msg["notif_title"], msg["notif_body"].format(count=len(errors)))


if __name__ == "__main__":
    main()

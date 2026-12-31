


<div align="center">

# 🔍 Link & Bug Checker (PRO)

**Real-time ON/OFF scanner for 404 errors, broken links, and missing images across live websites and local folders.**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![Languages](https://img.shields.io/badge/Lang-UZB%20%7C%20ENG-EAB308?style=for-the-badge)](#language-selection)
[![License](https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge)](#license)

</div>

---

## ✨ Features

- **Real Network Checks:** Sends parallel (`ThreadPoolExecutor`) requests to `<a>` links and `<img>` assets to detect `404` / `500` responses and connection errors.
- **Local Folder Scanning:** Leave the URL empty or type `no` / `yoq` to scan `.html` files inside a chosen directory.
- **Strict ON/OFF Control:** State persists in `state.json`. Running `off.bat` keeps subsequent `start.bat` runs disabled.
- **Bilingual Output (`1 = UZB`, `2 = ENG`):** Console prompts, folder dialog, Windows notifications, and `.txt` reports match your selected language.
- **Smart Alerts:** Triggers a Windows notification only when issues are found and writes a readable report to `xatoalar/`.

---

## 📁 Project Structure

```text
link-checker/
├── start.bat     # Main launcher (ON/OFF + language + URL/folder)
├── on.bat        # Enables the plugin (ON) and starts it
├── off.bat       # Disables the plugin (OFF) for future launches
├── checker.py    # Core scanner, parallel prober, and report writer
├── state.json    # Persisted state (enabled, lang) — auto-created
└── xatoalar/     # Generated .txt issue reports

🚀 Quick StartDownload the repository (Code → Download ZIP) and extract it.Double-click start.bat (Python is auto-detected).Choose a language: 1 (O‘zbekcha) or 2 (English).Enter a target URL (e.g. https://example.com) or leave blank / type no to scan a folder.🎛️ ControlsFile / CommandPurposestart.batChecks state, prompts for language, and runs the scanoff.batSets state to OFF; blocks future start.bat runson.batSets state to ON and launches the scanner

⚠️ Requirements & Note
OS: Windows 10 / 11

Python: 3.x (no extra pip dependencies required)

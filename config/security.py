import os
import subprocess
import webbrowser

APP_ALLOWLIST = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "paint": ["mspaint.exe"],
    "explorer": ["explorer.exe"],
}

def open_allowed_app(name):
    key = name.lower().strip()
    if key not in APP_ALLOWLIST:
        return False, "That app is not in ARIS's safe app list."
    try:
        subprocess.Popen(APP_ALLOWLIST[key], shell=False)
        return True, f"Opening {key}."
    except Exception as exc:
        return False, f"Could not open {key}: {exc}"

def open_web_search(query):
    if not query.strip():
        return False, "Search text is empty."
    webbrowser.open("https://www.google.com/search?q=" + __import__("urllib.parse").parse.quote(query))
    return True, "Opened a web search."

def safe_path(path):
    expanded = os.path.abspath(os.path.expanduser(path))
    return expanded

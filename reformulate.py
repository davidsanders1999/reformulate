#!/usr/bin/env python3
"""reformulate.py — gently reword the text in the clipboard via OpenAI.

Cross-platform (macOS + Windows). Workflow:
  1. select text and copy it      (Cmd+C on macOS, Ctrl+C on Windows)
  2. trigger this script          (macOS: Shortcuts/Kurzbefehle, Windows: AutoHotkey)
  3. paste the result             (Cmd+V on macOS, Ctrl+V on Windows)

The script reads the clipboard, sends the text to OpenAI and writes the
improved version back to the clipboard. Gentle edit: fix grammar/spelling,
improve clarity and flow, while keeping language, meaning, length and the
author's tone.

On an empty clipboard or any error the clipboard is left unchanged — a
following paste then simply re-inserts the original, so nothing is lost.

API key: read from the OPENAI_API_KEY environment variable, or from a `.env`
file (searched next to this script, then in the user's home directory).
"""

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

MODEL = "gpt-4.1-mini"  # fast, small model; bump here for more quality
TIMEOUT = 30

SYSTEM_PROMPT = (
    "Du bist ein praeziser Lektor. Formuliere den folgenden Text sanft besser: "
    "korrigiere Grammatik und Rechtschreibung, verbessere Verstaendlichkeit und "
    "Lesefluss. Behalte dabei Sprache, Bedeutung, ungefaehre Laenge sowie Ton "
    "und Stimme des Autors bei. Erfinde nichts dazu und lasse nichts weg. "
    "Antworte ausschliesslich mit dem umformulierten Text — ohne "
    "Anfuehrungszeichen, ohne Vorrede, ohne Erklaerung."
)

IS_MAC = sys.platform == "darwin"
IS_WINDOWS = sys.platform.startswith("win")


def fail(msg):
    print(msg, file=sys.stderr)
    sys.exit(1)


# --- clipboard -------------------------------------------------------------

def get_clipboard():
    if IS_MAC:
        return subprocess.run(["pbpaste"], capture_output=True, text=True).stdout
    if IS_WINDOWS:
        return _win_get_clipboard()
    fail(f"Nicht unterstuetzte Plattform: {sys.platform}")


def set_clipboard(text):
    if IS_MAC:
        subprocess.run(["pbcopy"], input=text, text=True)
        return
    if IS_WINDOWS:
        _win_set_clipboard(text)
        return
    fail(f"Nicht unterstuetzte Plattform: {sys.platform}")


def _win_get_clipboard():
    import ctypes
    from ctypes import wintypes

    cf_unicodetext = 13
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.GetClipboardData.argtypes = [wintypes.UINT]
    user32.GetClipboardData.restype = wintypes.HANDLE
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = wintypes.LPVOID
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]

    if not user32.OpenClipboard(None):
        return ""
    try:
        if not user32.IsClipboardFormatAvailable(cf_unicodetext):
            return ""
        handle = user32.GetClipboardData(cf_unicodetext)
        if not handle:
            return ""
        ptr = kernel32.GlobalLock(handle)
        if not ptr:
            return ""
        try:
            return ctypes.c_wchar_p(ptr).value or ""
        finally:
            kernel32.GlobalUnlock(handle)
    finally:
        user32.CloseClipboard()


def _win_set_clipboard(text):
    import ctypes
    from ctypes import wintypes

    cf_unicodetext = 13
    gmem_moveable = 0x0002
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = wintypes.LPVOID
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE

    buf = ctypes.create_unicode_buffer(text)  # includes terminating null
    size = ctypes.sizeof(buf)
    handle = kernel32.GlobalAlloc(gmem_moveable, size)
    if not handle:
        fail("GlobalAlloc fehlgeschlagen")
    ptr = kernel32.GlobalLock(handle)
    ctypes.memmove(ptr, buf, size)
    kernel32.GlobalUnlock(handle)
    if not user32.OpenClipboard(None):
        fail("OpenClipboard fehlgeschlagen")
    try:
        user32.EmptyClipboard()
        if not user32.SetClipboardData(cf_unicodetext, handle):
            fail("SetClipboardData fehlgeschlagen")
        # ownership of handle passes to the clipboard — do not free it
    finally:
        user32.CloseClipboard()


# --- api key ---------------------------------------------------------------

def load_api_key():
    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return key.strip()
    candidates = [Path(__file__).resolve().parent / ".env", Path.home() / ".env"]
    for path in candidates:
        key = _read_env_value(path, "OPENAI_API_KEY")
        if key:
            return key
    fail("OPENAI_API_KEY weder in der Umgebung noch in einer .env gefunden")


def _read_env_value(path, name):
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if stripped.startswith(name) and "=" in stripped:
                    _, _, value = stripped.partition("=")
                    return value.strip().strip('"').strip("'")
    except OSError:
        return None
    return None


# --- openai ----------------------------------------------------------------

def reformulate(text, api_key):
    payload = {
        "model": MODEL,
        "temperature": 0.4,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
    }
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        fail(f"OpenAI-Fehler HTTP {e.code}: {body}")
    except urllib.error.URLError as e:
        fail(f"Netzwerkfehler: {e}")
    return data["choices"][0]["message"]["content"].strip()


def main():
    original = get_clipboard()
    if not original.strip():
        fail("Zwischenablage leer — nichts zu tun.")
    api_key = load_api_key()
    improved = reformulate(original, api_key)
    if not improved:
        fail("Leere Antwort von OpenAI — Zwischenablage unveraendert.")
    set_clipboard(improved)


if __name__ == "__main__":
    main()

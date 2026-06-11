; reformulate.ahk — Windows-Ausloeser fuer reformulate.py
; Tastenkuerzel Strg+Alt+F: ruft das Skript, das die Zwischenablage umformuliert.
; Ablauf wie auf dem Mac: du druckst selbst Strg+C, dann Strg+Alt+F, dann Strg+V.
;
; Voraussetzung: AutoHotkey v2 und Python installiert und im PATH.
; Lege diese Datei neben reformulate.py und starte sie (Doppelklick / Autostart).

#Requires AutoHotkey v2.0

^!f:: RunWait('pythonw "' A_ScriptDir '\reformulate.py"', , "Hide")

@echo off
rem Double-click it. Asks for administrator rights, which bluthund needs. Writes journal.txt, and bench.txt after that.
powershell -NoProfile -Command "Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File \"%~dp0journal.ps1\"'"

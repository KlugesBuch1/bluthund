@echo off
rem Double-click it. Asks for administrator rights, which bluthund needs, and writes bench.txt.
powershell -NoProfile -Command "Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File \"%~dp0bench.ps1\"'"

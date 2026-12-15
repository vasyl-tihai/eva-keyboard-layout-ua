@echo off
rem Evelina keyboard layout: asks for administrator rights and runs uninstall.ps1
powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile -NoExit -ExecutionPolicy Bypass -File \"%~dp0uninstall.ps1\"'"

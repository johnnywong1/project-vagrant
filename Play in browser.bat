@echo off
title Project Vagrant
python "%~dp0tools\play_in_browser.py" %*
if errorlevel 1 pause

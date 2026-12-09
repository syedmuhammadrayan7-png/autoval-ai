@echo off
py -3.13 "%~dp0scripts\services.py" setup
exit /b %errorlevel%
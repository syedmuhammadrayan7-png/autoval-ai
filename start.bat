@echo off
"%~dp0backend\.venv\Scripts\python.exe" "%~dp0scripts\services.py" start
exit /b %errorlevel%
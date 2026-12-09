@echo off
"%~dp0backend\.venv\Scripts\python.exe" "%~dp0scripts\services.py" train
exit /b %errorlevel%
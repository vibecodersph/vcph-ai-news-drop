@echo off
setlocal
for %%I in ("%~dp0..") do set "ROOT=%%~fI"
set "VCPH_HOME=%ROOT%\var"
if not exist "%VCPH_HOME%\logs" mkdir "%VCPH_HOME%\logs"
set "PY=%ROOT%\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" -u "%ROOT%\engine\ai_news_discord.py" >> "%VCPH_HOME%\logs\daily-drop.log" 2>&1
exit /b %ERRORLEVEL%

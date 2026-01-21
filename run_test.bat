@echo off
setlocal enabledelayedexpansion
set ROOT_DIR=%~dp0
if "%TARGET_FILE%"=="" set TARGET_FILE=input.py
if "%PYTHON_BIN%"=="" set PYTHON_BIN=python

"%PYTHON_BIN%" "%ROOT_DIR%run_test_core.py"
set EXITCODE=%ERRORLEVEL%
endlocal & exit /b %EXITCODE%


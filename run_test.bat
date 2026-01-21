@echo off
setlocal
echo Running tests for %1
set TARGET=%1
if "%TARGET%"=="" set TARGET=input.py
python test_runner.py "%TARGET%"
endlocal

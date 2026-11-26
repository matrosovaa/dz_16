@echo off
set OUTPUT=%1
if "%OUTPUT%"=="" set OUTPUT=result.yaml
python "%~dp0src\main.py" --output "%OUTPUT%"

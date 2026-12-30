@echo off
chcp 65001 >nul
where py >nul 2>nul && (set PY=py) || (set PY=python)
cd /d "%~dp0"
%PY% gt7_engenheiro.py
pause

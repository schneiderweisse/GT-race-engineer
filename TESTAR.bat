@echo off
chcp 65001 >nul
where py >nul 2>nul && (set PY=py) || (set PY=python)
cd /d "%~dp0"
echo Teste sem o PS4: um simulador vai fingir ser o GT7 (voltas de 20 segundos).
start "Simulador GT7" cmd /k "%PY% simulador.py"
timeout /t 2 >nul
%PY% gt7_engenheiro.py --ip 127.0.0.1 --sessao teste
pause

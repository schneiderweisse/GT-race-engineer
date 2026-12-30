@echo off
chcp 65001 >nul
where py >nul 2>nul && (set PY=py) || (set PY=python)
echo Instalando a biblioteca que o engenheiro precisa...
cd /d "%~dp0"
%PY% -m pip install --upgrade -r requirements.txt
echo.
echo Pronto! Agora use o TESTAR.bat (sem PS4) ou o INICIAR.bat (com o GT7).
pause

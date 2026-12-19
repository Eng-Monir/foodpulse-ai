@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not defined FOODPULSE_OLLAMA_MODEL set "FOODPULSE_OLLAMA_MODEL=qwen2.5:0.5b"
echo ==========================================
echo          FOODPULSE AI - MONIR
 echo  Uso local e gratuito - sem Replit
 echo ==========================================
echo.
echo Depois que o servidor iniciar, acesse no navegador:
echo   http://127.0.0.1:5000
echo.
echo Para encerrar, pressione Ctrl+C nesta janela.
echo.
where py >nul 2>&1
if %ERRORLEVEL%==0 (
   py -3 server.py
   goto fim
)
where python >nul 2>&1
if %ERRORLEVEL%==0 (
   python server.py
   goto fim
)
echo ERRO: Python nao foi encontrado.
echo Instale Python 3.10 ou mais novo, gratuitamente em:
echo https://www.python.org/downloads/
echo Marque "Add Python to PATH" durante a instalacao.
:fim
pause

@echo off
title L.u.M.a App - Instalador para Windows
cls

echo =====================================
echo 🏗️  L.u.M.a App - Instalador Completo
echo =====================================
echo 📦  Sistema de Gestión Empresarial
echo 🚀  Funciona 100%% sin internet
echo =====================================
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python no está instalado
    echo Por favor descarga e instala Python desde:
    echo https://python.org/downloads/
    echo.
    echo Asegúrate de marcar "Add Python to PATH"
    pause
    exit /b 1
)

echo ✅ Python encontrado
echo 🔄 Iniciando instalación...
echo.

REM Ejecutar instalador Python
python setup.py

echo.
echo ✅ Instalación completada
echo 🖥️  Busca 'L.u.M.a App' en tu escritorio
pause
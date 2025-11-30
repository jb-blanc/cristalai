@echo off
REM Script de configuration pour Windows
echo ========================================
echo Configuration de l'environnement virtuel
echo ========================================
echo.

REM Vérifier si Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python n'est pas installe ou pas dans le PATH
    echo Installez Python depuis https://www.python.org/
    pause
    exit /b 1
)

echo Python detecte
python --version
echo.

REM Créer le venv s'il n'existe pas
if not exist "venv" (
    echo Creation de l'environnement virtuel...
    python -m venv venv
    if errorlevel 1 (
        echo [ERREUR] Impossible de creer le venv
        pause
        exit /b 1
    )
    echo [OK] Environnement virtuel cree
) else (
    echo [OK] Environnement virtuel existe deja
)
echo.

REM Activer le venv et installer les dépendances
echo Activation de l'environnement virtuel...
call venv\Scripts\activate.bat

echo.
echo Installation des dependances...
pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo [ERREUR] Erreur lors de l'installation des dependances
    pause
    exit /b 1
)

echo.
echo ========================================
echo [OK] Configuration terminee avec succes !
echo ========================================
echo.
echo Pour activer l'environnement virtuel plus tard, utilisez :
echo   venv\Scripts\activate.bat
echo.
echo Ou executez simplement : activate.bat
echo.
pause


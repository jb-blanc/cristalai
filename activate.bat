@echo off
REM Script pour activer l'environnement virtuel sur Windows
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    if errorlevel 1 (
        echo [ERREUR] Impossible d'activer l'environnement virtuel
        exit /b 1
    )
    echo [OK] Environnement virtuel active
    echo Vous pouvez maintenant executer les scripts Python
) else if exist "venv" (
    echo [ERREUR] Le dossier venv existe mais le fichier d'activation est manquant
    echo Le venv semble etre corrompu. Reinstallez-le avec :
    echo   rmdir /s /q venv
    echo   setup_venv.bat
    exit /b 1
) else (
    echo [ERREUR] L'environnement virtuel n'existe pas
    echo Executez d'abord : setup_venv.bat
    exit /b 1
)


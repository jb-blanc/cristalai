#!/bin/bash
# Script pour activer l'environnement virtuel sur Linux/Mac/Windows (Git Bash)

# Détecter le type de venv (Windows ou Unix)
if [ -f "venv/Scripts/activate" ]; then
    # Venv Windows (utilisé avec Git Bash sur Windows)
    source venv/Scripts/activate
    if [ $? -eq 0 ]; then
        echo "✓ Environnement virtuel activé (Windows)"
        echo "Vous pouvez maintenant exécuter les scripts Python"
    else
        echo "[ERREUR] Impossible d'activer l'environnement virtuel"
        exit 1
    fi
elif [ -f "venv/bin/activate" ]; then
    # Venv Unix (Linux/Mac)
    source venv/bin/activate
    if [ $? -eq 0 ]; then
        echo "✓ Environnement virtuel activé (Unix)"
        echo "Vous pouvez maintenant exécuter les scripts Python"
    else
        echo "[ERREUR] Impossible d'activer l'environnement virtuel"
        exit 1
    fi
elif [ -d "venv" ]; then
    echo "[ERREUR] Le dossier venv existe mais le fichier d'activation est manquant"
    echo "Le venv semble être corrompu. Réinstallez-le avec :"
    echo "  rm -rf venv"
    echo "  bash setup_venv.sh  (Linux/Mac)"
    echo "  setup_venv.bat       (Windows)"
    exit 1
else
    echo "[ERREUR] L'environnement virtuel n'existe pas"
    echo "Exécutez d'abord :"
    echo "  bash setup_venv.sh  (Linux/Mac)"
    echo "  setup_venv.bat     (Windows)"
    exit 1
fi


#!/bin/bash
# Script de configuration pour Linux/Mac

echo "========================================"
echo "Configuration de l'environnement virtuel"
echo "========================================"
echo

# Vérifier si Python est installé
if ! command -v python3 &> /dev/null; then
    echo "[ERREUR] Python 3 n'est pas installé"
    echo "Installez Python 3 depuis https://www.python.org/"
    exit 1
fi

echo "Python détecté"
python3 --version
echo

# Créer le venv s'il n'existe pas
if [ ! -d "venv" ]; then
    echo "Création de l'environnement virtuel..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[ERREUR] Impossible de créer le venv"
        exit 1
    fi
    echo "[OK] Environnement virtuel créé"
else
    echo "[OK] Environnement virtuel existe déjà"
fi
echo

# Activer le venv et installer les dépendances
echo "Activation de l'environnement virtuel..."
source venv/bin/activate

echo
echo "Installation des dépendances..."
pip install --upgrade pip
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "[ERREUR] Erreur lors de l'installation des dépendances"
    exit 1
fi

echo
echo "========================================"
echo "[OK] Configuration terminée avec succès !"
echo "========================================"
echo
echo "Pour activer l'environnement virtuel plus tard, utilisez :"
echo "  source venv/bin/activate"
echo
echo "Ou exécutez simplement : source activate.sh"
echo


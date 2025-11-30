# Guide de démarrage rapide

## 🚀 Installation en 3 étapes

### 1. Créer l'environnement virtuel

**Windows :**
```bash
setup_venv.bat
```

**Linux/Mac :**
```bash
bash setup_venv.sh
```

Ce script va :
- Créer un environnement virtuel Python (`venv/`)
- Installer toutes les dépendances nécessaires

### 2. Activer l'environnement virtuel

**Windows :**
```bash
activate.bat
```

**Linux/Mac :**
```bash
source activate.sh
```

> ⚠️ **Important :** Vous devez activer le venv à chaque nouvelle session de terminal !

### 3. Utiliser les outils

Une fois le venv activé, vous verrez `(venv)` dans votre terminal.

```bash
# Préparer la structure
python prepare_data.py

# Annoter vos images
python annotate.py

# Entraîner le modèle
python train.py

# Détecter les cristaux
python detect.py --image data/images/rock1.jpg
```

## 📝 Workflow complet

1. **Placer vos images** dans `data/images/`
2. **Activer le venv** : `activate.bat` (Windows) ou `source activate.sh` (Linux/Mac)
3. **Annoter** : `python annotate.py`
4. **Entraîner** : `python train.py`
5. **Détecter** : `python detect.py --folder data/images/`

## ❓ Problèmes courants

**"python n'est pas reconnu"**
- Assurez-vous que Python est installé et dans le PATH
- Sur Windows, essayez `py` au lieu de `python`

**"ModuleNotFoundError"**
- Assurez-vous que le venv est activé (vous devriez voir `(venv)` dans le terminal)
- Réinstallez les dépendances : `pip install -r requirements.txt`

**"Le venv n'existe pas"**
- Exécutez d'abord `setup_venv.bat` (Windows) ou `bash setup_venv.sh` (Linux/Mac)


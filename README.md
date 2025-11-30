# Détection de Cristaux dans les Coupes de Roche

Ce projet permet d'entraîner un modèle d'IA pour détecter des cristaux dans des photos de coupe de roche et de les mettre en évidence.

## Structure du Projet

```
cristalai/
├── data/
│   ├── images/          # Vos photos de roches
│   ├── labels/          # Annotations YOLO (sera créé automatiquement)
│   └── dataset.yaml     # Configuration du dataset
├── models/              # Modèles entraînés (sera créé automatiquement)
├── results/             # Résultats de détection (sera créé automatiquement)
├── prepare_data.py      # Script pour préparer les annotations
├── annotate.py         # Outil interactif d'annotation
├── train.py            # Script d'entraînement
├── detect.py           # Script de détection
└── requirements.txt    # Dépendances Python
```

## Installation

### Option 1 : Utiliser un environnement virtuel (RECOMMANDÉ)

**Sur Windows :**
```bash
# Créer et configurer le venv
setup_venv.bat

# Activer le venv (à chaque nouvelle session)
activate.bat
```

**Vérifier si le venv est activé :**
- Vous devriez voir `(venv)` au début de votre ligne de commande
- Ou exécutez : `python check_venv.py`

**Sur Linux/Mac :**
```bash
# Créer et configurer le venv
bash setup_venv.sh

# Activer le venv (à chaque nouvelle session)
source activate.sh
```

**Vérifier si le venv est activé :**
- Vous devriez voir `(venv)` au début de votre ligne de commande
- Ou exécutez : `python check_venv.py`

### Option 2 : Installation manuelle

1. Créez un environnement virtuel :
```bash
python -m venv venv
```

2. Activez-le :
   - Windows : `venv\Scripts\activate`
   - Linux/Mac : `source venv/bin/activate`

3. Installez les dépendances :
```bash
pip install -r requirements.txt
```

> **Note :** N'oubliez pas d'activer le venv avant d'exécuter les scripts Python !

## Utilisation

### Étape 1 : Préparer vos données

Placez vos photos dans le dossier `data/images/`.

### Étape 2 : Annoter vos images

Vous avez deux options :

#### Option A : Utiliser l'outil d'annotation intégré (RECOMMANDÉ)

**Assurez-vous d'avoir activé le venv avant !**

```bash
# Windows
activate.bat
python annotate.py

# Linux/Mac
source activate.sh
python annotate.py
```

Cet outil interactif vous permet de :
- Dessiner des annotations autour des cristaux avec la souris
- Zoomer/dézoomer avec la molette de la souris
- Utiliser deux modes de dessin : rectangle ou libre
- Naviguer entre les images avec les flèches ou les touches 'a'/'s'
- Sauvegarder automatiquement les annotations au format YOLO
- Voir le nombre d'annotations déjà créées

**Raccourcis clavier :**
- **Molette de la souris** : Zoomer/Dézoomer
- **Clic gauche + glisser** : Dessiner selon le mode actif
- `r` : Mode rectangle (dessiner des boîtes rectangulaires)
- `f` : Mode libre (tracer une forme libre, convertie en rectangle englobant)
- `z` : Réinitialiser le zoom
- `d` : Supprimer la dernière annotation
- `c` : Effacer toutes les annotations de l'image actuelle
- `s` : Sauvegarder et passer à l'image suivante
- `a` : Sauvegarder et revenir à l'image précédente
- Flèches gauche/droite : Naviguer entre les images
- `q` : Quitter

**Modes de dessin :**
- **Rectangle** : Cliquez et glissez pour dessiner une boîte rectangulaire (mode par défaut)
- **Libre** : Maintenez le clic gauche et tracez une forme libre autour du cristal. La forme sera automatiquement convertie en rectangle englobant pour le format YOLO.

#### Option B : Utiliser un outil d'annotation externe
- Utilisez [LabelImg](https://github.com/tzutalin/labelImg) ou [Roboflow](https://roboflow.com/)
- Exportez les annotations au format YOLO
- Placez les fichiers `.txt` dans `data/labels/` (même nom que les images)

#### Préparer la structure de dossiers
```bash
python prepare_data.py
```

### Étape 3 : Entraîner le modèle

**Assurez-vous d'avoir activé le venv !**

```bash
python train.py
```

Vous pouvez ajuster les paramètres :
```bash
python train.py --epochs 200 --batch 8
```

Le modèle sera sauvegardé dans `models/`.

### Étape 4 : Détecter les cristaux

**Assurez-vous d'avoir activé le venv !**

```bash
# Détecter sur une image
python detect.py --image path/to/image.jpg

# Détecter sur un dossier entier
python detect.py --folder data/images/

# Ajuster le seuil de confiance
python detect.py --image path/to/image.jpg --conf 0.5
```

Les résultats seront sauvegardés dans `results/` avec les cristaux mis en évidence.

## Format des Annotations YOLO

Chaque image doit avoir un fichier `.txt` correspondant dans `data/labels/` avec le format :
```
class_id center_x center_y width height
```

Où :
- `class_id` : 0 pour "cristal"
- Les coordonnées sont normalisées (0-1)

## Conseils

- Utilisez au moins 50-100 images annotées pour un bon résultat
- Variez les conditions d'éclairage et les angles
- Plus vous avez d'images, meilleur sera le modèle


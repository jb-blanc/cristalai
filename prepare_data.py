"""
Script pour préparer les données d'entraînement.
Crée la structure de dossiers et le fichier de configuration dataset.yaml
"""
import os
from pathlib import Path

def create_directory_structure():
    """Crée la structure de dossiers nécessaire"""
    directories = [
        "data/images",
        "data/labels",
        "models",
        "results"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Dossier créé/vérifié : {directory}")

def create_dataset_yaml():
    """Crée le fichier de configuration dataset.yaml pour YOLO"""
    yaml_content = """# Configuration du dataset pour la détection de cristaux
path: data  # chemin relatif au dataset
train: images  # dossier d'entraînement (relatif à 'path')
val: images    # dossier de validation (relatif à 'path')

# Classes
names:
  0: cristal

# Nombre de classes
nc: 1
"""
    
    yaml_path = Path("data/dataset.yaml")
    yaml_path.write_text(yaml_content, encoding='utf-8')
    print(f"✓ Fichier de configuration créé : {yaml_path}")

def check_images():
    """Vérifie les images présentes"""
    images_dir = Path("data/images")
    if images_dir.exists():
        images = list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.png")) + list(images_dir.glob("*.jpeg"))
        print(f"\n✓ {len(images)} image(s) trouvée(s) dans data/images/")
        return len(images)
    else:
        print("\n⚠ Aucune image trouvée dans data/images/")
        return 0

def check_labels():
    """Vérifie les annotations présentes"""
    labels_dir = Path("data/labels")
    if labels_dir.exists():
        labels = list(labels_dir.glob("*.txt"))
        print(f"✓ {len(labels)} annotation(s) trouvée(s) dans data/labels/")
        return len(labels)
    else:
        print("⚠ Aucune annotation trouvée dans data/labels/")
        return 0

def main():
    print("=" * 60)
    print("Préparation des données pour l'entraînement")
    print("=" * 60)
    print()
    
    # Créer la structure
    create_directory_structure()
    print()
    
    # Créer le fichier de configuration
    create_dataset_yaml()
    print()
    
    # Vérifier les données
    num_images = check_images()
    num_labels = check_labels()
    print()
    
    print("=" * 60)
    if num_images == 0:
        print("⚠ ACTION REQUISE : Placez vos images dans data/images/")
    if num_labels == 0:
        print("⚠ ACTION REQUISE : Annotez vos images et placez les fichiers .txt dans data/labels/")
        print("\nPour annoter vos images, vous pouvez utiliser :")
        print("  - LabelImg : https://github.com/tzutalin/labelImg")
        print("  - Roboflow : https://roboflow.com/")
        print("  - CVAT : https://cvat.org/")
    if num_images > 0 and num_labels > 0:
        print(f"✓ Prêt pour l'entraînement avec {num_images} images et {num_labels} annotations")
    print("=" * 60)

if __name__ == "__main__":
    main()


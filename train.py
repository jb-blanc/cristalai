"""
Script pour entraîner le modèle YOLOv8 pour la détection de cristaux
"""
from pathlib import Path
from ultralytics import YOLO
import yaml

def check_dataset():
    """Vérifie que le dataset est prêt"""
    images_dir = Path("data/images")
    labels_dir = Path("data/labels")
    yaml_file = Path("data/dataset.yaml")
    
    if not images_dir.exists():
        print("❌ Erreur : Le dossier data/images/ n'existe pas")
        print("   Exécutez d'abord : python prepare_data.py")
        return False
    
    if not labels_dir.exists():
        print("❌ Erreur : Le dossier data/labels/ n'existe pas")
        print("   Exécutez d'abord : python prepare_data.py")
        return False
    
    if not yaml_file.exists():
        print("❌ Erreur : Le fichier data/dataset.yaml n'existe pas")
        print("   Exécutez d'abord : python prepare_data.py")
        return False
    
    images = list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.png")) + list(images_dir.glob("*.jpeg"))
    labels = list(labels_dir.glob("*.txt"))
    
    if len(images) == 0:
        print("❌ Erreur : Aucune image trouvée dans data/images/")
        return False
    
    if len(labels) == 0:
        print("❌ Erreur : Aucune annotation trouvée dans data/labels/")
        print("   Vous devez annoter vos images avant l'entraînement")
        return False
    
    print(f"✓ Dataset prêt : {len(images)} images, {len(labels)} annotations")
    return True

def split_dataset(train_ratio=0.8):
    """Divise le dataset en train/validation si nécessaire"""
    images_dir = Path("data/images")
    labels_dir = Path("data/labels")
    
    # Pour simplifier, on utilise toutes les images pour train et val
    # Dans un vrai projet, vous devriez séparer les images
    images = sorted(list(images_dir.glob("*.jpg")) + 
                    list(images_dir.glob("*.png")) + 
                    list(images_dir.glob("*.jpeg")))
    
    return images

def train_model(epochs=100, imgsz=640, batch=16):
    """
    Entraîne le modèle YOLOv8
    
    Args:
        epochs: Nombre d'époques d'entraînement
        imgsz: Taille des images (640 est standard)
        batch: Taille du batch
    """
    print("=" * 60)
    print("Entraînement du modèle YOLOv8")
    print("=" * 60)
    print()
    
    if not check_dataset():
        return
    
    # Charger le modèle pré-entraîné YOLOv8n (nano - plus rapide)
    # Vous pouvez aussi utiliser YOLOv8s, YOLOv8m, YOLOv8l, YOLOv8x pour plus de précision
    print("Chargement du modèle YOLOv8n...")
    model = YOLO('yolov8n.pt')  # Commence avec un modèle pré-entraîné
    
    print(f"\nParamètres d'entraînement :")
    print(f"  - Époques : {epochs}")
    print(f"  - Taille d'image : {imgsz}")
    print(f"  - Batch size : {batch}")
    print()
    
    # Entraîner le modèle
    try:
        results = model.train(
            data='data/dataset.yaml',  # Fichier de configuration
            epochs=epochs,
            imgsz=imgsz,
            batch=batch,
            name='cristal_detection',  # Nom de l'expérience
            project='models',  # Dossier de sauvegarde
            save=True,
            plots=True,
            val=True,
        )
        
        print()
        print("=" * 60)
        print("✓ Entraînement terminé avec succès !")
        print("=" * 60)
        print(f"\nModèle sauvegardé dans : models/cristal_detection/")
        print(f"Meilleur modèle : models/cristal_detection/weights/best.pt")
        print(f"Modèle final : models/cristal_detection/weights/last.pt")
        print()
        print("Vous pouvez maintenant utiliser le modèle avec :")
        print("  python detect.py --image path/to/image.jpg")
        
    except Exception as e:
        print(f"\n❌ Erreur pendant l'entraînement : {e}")
        print("\nVérifiez que :")
        print("  - Vos images sont dans data/images/")
        print("  - Vos annotations sont dans data/labels/")
        print("  - Le format YOLO est correct")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Entraîner un modèle YOLOv8 pour la détection de cristaux')
    parser.add_argument('--epochs', type=int, default=100, help='Nombre d\'époques (défaut: 100)')
    parser.add_argument('--imgsz', type=int, default=640, help='Taille des images (défaut: 640)')
    parser.add_argument('--batch', type=int, default=16, help='Taille du batch (défaut: 16)')
    
    args = parser.parse_args()
    
    train_model(epochs=args.epochs, imgsz=args.imgsz, batch=args.batch)


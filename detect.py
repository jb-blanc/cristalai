"""
Script pour détecter les cristaux dans les images et les mettre en évidence
"""
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO
import argparse

def find_model():
    """Trouve le meilleur modèle entraîné"""
    # Chercher le meilleur modèle
    best_model_path = Path("models/cristal_detection/weights/best.pt")
    last_model_path = Path("models/cristal_detection/weights/last.pt")
    
    if best_model_path.exists():
        return str(best_model_path)
    elif last_model_path.exists():
        return str(last_model_path)
    else:
        # Chercher dans tous les sous-dossiers
        models_dir = Path("models")
        if models_dir.exists():
            for model_file in models_dir.rglob("best.pt"):
                return str(model_file)
            for model_file in models_dir.rglob("last.pt"):
                return str(model_file)
    
    return None

def detect_crystals(image_path, model, conf_threshold=0.25, save_path=None):
    """
    Détecte les cristaux dans une image et les met en évidence
    
    Args:
        image_path: Chemin vers l'image
        model: Modèle YOLO chargé
        conf_threshold: Seuil de confiance (0-1)
        save_path: Chemin pour sauvegarder le résultat (optionnel)
    """
    # Charger l'image
    image = cv2.imread(str(image_path))
    if image is None:
        print(f"❌ Impossible de charger l'image : {image_path}")
        return None
    
    # Faire la prédiction
    results = model(str(image_path), conf=conf_threshold)
    
    # Dessiner les détections sur l'image
    annotated_image = results[0].plot()
    
    # Afficher les informations
    detections = results[0].boxes
    num_crystals = len(detections)
    
    print(f"✓ Image : {image_path.name}")
    print(f"  → {num_crystals} cristal(x) détecté(s)")
    
    if num_crystals > 0:
        for i, box in enumerate(detections):
            conf = box.conf.item()
            print(f"    Cristal {i+1} : confiance = {conf:.2%}")
    
    # Sauvegarder si demandé
    if save_path:
        cv2.imwrite(str(save_path), annotated_image)
        print(f"  → Résultat sauvegardé : {save_path}")
    
    return annotated_image, num_crystals

def process_folder(folder_path, model, conf_threshold=0.25, output_dir=None):
    """Traite toutes les images d'un dossier"""
    folder = Path(folder_path)
    if not folder.exists():
        print(f"❌ Le dossier n'existe pas : {folder_path}")
        return
    
    # Créer le dossier de sortie
    if output_dir is None:
        output_dir = Path("results")
    else:
        output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Trouver toutes les images
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp']
    images = []
    for ext in image_extensions:
        images.extend(folder.glob(f"*{ext}"))
        images.extend(folder.glob(f"*{ext.upper()}"))
    
    if len(images) == 0:
        print(f"❌ Aucune image trouvée dans : {folder_path}")
        return
    
    print(f"Traitement de {len(images)} image(s)...")
    print()
    
    total_crystals = 0
    for image_path in images:
        save_path = output_dir / f"detected_{image_path.name}"
        _, num = detect_crystals(image_path, model, conf_threshold, save_path)
        total_crystals += num
        print()
    
    print("=" * 60)
    print(f"✓ Traitement terminé : {total_crystals} cristal(x) détecté(s) au total")
    print(f"  Résultats sauvegardés dans : {output_dir}")
    print("=" * 60)

def main():
    parser = argparse.ArgumentParser(description='Détecter les cristaux dans les images')
    parser.add_argument('--image', type=str, help='Chemin vers une image à traiter')
    parser.add_argument('--folder', type=str, help='Dossier contenant les images à traiter')
    parser.add_argument('--model', type=str, help='Chemin vers le modèle (optionnel, cherche automatiquement)')
    parser.add_argument('--conf', type=float, default=0.25, help='Seuil de confiance (0-1, défaut: 0.25)')
    parser.add_argument('--output', type=str, help='Dossier de sortie (défaut: results/)')
    
    args = parser.parse_args()
    
    # Trouver le modèle
    if args.model:
        model_path = args.model
    else:
        model_path = find_model()
    
    if model_path is None:
        print("❌ Aucun modèle trouvé !")
        print("\nVous devez d'abord entraîner un modèle :")
        print("  python train.py")
        return
    
    print(f"Chargement du modèle : {model_path}")
    model = YOLO(model_path)
    print("✓ Modèle chargé")
    print()
    
    # Traiter l'image ou le dossier
    if args.image:
        image_path = Path(args.image)
        if not image_path.exists():
            print(f"❌ L'image n'existe pas : {args.image}")
            return
        
        output_dir = Path(args.output) if args.output else Path("results")
        output_dir.mkdir(parents=True, exist_ok=True)
        save_path = output_dir / f"detected_{image_path.name}"
        
        detect_crystals(image_path, model, args.conf, save_path)
        
    elif args.folder:
        process_folder(args.folder, model, args.conf, args.output)
        
    else:
        print("❌ Vous devez spécifier --image ou --folder")
        print("\nExemples :")
        print("  python detect.py --image data/images/rock1.jpg")
        print("  python detect.py --folder data/images/")

if __name__ == "__main__":
    main()


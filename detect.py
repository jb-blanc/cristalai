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

def draw_detections(image, boxes, line_thickness=1, font_scale=0.8):
    """
    Dessine les détections sur l'image avec des paramètres personnalisés
    
    Args:
        image: Image OpenCV
        boxes: Objet boxes de YOLO
        line_thickness: Épaisseur des lignes des rectangles
        font_scale: Échelle de la police pour le texte
    """
    annotated = image.copy()
    
    for box in boxes:
        # Récupérer les coordonnées
        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        
        # Récupérer la confiance et la classe
        conf = box.conf.item()
        cls = int(box.cls.item())
        
        # Couleur (vert pour les cristaux)
        color = (0, 255, 0)
        
        # Dessiner le rectangle
        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, line_thickness)
        
        # Préparer le texte du label
        label = f"cristal {conf:.2f}"
        
        # Calculer la taille du texte
        (text_width, text_height), baseline = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 1
        )
        
        # Dessiner le fond du texte
        cv2.rectangle(
            annotated,
            (x1, y1 - text_height - baseline - 2),
            (x1 + text_width, y1),
            color,
            -1
        )
        
        # Dessiner le texte
        cv2.putText(
            annotated,
            label,
            (x1, y1 - baseline - 1),
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            (0, 0, 0),  # Texte en noir
            1
        )
    
    return annotated

def detect_crystals(image_path, model, conf_threshold=0.25, save_path=None, line_thickness=1, font_scale=0.4):
    """
    Détecte les cristaux dans une image et les met en évidence
    
    Args:
        image_path: Chemin vers l'image
        model: Modèle YOLO chargé
        conf_threshold: Seuil de confiance (0-1)
        save_path: Chemin pour sauvegarder le résultat (optionnel)
        line_thickness: Épaisseur des lignes des rectangles (défaut: 1)
        font_scale: Échelle de la police pour le texte (défaut: 0.4)
    """
    # Charger l'image
    image = cv2.imread(str(image_path))
    if image is None:
        print(f"❌ Impossible de charger l'image : {image_path}")
        return None
    
    # Faire la prédiction
    results = model(str(image_path), conf=conf_threshold)
    
    # Dessiner les détections avec paramètres personnalisés
    detections = results[0].boxes
    annotated_image = draw_detections(image, detections, line_thickness, font_scale)
    
    # Afficher les informations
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

def process_folder(folder_path, model, conf_threshold=0.25, output_dir=None, line_thickness=1, font_scale=0.4):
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
        _, num = detect_crystals(image_path, model, conf_threshold, save_path, line_thickness, font_scale)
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
    parser.add_argument('--line-thickness', type=int, default=3, help='Épaisseur des lignes des rectangles (défaut: 3)')
    parser.add_argument('--font-scale', type=float, default=0.8, help='Échelle de la police pour le texte (défaut: 0.8)')
    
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
            print(f"❌ Le chemin n'existe pas : {args.image}")
            return
        
        # Vérifier si c'est un dossier - le traiter automatiquement
        if image_path.is_dir():
            print(f"ℹ️  '{args.image}' est un dossier, traitement de toutes les images...")
            process_folder(image_path, model, args.conf, args.output, args.line_thickness, args.font_scale)
            return
        
        # Vérifier si c'est un fichier image
        if not image_path.is_file():
            print(f"❌ '{args.image}' n'est pas un fichier valide")
            return
        
        output_dir = Path(args.output) if args.output else Path("results")
        output_dir.mkdir(parents=True, exist_ok=True)
        save_path = output_dir / f"detected_{image_path.name}"
        
        detect_crystals(image_path, model, args.conf, save_path, args.line_thickness, args.font_scale)
        
    elif args.folder:
        process_folder(args.folder, model, args.conf, args.output, args.line_thickness, args.font_scale)
        
    else:
        print("❌ Vous devez spécifier --image ou --folder")
        print("\nExemples :")
        print("  python detect.py --image data/images/rock1.jpg")
        print("  python detect.py --folder data/images/")

if __name__ == "__main__":
    main()


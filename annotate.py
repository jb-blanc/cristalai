"""
Outil d'annotation interactif avec interface graphique moderne
Permet de dessiner des boîtes autour des cristaux dans les images
"""
import cv2
import numpy as np
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import yaml

class Annotation:
    """Représente une annotation (boîte + label)"""
    def __init__(self, x1, y1, x2, y2, label="cristal", class_id=0):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.label = label
        self.class_id = class_id

class AnnotationTool:
    def __init__(self, images_dir="data/images", labels_dir="data/labels", dataset_yaml="data/dataset.yaml"):
        self.images_dir = Path(images_dir)
        self.labels_dir = Path(labels_dir)
        self.labels_dir.mkdir(parents=True, exist_ok=True)
        self.dataset_yaml = Path(dataset_yaml)
        
        # Charger les images
        self.image_files = sorted(
            list(self.images_dir.glob("*.jpg")) +
            list(self.images_dir.glob("*.jpeg")) +
            list(self.images_dir.glob("*.png"))
        )
        
        if len(self.image_files) == 0:
            messagebox.showerror("Erreur", f"Aucune image trouvée dans {images_dir}")
            return
        
        # Charger les labels depuis dataset.yaml
        self.load_labels_from_yaml()
        
        # État de l'application
        self.current_image_idx = 0
        self.original_image = None
        self.display_image = None
        self.annotations = []  # Liste d'objets Annotation
        self.selected_annotation_idx = None
        
        # Dessin
        self.drawing = False
        self.start_point = None
        self.current_box = None
        self.draw_mode = 'rectangle'  # 'rectangle' ou 'free'
        self.free_draw_points = []
        
        # Redimensionnement
        self.resizing = False
        self.resize_handle = None  # 'n', 's', 'e', 'w', 'ne', 'nw', 'se', 'sw'
        self.handle_size = 8  # Taille des poignées en pixels
        
        # Zoom
        self.zoom_factor = 1.0
        self.pan_x = 0
        self.pan_y = 0
        
        # Interface
        self.root = None
        self.canvas = None
        self.image_on_canvas = None
        self.annotation_listbox = None
        self.label_combobox = None
        
        # Créer l'interface
        self.create_ui()
        
        # Charger la première image
        self.load_image(0)
    
    def load_labels_from_yaml(self):
        """Charge les labels depuis dataset.yaml"""
        self.labels = ["cristal"]  # Par défaut
        self.label_to_id = {"cristal": 0}
        self.id_to_label = {0: "cristal"}
        
        if self.dataset_yaml.exists():
            try:
                with open(self.dataset_yaml, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                    if 'names' in data:
                        self.labels = []
                        self.label_to_id = {}
                        self.id_to_label = {}
                        for class_id, label_name in data['names'].items():
                            self.labels.append(label_name)
                            self.label_to_id[label_name] = int(class_id)
                            self.id_to_label[int(class_id)] = label_name
            except Exception as e:
                print(f"Erreur lors du chargement de dataset.yaml : {e}")
    
    def save_labels_to_yaml(self):
        """Sauvegarde les labels dans dataset.yaml"""
        names = {}
        for label, class_id in self.label_to_id.items():
            names[class_id] = label
        
        data = {
            'path': 'data',
            'train': 'images',
            'val': 'images',
            'names': names,
            'nc': len(self.labels)
        }
        
        self.dataset_yaml.parent.mkdir(parents=True, exist_ok=True)
        with open(self.dataset_yaml, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
    
    def add_label(self, label_name):
        """Ajoute un nouveau label"""
        if label_name and label_name not in self.labels:
            new_id = max(self.label_to_id.values()) + 1 if self.label_to_id else 0
            self.labels.append(label_name)
            self.label_to_id[label_name] = new_id
            self.id_to_label[new_id] = label_name
            self.save_labels_to_yaml()
            return new_id
        return self.label_to_id.get(label_name, 0)
    
    def create_ui(self):
        """Crée l'interface utilisateur"""
        self.root = tk.Tk()
        self.root.title("Outil d'Annotation - Cristaux")
        self.root.state('zoomed')  # Plein écran sur Windows
        
        # Barre de menu en haut
        self.create_menu_bar()
        
        # Frame principal avec panneaux gauche et droit
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Panel gauche (1/3) - Liste des annotations
        self.create_left_panel(main_frame)
        
        # Panel droit (2/3) - Image
        self.create_right_panel(main_frame)
    
    def create_menu_bar(self):
        """Crée la barre de menu avec boutons"""
        menu_frame = ttk.Frame(self.root, relief=tk.RAISED, borderwidth=2)
        menu_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Boutons d'outils
        ttk.Button(menu_frame, text="📐 Rectangle", command=self.set_rectangle_mode).pack(side=tk.LEFT, padx=5)
        ttk.Button(menu_frame, text="✏️ Libre", command=self.set_free_mode).pack(side=tk.LEFT, padx=5)
        ttk.Separator(menu_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Boutons de navigation
        ttk.Button(menu_frame, text="◀ Précédent", command=self.prev_image).pack(side=tk.LEFT, padx=5)
        ttk.Button(menu_frame, text="Suivant ▶", command=self.next_image).pack(side=tk.LEFT, padx=5)
        ttk.Separator(menu_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Boutons d'actions
        ttk.Button(menu_frame, text="🗑️ Supprimer", command=self.delete_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(menu_frame, text="🗑️ Effacer tout", command=self.clear_all).pack(side=tk.LEFT, padx=5)
        ttk.Separator(menu_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Boutons zoom
        ttk.Button(menu_frame, text="🔍+ Zoom", command=self.zoom_in).pack(side=tk.LEFT, padx=5)
        ttk.Button(menu_frame, text="🔍- Dézoom", command=self.zoom_out).pack(side=tk.LEFT, padx=5)
        ttk.Button(menu_frame, text="🔍 Reset", command=self.reset_zoom).pack(side=tk.LEFT, padx=5)
        ttk.Separator(menu_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Bouton sauvegarder
        ttk.Button(menu_frame, text="💾 Sauvegarder", command=self.save_annotations).pack(side=tk.LEFT, padx=5)
        
        # Info image
        self.image_info_label = ttk.Label(menu_frame, text="")
        self.image_info_label.pack(side=tk.RIGHT, padx=10)
    
    def create_left_panel(self, parent):
        """Crée le panneau gauche avec la liste des annotations"""
        left_frame = ttk.Frame(parent)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 5))
        left_frame.config(width=300)
        
        # Titre
        title_label = ttk.Label(left_frame, text="Annotations", font=('Arial', 12, 'bold'))
        title_label.pack(pady=5)
        
        # Liste des annotations
        list_frame = ttk.Frame(left_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.annotation_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set)
        self.annotation_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.annotation_listbox.bind('<<ListboxSelect>>', self.on_annotation_select)
        scrollbar.config(command=self.annotation_listbox.yview)
        
        # Frame pour le label
        label_frame = ttk.LabelFrame(left_frame, text="Label")
        label_frame.pack(fill=tk.X, pady=5, padx=5)
        
        # Combobox pour le label
        self.label_combobox = ttk.Combobox(label_frame, values=self.labels, state='normal')
        self.label_combobox.pack(fill=tk.X, padx=5, pady=5)
        self.label_combobox.bind('<<ComboboxSelected>>', self.on_label_change)
        self.label_combobox.bind('<Return>', self.on_label_enter)
        self.label_combobox.bind('<FocusOut>', self.on_label_enter)
    
    def create_right_panel(self, parent):
        """Crée le panneau droit avec l'image"""
        right_frame = ttk.Frame(parent)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Frame avec scrollbars
        canvas_frame = ttk.Frame(right_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbars
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Canvas pour l'image
        self.canvas = tk.Canvas(canvas_frame, bg='gray', cursor='crosshair',
                                xscrollcommand=h_scrollbar.set,
                                yscrollcommand=v_scrollbar.set)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        h_scrollbar.config(command=self.canvas.xview)
        v_scrollbar.config(command=self.canvas.yview)
        
        # Bindings pour le canvas
        self.canvas.bind('<Button-1>', self.on_canvas_click)
        self.canvas.bind('<B1-Motion>', self.on_canvas_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_canvas_release)
        self.canvas.bind('<MouseWheel>', self.on_canvas_wheel)
        self.canvas.bind('<Button-4>', self.on_canvas_wheel)  # Linux
        self.canvas.bind('<Button-5>', self.on_canvas_wheel)  # Linux
        
        # Bindings pour le déplacement avec la souris
        self.canvas.bind('<Button-2>', self.on_canvas_middle_click)  # Clic molette
        self.canvas.bind('<B2-Motion>', self.on_canvas_pan)
    
    def set_rectangle_mode(self):
        """Active le mode rectangle"""
        self.draw_mode = 'rectangle'
        print("Mode rectangle activé")
    
    def set_free_mode(self):
        """Active le mode libre"""
        self.draw_mode = 'free'
        print("Mode libre activé")
    
    def update_annotation_list(self):
        """Met à jour la liste des annotations"""
        self.annotation_listbox.delete(0, tk.END)
        for i, ann in enumerate(self.annotations):
            text = f"{i+1}. {ann.label} ({ann.x1:.0f},{ann.y1:.0f}) - ({ann.x2:.0f},{ann.y2:.0f})"
            self.annotation_listbox.insert(tk.END, text)
    
    def on_annotation_select(self, event):
        """Quand une annotation est sélectionnée dans la liste"""
        selection = self.annotation_listbox.curselection()
        if selection:
            self.selected_annotation_idx = selection[0]
            ann = self.annotations[self.selected_annotation_idx]
            self.label_combobox.set(ann.label)
            self.update_display()
    
    def on_label_change(self, event=None):
        """Quand le label change dans la combobox"""
        if self.selected_annotation_idx is not None:
            new_label = self.label_combobox.get()
            ann = self.annotations[self.selected_annotation_idx]
            ann.label = new_label
            # Mettre à jour le class_id
            ann.class_id = self.add_label(new_label)
            self.update_annotation_list()
            self.update_display()
    
    def on_label_enter(self, event=None):
        """Quand on appuie sur Entrée dans la combobox"""
        new_label = self.label_combobox.get()
        if new_label and new_label not in self.labels:
            # Ajouter le nouveau label
            self.labels.append(new_label)
            self.label_combobox['values'] = self.labels
            self.add_label(new_label)
        self.on_label_change()
    
    def load_image(self, idx):
        """Charge une image"""
        if 0 <= idx < len(self.image_files):
            self.current_image_idx = idx
            image_path = self.image_files[idx]
            self.original_image = cv2.imread(str(image_path))
            
            if self.original_image is None:
                messagebox.showerror("Erreur", f"Impossible de charger : {image_path}")
                return False
            
            # Réinitialiser
            self.zoom_factor = 1.0
            self.pan_x = 0
            self.pan_y = 0
            self.selected_annotation_idx = None
            
            # Charger les annotations
            self.load_annotations()
            
            # Mettre à jour l'info
            self.image_info_label.config(
                text=f"Image {self.current_image_idx + 1}/{len(self.image_files)} - {image_path.name}"
            )
            
            self.update_display()
            return True
        return False
    
    def load_annotations(self):
        """Charge les annotations depuis le fichier .txt"""
        self.annotations = []
        
        if self.current_image_idx >= len(self.image_files):
            return
        
        image_file = self.image_files[self.current_image_idx]
        label_file = self.labels_dir / (image_file.stem + ".txt")
        
        if label_file.exists():
            orig_h, orig_w = self.original_image.shape[:2]
            
            with open(label_file, 'r') as f:
                for line in f:
                    parts = line.strip().split()
                    if len(parts) == 5:
                        class_id, cx, cy, w, h = map(float, parts)
                        class_id = int(class_id)
                        
                        # Convertir en coordonnées absolues
                        x1 = int((cx - w/2) * orig_w)
                        y1 = int((cy - h/2) * orig_h)
                        x2 = int((cx + w/2) * orig_w)
                        y2 = int((cy + h/2) * orig_h)
                        
                        # Récupérer le label
                        label = self.id_to_label.get(class_id, "cristal")
                        
                        self.annotations.append(Annotation(x1, y1, x2, y2, label, class_id))
        
        self.update_annotation_list()
    
    def save_annotations(self):
        """Sauvegarde les annotations au format YOLO"""
        if self.current_image_idx >= len(self.image_files):
            return
        
        image_file = self.image_files[self.current_image_idx]
        label_file = self.labels_dir / (image_file.stem + ".txt")
        
        orig_h, orig_w = self.original_image.shape[:2]
        
        with open(label_file, 'w') as f:
            for ann in self.annotations:
                # Convertir en format YOLO
                cx = ((ann.x1 + ann.x2) / 2.0) / orig_w
                cy = ((ann.y1 + ann.y2) / 2.0) / orig_h
                w = abs(ann.x2 - ann.x1) / orig_w
                h = abs(ann.y2 - ann.y1) / orig_h
                
                # S'assurer que le class_id est à jour
                ann.class_id = self.label_to_id.get(ann.label, 0)
                
                f.write(f"{ann.class_id} {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}\n")
        
        messagebox.showinfo("Sauvegarde", f"Annotations sauvegardées : {len(self.annotations)} annotation(s)")
    
    def screen_to_image_coords(self, x, y):
        """Convertit les coordonnées du canvas vers l'image originale"""
        if self.original_image is None:
            return x, y
        
        # Coordonnées dans le canvas (avec scroll)
        canvas_x = self.canvas.canvasx(x)
        canvas_y = self.canvas.canvasy(y)
        
        orig_h, orig_w = self.original_image.shape[:2]
        
        # Calculer les dimensions de l'image zoomée
        zoomed_w = int(orig_w * self.zoom_factor)
        zoomed_h = int(orig_h * self.zoom_factor)
        
        # Convertir directement : coordonnées canvas -> image zoomée -> image originale
        img_x = int((canvas_x / zoomed_w) * orig_w) if zoomed_w > 0 else 0
        img_y = int((canvas_y / zoomed_h) * orig_h) if zoomed_h > 0 else 0
        
        return max(0, min(img_x, orig_w - 1)), max(0, min(img_y, orig_h - 1))
    
    def get_resize_handle(self, x, y, ann):
        """Détermine si le clic est sur une poignée de redimensionnement"""
        if ann is None:
            return None
        
        # Coordonnées dans l'image zoomée
        orig_h, orig_w = self.original_image.shape[:2]
        scale_x = (orig_w * self.zoom_factor) / orig_w
        scale_y = (orig_h * self.zoom_factor) / orig_h
        
        sx1 = int(ann.x1 * scale_x)
        sy1 = int(ann.y1 * scale_y)
        sx2 = int(ann.x2 * scale_x)
        sy2 = int(ann.y2 * scale_y)
        
        # Coordonnées canvas
        canvas_x = self.canvas.canvasx(x)
        canvas_y = self.canvas.canvasy(y)
        
        # Taille des poignées en coordonnées canvas
        handle_size = self.handle_size
        
        # Vérifier chaque poignée
        handles = {
            'nw': (sx1, sy1),  # Nord-ouest
            'ne': (sx2, sy1),  # Nord-est
            'sw': (sx1, sy2),  # Sud-ouest
            'se': (sx2, sy2),  # Sud-est
            'n': ((sx1 + sx2) // 2, sy1),  # Nord
            's': ((sx1 + sx2) // 2, sy2),  # Sud
            'w': (sx1, (sy1 + sy2) // 2),  # Ouest
            'e': (sx2, (sy1 + sy2) // 2),  # Est
        }
        
        for handle_name, (hx, hy) in handles.items():
            if abs(canvas_x - hx) <= handle_size and abs(canvas_y - hy) <= handle_size:
                return handle_name
        
        return None
    
    def on_canvas_click(self, event):
        """Gestion du clic sur le canvas"""
        img_x, img_y = self.screen_to_image_coords(event.x, event.y)
        
        # Vérifier si on clique sur une poignée de redimensionnement
        if self.selected_annotation_idx is not None:
            ann = self.annotations[self.selected_annotation_idx]
            handle = self.get_resize_handle(event.x, event.y, ann)
            if handle:
                self.resizing = True
                self.resize_handle = handle
                return
        
        # Sinon, mode dessin normal
        if self.draw_mode == 'rectangle':
            self.drawing = True
            self.start_point = (img_x, img_y)
            self.current_box = (img_x, img_y, img_x, img_y)
        elif self.draw_mode == 'free':
            self.drawing = True
            self.free_draw_points = [(img_x, img_y)]
    
    def on_canvas_drag(self, event):
        """Gestion du glisser sur le canvas"""
        img_x, img_y = self.screen_to_image_coords(event.x, event.y)
        
        # Redimensionnement
        if self.resizing and self.selected_annotation_idx is not None:
            ann = self.annotations[self.selected_annotation_idx]
            
            # Sauvegarder les coordonnées originales
            x1, y1, x2, y2 = ann.x1, ann.y1, ann.x2, ann.y2
            
            # Appliquer le redimensionnement selon la poignée
            if 'n' in self.resize_handle:
                y1 = img_y
            if 's' in self.resize_handle:
                y2 = img_y
            if 'w' in self.resize_handle:
                x1 = img_x
            if 'e' in self.resize_handle:
                x2 = img_x
            
            # Mettre à jour l'annotation
            ann.x1 = min(x1, x2)
            ann.x2 = max(x1, x2)
            ann.y1 = min(y1, y2)
            ann.y2 = max(y1, y2)
            
            self.update_annotation_list()
            self.update_display()
            return
        
        # Dessin normal
        if not self.drawing:
            return
        
        if self.draw_mode == 'rectangle':
            if self.start_point:
                self.current_box = (self.start_point[0], self.start_point[1], img_x, img_y)
                self.update_display()
        elif self.draw_mode == 'free':
            self.free_draw_points.append((img_x, img_y))
            self.update_display()
    
    def on_canvas_release(self, event):
        """Gestion du relâchement sur le canvas"""
        # Fin du redimensionnement
        if self.resizing:
            self.resizing = False
            self.resize_handle = None
            return
        
        if not self.drawing:
            return
        
        self.drawing = False
        img_x, img_y = self.screen_to_image_coords(event.x, event.y)
        
        if self.draw_mode == 'rectangle':
            if self.current_box:
                x1, y1, x2, y2 = self.current_box
                if abs(x2 - x1) > 10 and abs(y2 - y1) > 10:
                    x1, x2 = min(x1, x2), max(x1, x2)
                    y1, y2 = min(y1, y2), max(y1, y2)
                    
                    # Créer une nouvelle annotation
                    default_label = self.labels[0] if self.labels else "cristal"
                    class_id = self.label_to_id.get(default_label, 0)
                    ann = Annotation(x1, y1, x2, y2, default_label, class_id)
                    self.annotations.append(ann)
                    self.update_annotation_list()
                    self.current_box = None
                    self.update_display()
        
        elif self.draw_mode == 'free':
            if len(self.free_draw_points) > 5:
                # Convertir en rectangle englobant
                xs = [p[0] for p in self.free_draw_points]
                ys = [p[1] for p in self.free_draw_points]
                x1, y1 = min(xs), min(ys)
                x2, y2 = max(xs), max(ys)
                
                if abs(x2 - x1) > 10 and abs(y2 - y1) > 10:
                    default_label = self.labels[0] if self.labels else "cristal"
                    class_id = self.label_to_id.get(default_label, 0)
                    ann = Annotation(x1, y1, x2, y2, default_label, class_id)
                    self.annotations.append(ann)
                    self.update_annotation_list()
            
            self.free_draw_points = []
            self.update_display()
    
    def on_canvas_wheel(self, event):
        """Gestion de la molette pour le zoom"""
        # Zoom centré sur la position de la souris
        if self.original_image is None:
            return
        
        # Coordonnées de la souris avant zoom
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = self.canvas.canvasy(event.y)
        
        # Changer le zoom
        old_zoom = self.zoom_factor
        if event.delta > 0 or event.num == 4:
            self.zoom_factor = min(self.zoom_factor * 1.1, 5.0)
        else:
            self.zoom_factor = max(self.zoom_factor / 1.1, 0.2)
        
        # Ajuster la position de scroll pour zoomer sur le point de la souris
        if old_zoom != self.zoom_factor:
            zoom_ratio = self.zoom_factor / old_zoom
            new_x = canvas_x * zoom_ratio
            new_y = canvas_y * zoom_ratio
            
            self.canvas.xview_moveto((new_x - event.x) / self.canvas.winfo_width())
            self.canvas.yview_moveto((new_y - event.y) / self.canvas.winfo_height())
        
        self.update_display()
    
    def on_canvas_middle_click(self, event):
        """Démarre le pan avec le clic molette"""
        self.canvas.scan_mark(event.x, event.y)
    
    def on_canvas_pan(self, event):
        """Pan avec le clic molette"""
        self.canvas.scan_dragto(event.x, event.y, gain=1)
    
    def zoom_in(self):
        """Zoom avant"""
        self.zoom_factor = min(self.zoom_factor * 1.2, 5.0)
        self.update_display()
    
    def zoom_out(self):
        """Zoom arrière"""
        self.zoom_factor = max(self.zoom_factor / 1.2, 0.2)
        self.update_display()
    
    def reset_zoom(self):
        """Réinitialise le zoom"""
        self.zoom_factor = 1.0
        self.update_display()
    
    def delete_selected(self):
        """Supprime l'annotation sélectionnée"""
        if self.selected_annotation_idx is not None:
            self.annotations.pop(self.selected_annotation_idx)
            self.selected_annotation_idx = None
            self.update_annotation_list()
            self.update_display()
        elif self.annotations:
            # Supprimer la dernière
            self.annotations.pop()
            self.update_annotation_list()
            self.update_display()
    
    def clear_all(self):
        """Efface toutes les annotations"""
        if messagebox.askyesno("Confirmer", "Effacer toutes les annotations ?"):
            self.annotations = []
            self.selected_annotation_idx = None
            self.update_annotation_list()
            self.update_display()
    
    def prev_image(self):
        """Image précédente"""
        self.save_annotations()
        if self.current_image_idx > 0:
            self.load_image(self.current_image_idx - 1)
    
    def next_image(self):
        """Image suivante"""
        self.save_annotations()
        if self.current_image_idx < len(self.image_files) - 1:
            self.load_image(self.current_image_idx + 1)
    
    def update_display(self):
        """Met à jour l'affichage de l'image"""
        if self.original_image is None:
            return
        
        # Copier l'image originale
        img = self.original_image.copy()
        orig_h, orig_w = img.shape[:2]
        
        # Appliquer le zoom directement sur l'image originale
        if self.zoom_factor != 1.0:
            new_w = int(orig_w * self.zoom_factor)
            new_h = int(orig_h * self.zoom_factor)
            if self.zoom_factor > 1.0:
                interpolation = cv2.INTER_LANCZOS4
            else:
                interpolation = cv2.INTER_AREA
            img = cv2.resize(img, (new_w, new_h), interpolation=interpolation)
        else:
            new_w, new_h = orig_w, orig_h
        
        # Dessiner les annotations
        scale_x = new_w / orig_w
        scale_y = new_h / orig_h
        
        for i, ann in enumerate(self.annotations):
            # Coordonnées dans l'image zoomée
            sx1 = int(ann.x1 * scale_x)
            sy1 = int(ann.y1 * scale_y)
            sx2 = int(ann.x2 * scale_x)
            sy2 = int(ann.y2 * scale_y)
            
            # Couleur selon sélection
            if i == self.selected_annotation_idx:
                color = (0, 255, 255)  # Cyan pour sélectionné
                thickness = 3
            else:
                color = (0, 255, 0)  # Vert pour non sélectionné
                thickness = 2
            
            cv2.rectangle(img, (sx1, sy1), (sx2, sy2), color, thickness)
            cv2.putText(img, f"{i+1}. {ann.label}", (sx1, sy1-5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            # Dessiner les poignées de redimensionnement si sélectionné
            if i == self.selected_annotation_idx:
                handle_size = int(self.handle_size / self.zoom_factor) if self.zoom_factor > 0 else self.handle_size
                handle_size = max(4, min(handle_size, 12))  # Limiter entre 4 et 12 pixels
                
                # Poignées aux coins
                cv2.rectangle(img, (sx1 - handle_size//2, sy1 - handle_size//2), 
                            (sx1 + handle_size//2, sy1 + handle_size//2), color, -1)  # NW
                cv2.rectangle(img, (sx2 - handle_size//2, sy1 - handle_size//2), 
                            (sx2 + handle_size//2, sy1 + handle_size//2), color, -1)  # NE
                cv2.rectangle(img, (sx1 - handle_size//2, sy2 - handle_size//2), 
                            (sx1 + handle_size//2, sy2 + handle_size//2), color, -1)  # SW
                cv2.rectangle(img, (sx2 - handle_size//2, sy2 - handle_size//2), 
                            (sx2 + handle_size//2, sy2 + handle_size//2), color, -1)  # SE
                
                # Poignées au milieu des bords
                mid_x = (sx1 + sx2) // 2
                mid_y = (sy1 + sy2) // 2
                cv2.rectangle(img, (mid_x - handle_size//2, sy1 - handle_size//2), 
                            (mid_x + handle_size//2, sy1 + handle_size//2), color, -1)  # N
                cv2.rectangle(img, (mid_x - handle_size//2, sy2 - handle_size//2), 
                            (mid_x + handle_size//2, sy2 + handle_size//2), color, -1)  # S
                cv2.rectangle(img, (sx1 - handle_size//2, mid_y - handle_size//2), 
                            (sx1 + handle_size//2, mid_y + handle_size//2), color, -1)  # W
                cv2.rectangle(img, (sx2 - handle_size//2, mid_y - handle_size//2), 
                            (sx2 + handle_size//2, mid_y + handle_size//2), color, -1)  # E
        
        # Dessiner la boîte en cours de création
        if self.current_box:
            x1, y1, x2, y2 = self.current_box
            sx1, sy1 = int(x1 * scale_x), int(y1 * scale_y)
            sx2, sy2 = int(x2 * scale_x), int(y2 * scale_y)
            cv2.rectangle(img, (sx1, sy1), (sx2, sy2), (0, 255, 255), 2)
        
        # Dessiner le tracé libre
        if self.free_draw_points and len(self.free_draw_points) > 1:
            for i in range(len(self.free_draw_points) - 1):
                pt1 = (int(self.free_draw_points[i][0] * scale_x),
                       int(self.free_draw_points[i][1] * scale_y))
                pt2 = (int(self.free_draw_points[i+1][0] * scale_x),
                       int(self.free_draw_points[i+1][1] * scale_y))
                cv2.line(img, pt1, pt2, (0, 255, 255), 2)
        
        # Convertir pour tkinter
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img_pil = Image.fromarray(img_rgb)
        
        # Créer l'image PhotoImage à la taille réelle (zoomée)
        img_tk = ImageTk.PhotoImage(img_pil)
        
        # Afficher sur le canvas à la taille réelle
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=img_tk, anchor=tk.NW)
        self.canvas.image = img_tk  # Garder une référence
        
        # Configurer la zone de scroll
        self.canvas.config(scrollregion=self.canvas.bbox("all"))
    
    def run(self):
        """Lance l'application"""
        if len(self.image_files) == 0:
            return
        
        # Mettre à jour périodiquement l'affichage
        def update_loop():
            self.update_display()
            self.root.after(100, update_loop)
        
        update_loop()
        self.root.mainloop()

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Outil d\'annotation pour créer les labels YOLO')
    parser.add_argument('--images', type=str, default='data/images', 
                       help='Dossier contenant les images (défaut: data/images)')
    parser.add_argument('--labels', type=str, default='data/labels',
                       help='Dossier pour sauvegarder les labels (défaut: data/labels)')
    parser.add_argument('--dataset', type=str, default='data/dataset.yaml',
                       help='Fichier dataset.yaml (défaut: data/dataset.yaml)')
    
    args = parser.parse_args()
    
    # Créer les dossiers si nécessaire
    Path(args.images).mkdir(parents=True, exist_ok=True)
    Path(args.labels).mkdir(parents=True, exist_ok=True)
    
    tool = AnnotationTool(args.images, args.labels, args.dataset)
    tool.run()

if __name__ == "__main__":
    main()

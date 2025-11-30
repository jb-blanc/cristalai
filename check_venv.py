"""
Script pour vérifier si vous êtes dans un environnement virtuel
"""
import sys
import os
from pathlib import Path

def check_venv():
    """Vérifie si on est dans un venv et affiche les informations"""
    print("=" * 60)
    print("Vérification de l'environnement virtuel")
    print("=" * 60)
    print()
    
    # Méthode 1 : Vérifier sys.prefix
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )
    
    if in_venv:
        print("✓ Vous êtes DANS un environnement virtuel")
        print(f"  Chemin Python : {sys.executable}")
        print(f"  Prefix : {sys.prefix}")
        if hasattr(sys, 'base_prefix'):
            print(f"  Base prefix : {sys.base_prefix}")
    else:
        print("✗ Vous N'ÊTES PAS dans un environnement virtuel")
        print(f"  Chemin Python : {sys.executable}")
        print()
        print("Pour activer le venv :")
        print("  Windows : activate.bat")
        print("  Linux/Mac : source activate.sh")
    
    print()
    
    # Méthode 2 : Vérifier la variable d'environnement VIRTUAL_ENV
    venv_path = os.environ.get('VIRTUAL_ENV')
    if venv_path:
        print(f"✓ Variable VIRTUAL_ENV : {venv_path}")
        venv_dir = Path(venv_path)
        if venv_dir.exists():
            print(f"  Le dossier venv existe bien")
    else:
        print("✗ Variable VIRTUAL_ENV non définie")
    
    print()
    
    # Méthode 3 : Vérifier si le dossier venv existe localement
    local_venv = Path("venv")
    if local_venv.exists():
        print(f"✓ Dossier 'venv' trouvé dans le répertoire courant")
        if in_venv:
            print("  → Vous utilisez bien ce venv local")
        else:
            print("  → Le venv existe mais n'est pas activé")
    else:
        print("✗ Aucun dossier 'venv' trouvé localement")
        print("  → Exécutez 'setup_venv.bat' (Windows) ou 'bash setup_venv.sh' (Linux/Mac)")
    
    print()
    print("=" * 60)
    
    # Résumé
    if in_venv:
        print("✅ TOUT EST OK - Vous pouvez utiliser les scripts Python")
    else:
        print("⚠️  ATTENTION - Activez le venv avant d'utiliser les scripts")
    print("=" * 60)

if __name__ == "__main__":
    check_venv()


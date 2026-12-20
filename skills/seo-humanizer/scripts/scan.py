#!/usr/bin/env python3
"""Point d'entrée du skill : python3 scripts/scan.py FICHIER [options]
                            python3 scripts/scan.py compare AVANT APRES --keyword "mot-clé"
Aucune dépendance (Python 3.8+). Cherche le moteur dans scripts/humscan (skill installé)
ou à la racine du dépôt seo-humanizer (copie de travail)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(0, HERE)
from humscan.cli import main  # noqa: E402

sys.exit(main())

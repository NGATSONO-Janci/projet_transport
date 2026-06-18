"""
Module theme.py

Système de design centralisé pour toute l'application : palette de couleurs,
typographie (avec détection automatique des polices disponibles sur la
machine), espacements, et configuration globale des styles ttk.

Inspiré des interfaces macOS / iOS : fond gris très clair, cartes blanches,
accent bleu, typographie soignée, beaucoup d'espace blanc.

Toutes les Vues importent ce module plutôt que de définir leurs propres
couleurs, afin que l'application reste visuellement cohérente.
"""

import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk


# =============================================================================
# Palette de couleurs (inspirée de macOS Sonoma / iOS)
# =============================================================================

COULEURS = {
    "fond_app": "#F5F5F7",          # gris très clair en arrière-plan général
    "fond_sidebar": "#FBFBFD",      # barre latérale, légèrement plus claire
    "fond_carte": "#FFFFFF",        # cartes / panneaux de contenu
    "bordure": "#E5E5EA",           # bordures discrètes
    "separateur": "#EDEDF0",

    "texte_principal": "#1D1D1F",   # quasi-noir, comme sur macOS
    "texte_secondaire": "#6E6E73",  # gris moyen pour les sous-titres
    "texte_tertiaire": "#AEAEB2",   # gris clair pour les placeholders

    "accent": "#0071E3",            # bleu Apple
    "accent_survol": "#0077ED",
    "accent_actif": "#0064C9",
    "accent_clair": "#E8F1FC",      # fond très pâle pour les éléments actifs

    "succes": "#34C759",
    "succes_clair": "#E6F8EA",
    "alerte": "#FF9F0A",
    "alerte_clair": "#FFF3E0",
    "danger": "#FF3B30",
    "danger_survol": "#FF5147",
    "danger_clair": "#FFEBEA",

    "gris_clair": "#F2F2F7",
    "gris_moyen": "#D1D1D6",
}


# =============================================================================
# Espacements (échelle cohérente, en pixels)
# =============================================================================

ESPACE_XS = 4
ESPACE_S = 8
ESPACE_M = 16
ESPACE_L = 24
ESPACE_XL = 32
ESPACE_XXL = 48

RAYON_BOUTON = 10
RAYON_CARTE = 14
RAYON_BADGE = 8


# =============================================================================
# Typographie : détection des meilleures polices disponibles sur la machine
# =============================================================================

class Polices:
    """
    Conteneur statique des polices de l'application. `initialiser()` doit
    être appelé une fois qu'une fenêtre Tk existe (nécessaire pour interroger
    les polices système disponibles), puis les attributs sont utilisables
    partout sous forme de tuples (famille, taille, style).
    """

    _initialise = False

    titre_1 = None       # grand titre de page
    titre_2 = None       # titre de section
    titre_3 = None       # sous-titre de carte
    corps = None         # texte courant
    corps_gras = None
    petit = None         # légendes, texte secondaire
    petit_gras = None
    bouton = None
    chiffre_cle = None   # gros chiffres (cartes statistiques du tableau de bord)

    @classmethod
    def initialiser(cls):
        if cls._initialise:
            return

        familles_disponibles = set(tkfont.families())

        def choisir(*candidats):
            for nom in candidats:
                if nom in familles_disponibles:
                    return nom
            return "TkDefaultFont"

        # Chaîne de polices, du plus "Apple" au plus universel
        base = choisir("SF Pro Display", "Helvetica Neue", "Segoe UI", "Helvetica", "Arial")
        texte = choisir("SF Pro Text", "Helvetica Neue", "Segoe UI", "Helvetica", "Arial")

        cls.titre_1 = (base, 28, "bold")
        cls.titre_2 = (base, 18, "bold")
        cls.titre_3 = (base, 14, "bold")
        cls.corps = (texte, 12, "normal")
        cls.corps_gras = (texte, 12, "bold")
        cls.petit = (texte, 11, "normal")
        cls.petit_gras = (texte, 11, "bold")
        cls.bouton = (texte, 12, "bold")
        cls.chiffre_cle = (base, 30, "bold")

        cls._initialise = True


# =============================================================================
# Configuration globale des styles ttk (Treeview, Entry, Combobox, Scrollbar)
# =============================================================================

def appliquer_theme(root: tk.Tk) -> None:
    """
    Configure le thème visuel global de l'application. À appeler une seule
    fois, juste après la création de la fenêtre racine.
    """
    Polices.initialiser()

    root.configure(bg=COULEURS["fond_app"])

    style = ttk.Style(root)
    # Le thème 'clam' est le seul thème ttk suffisamment personnalisable pour
    # obtenir un rendu cohérent sur Windows, macOS et Linux.
    style.theme_use("clam")

    # ---------------- Treeview (tableaux) ----------------
    style.configure(
        "Treeview",
        background=COULEURS["fond_carte"],
        fieldbackground=COULEURS["fond_carte"],
        foreground=COULEURS["texte_principal"],
        font=Polices.corps,
        rowheight=34,
        borderwidth=0,
        relief="flat",
    )
    style.configure(
        "Treeview.Heading",
        background=COULEURS["gris_clair"],
        foreground=COULEURS["texte_secondaire"],
        font=Polices.petit_gras,
        relief="flat",
        borderwidth=0,
        padding=(10, 8),
    )
    style.map(
        "Treeview.Heading",
        background=[("active", COULEURS["gris_clair"])],
    )
    style.map(
        "Treeview",
        background=[("selected", COULEURS["accent_clair"])],
        foreground=[("selected", COULEURS["texte_principal"])],
    )
    style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

    # ---------------- Entry (champs de saisie) ----------------
    style.configure(
        "App.TEntry",
        foreground=COULEURS["texte_principal"],
        fieldbackground=COULEURS["fond_carte"],
        bordercolor=COULEURS["bordure"],
        lightcolor=COULEURS["fond_carte"],
        darkcolor=COULEURS["fond_carte"],
        borderwidth=1,
        relief="solid",
        padding=8,
    )
    style.map(
        "App.TEntry",
        bordercolor=[("focus", COULEURS["accent"])],
    )

    # ---------------- Combobox ----------------
    style.configure(
        "App.TCombobox",
        foreground=COULEURS["texte_principal"],
        fieldbackground=COULEURS["fond_carte"],
        background=COULEURS["fond_carte"],
        bordercolor=COULEURS["bordure"],
        arrowcolor=COULEURS["texte_secondaire"],
        borderwidth=1,
        relief="solid",
        padding=8,
    )
    style.map(
        "App.TCombobox",
        bordercolor=[("focus", COULEURS["accent"])],
        fieldbackground=[("readonly", COULEURS["fond_carte"])],
    )
    root.option_add("*TCombobox*Listbox.font", Polices.corps)
    root.option_add("*TCombobox*Listbox.selectBackground", COULEURS["accent_clair"])
    root.option_add("*TCombobox*Listbox.selectForeground", COULEURS["texte_principal"])

    # ---------------- Scrollbar ----------------
    style.configure(
        "App.Vertical.TScrollbar",
        background=COULEURS["gris_moyen"],
        troughcolor=COULEURS["fond_app"],
        bordercolor=COULEURS["fond_app"],
        arrowsize=12,
        relief="flat",
    )

    # ---------------- Notebook (si jamais utilisé) ----------------
    style.configure("TFrame", background=COULEURS["fond_app"])
    style.configure("Carte.TFrame", background=COULEURS["fond_carte"])

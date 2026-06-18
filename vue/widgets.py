"""
Module widgets.py

Widgets personnalisés réutilisables dans toute l'application. ttk ne permet
pas nativement les coins arrondis ni un contrôle fin des effets de survol :
on dessine donc certains éléments soi-même sur un Canvas, ce qui est la
technique standard pour obtenir un rendu "moderne" (iOS/macOS) en Tkinter.
"""

import tkinter as tk
from tkinter import ttk

from .theme import COULEURS, Polices, RAYON_BOUTON, RAYON_BADGE, ESPACE_S, ESPACE_M


def _points_rectangle_arrondi(x1, y1, x2, y2, rayon):
    """Calcule les points d'un polygone qui, une fois lissé (smooth=True), forme un rectangle à coins arrondis."""
    rayon = min(rayon, (x2 - x1) / 2, (y2 - y1) / 2)
    return [
        x1 + rayon, y1,
        x2 - rayon, y1,
        x2, y1,
        x2, y1 + rayon,
        x2, y2 - rayon,
        x2, y2,
        x2 - rayon, y2,
        x1 + rayon, y2,
        x1, y2,
        x1, y2 - rayon,
        x1, y1 + rayon,
        x1, y1,
    ]


class BoutonModerne(tk.Canvas):
    """
    Bouton à coins arrondis avec effet de survol, dessiné sur un Canvas.

    Variantes disponibles : "primaire" (bleu plein), "secondaire" (gris
    clair), "danger" (rouge), "fantome" (transparent, juste du texte).
    """

    _VARIANTES = {
        "primaire": {
            "fond": COULEURS["accent"],
            "fond_survol": COULEURS["accent_survol"],
            "fond_actif": COULEURS["accent_actif"],
            "texte": "#FFFFFF",
        },
        "secondaire": {
            "fond": COULEURS["gris_clair"],
            "fond_survol": COULEURS["gris_moyen"],
            "fond_actif": COULEURS["gris_moyen"],
            "texte": COULEURS["texte_principal"],
        },
        "danger": {
            "fond": COULEURS["danger"],
            "fond_survol": COULEURS["danger_survol"],
            "fond_actif": COULEURS["danger"],
            "texte": "#FFFFFF",
        },
        "fantome": {
            "fond": COULEURS["fond_app"],
            "fond_survol": COULEURS["gris_clair"],
            "fond_actif": COULEURS["gris_moyen"],
            "texte": COULEURS["accent"],
        },
    }

    def __init__(self, parent, texte: str, commande=None, variante: str = "primaire",
                 largeur: int = 150, hauteur: int = 38, rayon: int = RAYON_BOUTON, **kwargs):
        bg_parent = kwargs.pop("bg_parent", None) or self._deviner_bg(parent)
        super().__init__(parent, width=largeur, height=hauteur, bg=bg_parent,
                          highlightthickness=0, **kwargs)

        self._commande = commande
        self._couleurs = self._VARIANTES.get(variante, self._VARIANTES["primaire"])
        self._largeur = largeur
        self._hauteur = hauteur
        self._rayon = rayon
        self._actif = True
        self._texte_str = texte

        self._dessiner("fond")

        self.bind("<Enter>", self._survol)
        self.bind("<Leave>", self._sortie)
        self.bind("<ButtonPress-1>", self._appui)
        self.bind("<ButtonRelease-1>", self._relache)

    @staticmethod
    def _deviner_bg(parent) -> str:
        try:
            return parent["bg"]
        except (KeyError, tk.TclError):
            return COULEURS["fond_app"]

    def _dessiner(self, etat_couleur: str):
        self.delete("all")
        couleur = self._couleurs[etat_couleur] if self._actif else COULEURS["gris_moyen"]
        couleur_texte = self._couleurs["texte"] if self._actif else COULEURS["texte_tertiaire"]

        points = _points_rectangle_arrondi(1, 1, self._largeur - 1, self._hauteur - 1, self._rayon)
        self.create_polygon(points, smooth=True, fill=couleur, outline=couleur)
        self.create_text(
            self._largeur / 2, self._hauteur / 2,
            text=self._texte_str, fill=couleur_texte, font=Polices.bouton,
        )

    def _survol(self, _event):
        if self._actif:
            self._dessiner("fond_survol")
            self.configure(cursor="hand2")

    def _sortie(self, _event):
        if self._actif:
            self._dessiner("fond")

    def _appui(self, _event):
        if self._actif:
            self._dessiner("fond_actif")

    def _relache(self, event):
        if not self._actif:
            return
        self._dessiner("fond_survol")
        # Ne déclenche la commande que si le relâchement a lieu toujours sur le bouton
        if 0 <= event.x <= self._largeur and 0 <= event.y <= self._hauteur and self._commande:
            self._commande()

    def definir_actif(self, actif: bool):
        """Active ou désactive le bouton (grisé, non cliquable, sans effet de survol)."""
        self._actif = actif
        self.configure(cursor="arrow" if not actif else "")
        self._dessiner("fond")

    def definir_texte(self, texte: str):
        self._texte_str = texte
        self._dessiner("fond")


class Badge(tk.Canvas):
    """Petite pastille arrondie colorée pour afficher un statut (ex: 'disponible', 'en trajet')."""

    _STYLES = {
        "succes": (COULEURS["succes_clair"], COULEURS["succes"]),
        "alerte": (COULEURS["alerte_clair"], COULEURS["alerte"]),
        "danger": (COULEURS["danger_clair"], COULEURS["danger"]),
        "neutre": (COULEURS["gris_clair"], COULEURS["texte_secondaire"]),
    }

    def __init__(self, parent, texte: str, style: str = "neutre", **kwargs):
        bg_parent = kwargs.pop("bg_parent", None)
        try:
            bg_parent = bg_parent or parent["bg"]
        except (KeyError, tk.TclError):
            bg_parent = COULEURS["fond_carte"]

        fond, couleur_texte = self._STYLES.get(style, self._STYLES["neutre"])

        # Dimensionne le badge en fonction du texte (police "petit_gras")
        police = Polices.petit_gras
        largeur = max(70, len(texte) * 7 + 24)
        hauteur = 24

        super().__init__(parent, width=largeur, height=hauteur, bg=bg_parent,
                          highlightthickness=0, **kwargs)

        points = _points_rectangle_arrondi(0, 0, largeur, hauteur, RAYON_BADGE + 2)
        self.create_polygon(points, smooth=True, fill=fond, outline=fond)
        self.create_text(largeur / 2, hauteur / 2, text=texte, fill=couleur_texte, font=police)


class Carte(tk.Frame):
    """Panneau blanc avec une fine bordure, utilisé pour regrouper visuellement du contenu."""

    def __init__(self, parent, **kwargs):
        padding = kwargs.pop("padding", ESPACE_M)
        super().__init__(
            parent,
            bg=COULEURS["fond_carte"],
            highlightbackground=COULEURS["bordure"],
            highlightcolor=COULEURS["bordure"],
            highlightthickness=1,
            **kwargs,
        )
        self._conteneur = tk.Frame(self, bg=COULEURS["fond_carte"])
        self._conteneur.pack(fill="both", expand=True, padx=padding, pady=padding)

    @property
    def contenu(self) -> tk.Frame:
        """Frame interne dans lequel placer le contenu réel de la carte (respecte le padding)."""
        return self._conteneur


class CarteStatistique(tk.Frame):
    """Petite carte de tableau de bord affichant un chiffre clé avec un libellé."""

    def __init__(self, parent, libelle: str, valeur: str, couleur_accent: str = None, **kwargs):
        super().__init__(
            parent,
            bg=COULEURS["fond_carte"],
            highlightbackground=COULEURS["bordure"],
            highlightthickness=1,
            **kwargs,
        )
        couleur_accent = couleur_accent or COULEURS["accent"]

        interieur = tk.Frame(self, bg=COULEURS["fond_carte"])
        interieur.pack(fill="both", expand=True, padx=ESPACE_M, pady=ESPACE_M)

        tk.Label(
            interieur, text=valeur, font=Polices.chiffre_cle,
            bg=COULEURS["fond_carte"], fg=couleur_accent,
        ).pack(anchor="w")

        tk.Label(
            interieur, text=libelle, font=Polices.petit,
            bg=COULEURS["fond_carte"], fg=COULEURS["texte_secondaire"],
        ).pack(anchor="w", pady=(ESPACE_S // 2, 0))


class ChampSaisie(tk.Frame):
    """
    Champ de formulaire complet : libellé au-dessus + champ de saisie (Entry
    ou Combobox) en dessous, avec un style cohérent sur toute l'application.
    """

    def __init__(self, parent, libelle: str, valeurs: list = None,
                 valeur_initiale: str = "", lecture_seule: bool = False, **kwargs):
        super().__init__(parent, bg=COULEURS["fond_carte"], **kwargs)

        tk.Label(
            self, text=libelle, font=Polices.petit_gras,
            bg=COULEURS["fond_carte"], fg=COULEURS["texte_secondaire"],
        ).pack(anchor="w", pady=(0, ESPACE_S // 2))

        self._variable = tk.StringVar(value=valeur_initiale)

        if valeurs is not None:
            self._champ = ttk.Combobox(
                self, textvariable=self._variable, values=valeurs,
                style="App.TCombobox", state="readonly" if lecture_seule else "normal",
                font=Polices.corps,
            )
        else:
            self._champ = ttk.Entry(self, textvariable=self._variable, style="App.TEntry", font=Polices.corps)

        self._champ.pack(fill="x")

    @property
    def valeur(self) -> str:
        return self._variable.get()

    @valeur.setter
    def valeur(self, texte: str):
        self._variable.set(texte)

    def focus(self):
        self._champ.focus_set()


def separateur_horizontal(parent, **kwargs) -> tk.Frame:
    """Une simple ligne fine horizontale, utilisée pour séparer des sections."""
    couleur = kwargs.pop("bg", COULEURS["separateur"])
    hauteur = kwargs.pop("height", 1)
    return tk.Frame(parent, bg=couleur, height=hauteur, **kwargs)

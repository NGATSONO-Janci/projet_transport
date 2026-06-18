"""
Module vue_principale.py

Fenêtre racine de l'application. Implémente le layout général :
- Barre latérale (sidebar) à gauche avec la navigation
- Zone de contenu à droite où chaque écran est chargé dynamiquement
- Barre de titre personnalisée en haut

La Vue principale ne connaît que le ControleurApplication : elle lui demande
les données et lui passe les actions utilisateur.
"""

import tkinter as tk
from tkinter import messagebox

from .theme import COULEURS, Polices, appliquer_theme, ESPACE_M, ESPACE_L, ESPACE_S
from .widgets import BoutonModerne, separateur_horizontal


class VuePrincipale(tk.Tk):
    """Fenêtre racine de l'application — point d'entrée de toute la Vue."""

    LARGEUR = 1200
    HAUTEUR = 750

    def __init__(self, controleur):
        super().__init__()
        self._ctrl = controleur

        # ── Fenêtre ────────────────────────────────────────────────
        self.title("Transport Express CG")
        self.geometry(f"{self.LARGEUR}x{self.HAUTEUR}")
        self.minsize(1000, 650)
        self.configure(bg=COULEURS["fond_app"])

        appliquer_theme(self)

        # Centrage au démarrage
        self.update_idletasks()
        x = (self.winfo_screenwidth() - self.LARGEUR) // 2
        y = (self.winfo_screenheight() - self.HAUTEUR) // 2
        self.geometry(f"{self.LARGEUR}x{self.HAUTEUR}+{x}+{y}")

        self._construire_layout()
        self._naviguer("tableau_de_bord")

    # ──────────────────────────────────────────────────────────────
    # Layout principal
    # ──────────────────────────────────────────────────────────────

    def _construire_layout(self):
        # Conteneur global
        conteneur = tk.Frame(self, bg=COULEURS["fond_app"])
        conteneur.pack(fill="both", expand=True)

        # Sidebar à gauche
        self._sidebar = tk.Frame(conteneur, bg=COULEURS["fond_sidebar"],
                                  width=220, highlightbackground=COULEURS["bordure"],
                                  highlightthickness=1)
        self._sidebar.pack(side="left", fill="y")
        self._sidebar.pack_propagate(False)
        self._construire_sidebar()

        # Zone de contenu à droite
        self._zone_contenu = tk.Frame(conteneur, bg=COULEURS["fond_app"])
        self._zone_contenu.pack(side="left", fill="both", expand=True)

        self._ecran_actif = None

    def _construire_sidebar(self):
        # ── Logo / Titre compagnie ──────────────────────────────
        entete = tk.Frame(self._sidebar, bg=COULEURS["fond_sidebar"])
        entete.pack(fill="x", padx=ESPACE_M, pady=(ESPACE_L, ESPACE_M))

        tk.Label(entete, text="🚌", font=("", 28), bg=COULEURS["fond_sidebar"]).pack(anchor="w")
        tk.Label(entete, text=self._ctrl.compagnie.nom,
                  font=Polices.titre_3, bg=COULEURS["fond_sidebar"],
                  fg=COULEURS["texte_principal"], wraplength=180, justify="left").pack(anchor="w", pady=(4, 0))

        separateur_horizontal(self._sidebar, bg=COULEURS["bordure"]).pack(fill="x", pady=ESPACE_M)

        # ── Éléments de navigation ─────────────────────────────
        self._boutons_nav = {}
        menus = [
            ("tableau_de_bord", "🏠", "Tableau de bord"),
            ("vehicules",       "🚗", "Véhicules"),
            ("chauffeurs",      "👤", "Chauffeurs"),
            ("trajets",         "🗺️",  "Trajets"),
            ("billets",         "🎫", "Billets"),
            ("factures",        "💰", "Facturation"),
        ]
        for cle, icone, libelle in menus:
            btn = self._creer_element_nav(cle, icone, libelle)
            self._boutons_nav[cle] = btn

        # ── Pied de sidebar ────────────────────────────────────
        pied = tk.Frame(self._sidebar, bg=COULEURS["fond_sidebar"])
        pied.pack(side="bottom", fill="x", padx=ESPACE_M, pady=ESPACE_M)
        separateur_horizontal(pied, bg=COULEURS["bordure"]).pack(fill="x", pady=(0, ESPACE_M))
        tk.Label(pied, text="v1.0.0 — Système de transport",
                  font=Polices.petit, fg=COULEURS["texte_tertiaire"],
                  bg=COULEURS["fond_sidebar"], wraplength=180).pack(anchor="w")

    def _creer_element_nav(self, cle, icone, libelle):
        frame = tk.Frame(self._sidebar, bg=COULEURS["fond_sidebar"], cursor="hand2")
        frame.pack(fill="x", padx=ESPACE_S, pady=1)

        indicateur = tk.Frame(frame, width=3, bg=COULEURS["fond_sidebar"])
        indicateur.pack(side="left", fill="y")

        icone_lbl = tk.Label(frame, text=icone, font=("", 15),
                              bg=COULEURS["fond_sidebar"], width=2)
        icone_lbl.pack(side="left", padx=(ESPACE_S, 4), pady=10)

        texte_lbl = tk.Label(frame, text=libelle, font=Polices.corps,
                              bg=COULEURS["fond_sidebar"], fg=COULEURS["texte_principal"],
                              anchor="w")
        texte_lbl.pack(side="left", fill="x", expand=True)

        # Hover
        def entree(_e):
            if self._ecran_courant != cle:
                frame.config(bg=COULEURS["gris_clair"])
                for w in (icone_lbl, texte_lbl):
                    w.config(bg=COULEURS["gris_clair"])
                indicateur.config(bg=COULEURS["gris_clair"])

        def sortie(_e):
            if self._ecran_courant != cle:
                frame.config(bg=COULEURS["fond_sidebar"])
                for w in (icone_lbl, texte_lbl):
                    w.config(bg=COULEURS["fond_sidebar"])
                indicateur.config(bg=COULEURS["fond_sidebar"])

        def clic(_e):
            self._naviguer(cle)

        for widget in (frame, icone_lbl, texte_lbl):
            widget.bind("<Enter>", entree)
            widget.bind("<Leave>", sortie)
            widget.bind("<Button-1>", clic)

        return {"frame": frame, "icone": icone_lbl, "texte": texte_lbl, "indicateur": indicateur}

    # ──────────────────────────────────────────────────────────────
    # Navigation entre écrans
    # ──────────────────────────────────────────────────────────────

    _ecran_courant = None

    def _naviguer(self, cle: str):
        # Détruire l'écran précédent
        if self._ecran_actif is not None:
            self._ecran_actif.destroy()

        # Mettre à jour l'apparence de la sidebar
        if self._ecran_courant and self._ecran_courant in self._boutons_nav:
            self._desactiver_nav(self._ecran_courant)
        self._ecran_courant = cle
        if cle in self._boutons_nav:
            self._activer_nav(cle)

        # Charger le bon écran (import tardif pour éviter les dépendances circulaires)
        ecran = self._creer_ecran(cle)
        ecran.pack(fill="both", expand=True)
        self._ecran_actif = ecran

    def _creer_ecran(self, cle: str) -> tk.Frame:
        from .vue_tableau_de_bord import VueTableauDeBord
        from .vue_vehicules import VueVehicules
        from .vue_chauffeurs import VueChauffeurs
        from .vue_trajets import VueTrajets
        from .vue_billets import VueBillets
        from .vue_factures import VueFactures

        ecrans = {
            "tableau_de_bord": VueTableauDeBord,
            "vehicules": VueVehicules,
            "chauffeurs": VueChauffeurs,
            "trajets": VueTrajets,
            "billets": VueBillets,
            "factures": VueFactures,
        }
        classe = ecrans.get(cle)
        return classe(self._zone_contenu, self._ctrl)

    def _activer_nav(self, cle: str):
        elems = self._boutons_nav[cle]
        elems["frame"].config(bg=COULEURS["accent_clair"])
        elems["icone"].config(bg=COULEURS["accent_clair"])
        elems["texte"].config(bg=COULEURS["accent_clair"], fg=COULEURS["accent"],
                               font=Polices.corps_gras)
        elems["indicateur"].config(bg=COULEURS["accent"])

    def _desactiver_nav(self, cle: str):
        elems = self._boutons_nav[cle]
        elems["frame"].config(bg=COULEURS["fond_sidebar"])
        elems["icone"].config(bg=COULEURS["fond_sidebar"])
        elems["texte"].config(bg=COULEURS["fond_sidebar"], fg=COULEURS["texte_principal"],
                               font=Polices.corps)
        elems["indicateur"].config(bg=COULEURS["fond_sidebar"])

    # ──────────────────────────────────────────────────────────────
    # Helpers partagés par les écrans enfants
    # ──────────────────────────────────────────────────────────────

    def afficher_succes(self, message: str):
        messagebox.showinfo("Succès", message, parent=self)

    def afficher_erreur(self, message: str):
        messagebox.showerror("Erreur", message, parent=self)

    def confirmer(self, message: str) -> bool:
        return messagebox.askyesno("Confirmation", message, parent=self)

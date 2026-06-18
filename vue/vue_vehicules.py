"""
Module vue_vehicules.py

Écran de gestion de la flotte de véhicules :
- Tableau (Treeview) de tous les véhicules avec leur état
- Panneau latéral droit pour ajouter un nouveau véhicule
- Boutons d'action : supprimer, mettre en maintenance, remettre en service
"""

import tkinter as tk
from tkinter import ttk, messagebox

from .theme import COULEURS, Polices, ESPACE_M, ESPACE_L, ESPACE_S, ESPACE_XL
from .widgets import BoutonModerne, Badge, Carte, ChampSaisie, separateur_horizontal


class VueVehicules(tk.Frame):
    """Écran de gestion des véhicules."""

    COLONNES = ("type", "immatriculation", "marque", "modele", "capacite", "vitesse", "etat")
    TITRES = ("Type", "Immatriculation", "Marque", "Modèle", "Capacité", "Vit. max", "État")
    LARGEURS = (90, 130, 110, 110, 80, 80, 110)

    def __init__(self, parent, controleur):
        super().__init__(parent, bg=COULEURS["fond_app"])
        self._ctrl = controleur
        self._construire()
        self._rafraichir_tableau()

    # ──────────────────────────────────────────────────────────────
    # Construction du layout
    # ──────────────────────────────────────────────────────────────

    def _construire(self):
        # ── En-tête de page ────────────────────────────────────
        entete = tk.Frame(self, bg=COULEURS["fond_app"])
        entete.pack(fill="x", padx=ESPACE_XL, pady=(ESPACE_XL, ESPACE_M))

        tk.Label(entete, text="Gestion des véhicules", font=Polices.titre_1,
                  bg=COULEURS["fond_app"], fg=COULEURS["texte_principal"]).pack(side="left")

        BoutonModerne(entete, "＋  Ajouter un véhicule",
                       commande=self._afficher_formulaire,
                       largeur=200, hauteur=38,
                       bg_parent=COULEURS["fond_app"]).pack(side="right")

        separateur_horizontal(self).pack(fill="x", padx=ESPACE_XL, pady=(0, ESPACE_L))

        # ── Barre de boutons d'action ──────────────────────────
        barre = tk.Frame(self, bg=COULEURS["fond_app"])
        barre.pack(fill="x", padx=ESPACE_XL, pady=(0, ESPACE_M))

        self._btn_maintenance = BoutonModerne(
            barre, "🔧  Maintenance", commande=self._mettre_maintenance,
            variante="secondaire", largeur=160, hauteur=34, bg_parent=COULEURS["fond_app"])
        self._btn_maintenance.pack(side="left", padx=(0, ESPACE_S))

        self._btn_service = BoutonModerne(
            barre, "✓  Remettre en service", commande=self._remettre_service,
            variante="secondaire", largeur=190, hauteur=34, bg_parent=COULEURS["fond_app"])
        self._btn_service.pack(side="left", padx=(0, ESPACE_S))

        self._btn_supprimer = BoutonModerne(
            barre, "🗑  Supprimer", commande=self._supprimer,
            variante="danger", largeur=140, hauteur=34, bg_parent=COULEURS["fond_app"])
        self._btn_supprimer.pack(side="left")

        # ── Tableau ────────────────────────────────────────────
        zone_tableau = tk.Frame(self, bg=COULEURS["fond_app"])
        zone_tableau.pack(fill="both", expand=True, padx=ESPACE_XL, pady=(0, ESPACE_XL))

        carte = Carte(zone_tableau, padding=0)
        carte.pack(fill="both", expand=True)

        self._tableau = ttk.Treeview(
            carte.contenu, columns=self.COLONNES, show="headings",
            selectmode="browse", style="Treeview",
        )
        for col, titre, largeur in zip(self.COLONNES, self.TITRES, self.LARGEURS):
            self._tableau.heading(col, text=titre)
            self._tableau.column(col, width=largeur, anchor="center", minwidth=60)
        self._tableau.column("marque", anchor="w")
        self._tableau.column("modele", anchor="w")

        scrollbar = ttk.Scrollbar(carte.contenu, orient="vertical",
                                   command=self._tableau.yview, style="App.Vertical.TScrollbar")
        self._tableau.configure(yscrollcommand=scrollbar.set)

        self._tableau.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # ── Panneau formulaire (initialement caché) ─────────────
        self._panneau = None

    # ──────────────────────────────────────────────────────────────
    # Formulaire d'ajout
    # ──────────────────────────────────────────────────────────────

    def _afficher_formulaire(self):
        if self._panneau is not None:
            return
        self._panneau = _PanneauAjoutVehicule(self, self._ctrl, self._on_vehicule_ajoute)
        self._panneau.place(relx=1.0, rely=0, anchor="ne", relheight=1.0, width=340)

    def _on_vehicule_ajoute(self):
        self._fermer_panneau()
        self._rafraichir_tableau()

    def _fermer_panneau(self):
        if self._panneau is not None:
            self._panneau.destroy()
            self._panneau = None

    # ──────────────────────────────────────────────────────────────
    # Actions sur la sélection
    # ──────────────────────────────────────────────────────────────

    def _immat_selectionnee(self):
        selection = self._tableau.selection()
        if not selection:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner un véhicule.", parent=self)
            return None
        return self._tableau.item(selection[0])["values"][1]  # immatriculation

    def _supprimer(self):
        immat = self._immat_selectionnee()
        if not immat:
            return
        if not messagebox.askyesno("Confirmation", f"Supprimer le véhicule {immat} ?", parent=self):
            return
        res = self._ctrl.vehicules.supprimer_vehicule(str(immat))
        if res:
            self._rafraichir_tableau()
        else:
            messagebox.showerror("Erreur", res.message, parent=self)

    def _mettre_maintenance(self):
        immat = self._immat_selectionnee()
        if not immat:
            return
        res = self._ctrl.vehicules.mettre_en_maintenance(str(immat))
        if res:
            self._rafraichir_tableau()
        else:
            messagebox.showerror("Erreur", res.message, parent=self)

    def _remettre_service(self):
        immat = self._immat_selectionnee()
        if not immat:
            return
        res = self._ctrl.vehicules.remettre_en_service(str(immat))
        if res:
            self._rafraichir_tableau()
        else:
            messagebox.showerror("Erreur", res.message, parent=self)

    # ──────────────────────────────────────────────────────────────
    # Rafraîchissement du tableau
    # ──────────────────────────────────────────────────────────────

    def _rafraichir_tableau(self):
        self._tableau.delete(*self._tableau.get_children())
        icones = {"Bus": "🚌", "Voiture": "🚗", "Moto": "🏍️", "Camion": "🚛"}

        for v in self._ctrl.vehicules.liste_vehicules():
            icone = icones.get(v.type_vehicule(), "")
            self._tableau.insert("", "end", values=(
                f"{icone} {v.type_vehicule()}",
                v.immatriculation,
                v.marque,
                v.modele,
                v.capacite,
                f"{v.vitesse_max} km/h",
                v.etat.capitalize(),
            ))


# ──────────────────────────────────────────────────────────────────
# Panneau latéral coulissant : formulaire d'ajout
# ──────────────────────────────────────────────────────────────────

class _PanneauAjoutVehicule(tk.Frame):
    """Panneau latéral droit pour saisir et valider un nouveau véhicule."""

    def __init__(self, parent, controleur, callback_succes):
        super().__init__(parent, bg=COULEURS["fond_carte"],
                          highlightbackground=COULEURS["bordure"], highlightthickness=1)
        self._ctrl = controleur
        self._callback = callback_succes
        self._construire()

    def _construire(self):
        # En-tête du panneau
        entete = tk.Frame(self, bg=COULEURS["fond_carte"])
        entete.pack(fill="x", padx=ESPACE_M, pady=(ESPACE_L, ESPACE_M))

        tk.Label(entete, text="Nouveau véhicule", font=Polices.titre_2,
                  bg=COULEURS["fond_carte"], fg=COULEURS["texte_principal"]).pack(side="left")

        BoutonModerne(entete, "✕", commande=self.destroy,
                       variante="fantome", largeur=32, hauteur=32,
                       bg_parent=COULEURS["fond_carte"]).pack(side="right")

        separateur_horizontal(self, bg=COULEURS["separateur"]).pack(fill="x")

        # Corps scrollable du formulaire
        corps = tk.Frame(self, bg=COULEURS["fond_carte"])
        corps.pack(fill="both", expand=True, padx=ESPACE_M, pady=ESPACE_M)

        types = self._ctrl.vehicules.types_disponibles()
        self._champ_type = ChampSaisie(corps, "Type de véhicule", valeurs=types,
                                        valeur_initiale=types[0])
        self._champ_type.pack(fill="x", pady=(0, ESPACE_M))

        self._champ_immat = ChampSaisie(corps, "Immatriculation")
        self._champ_immat.pack(fill="x", pady=(0, ESPACE_M))

        self._champ_marque = ChampSaisie(corps, "Marque")
        self._champ_marque.pack(fill="x", pady=(0, ESPACE_M))

        self._champ_modele = ChampSaisie(corps, "Modèle")
        self._champ_modele.pack(fill="x", pady=(0, ESPACE_M))

        self._champ_vitesse = ChampSaisie(corps, "Vitesse max (km/h)")
        self._champ_vitesse.pack(fill="x", pady=(0, ESPACE_M))

        self._champ_capacite = ChampSaisie(corps, "Capacité (passagers/tonnes)")
        self._champ_capacite.pack(fill="x", pady=(0, ESPACE_M))

        self._label_erreur = tk.Label(corps, text="", font=Polices.petit,
                                       bg=COULEURS["fond_carte"], fg=COULEURS["danger"],
                                       wraplength=290, justify="left")
        self._label_erreur.pack(fill="x", pady=(0, ESPACE_M))

        # Pied du panneau
        pied = tk.Frame(self, bg=COULEURS["fond_carte"])
        pied.pack(fill="x", side="bottom", padx=ESPACE_M, pady=ESPACE_M)
        separateur_horizontal(pied, bg=COULEURS["separateur"]).pack(fill="x", pady=(0, ESPACE_M))

        BoutonModerne(pied, "Enregistrer le véhicule", commande=self._valider,
                       largeur=300, hauteur=40, bg_parent=COULEURS["fond_carte"]).pack()

    def _valider(self):
        self._label_erreur.config(text="")
        res = self._ctrl.vehicules.ajouter_vehicule(
            self._champ_type.valeur,
            self._champ_immat.valeur,
            self._champ_marque.valeur,
            self._champ_modele.valeur,
            self._champ_vitesse.valeur,
            self._champ_capacite.valeur,
        )
        if res:
            self._callback()
        else:
            self._label_erreur.config(text=f"⚠ {res.message}")

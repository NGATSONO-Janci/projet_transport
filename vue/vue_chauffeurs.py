"""
Module vue_chauffeurs.py — Écran de gestion des chauffeurs.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from .theme import COULEURS, Polices, ESPACE_M, ESPACE_L, ESPACE_S, ESPACE_XL
from .widgets import BoutonModerne, Badge, Carte, ChampSaisie, separateur_horizontal


class VueChauffeurs(tk.Frame):

    COLONNES = ("nom", "permis_num", "type_permis", "vehicule_autorise", "disponibilite")
    TITRES   = ("Nom", "N° Permis", "Type", "Véhicule autorisé", "Disponibilité")
    LARGEURS = (180, 130, 80, 160, 120)

    def __init__(self, parent, controleur):
        super().__init__(parent, bg=COULEURS["fond_app"])
        self._ctrl = controleur
        self._construire()
        self._rafraichir()

    def _construire(self):
        # En-tête
        entete = tk.Frame(self, bg=COULEURS["fond_app"])
        entete.pack(fill="x", padx=ESPACE_XL, pady=(ESPACE_XL, ESPACE_M))
        tk.Label(entete, text="Gestion des chauffeurs", font=Polices.titre_1,
                  bg=COULEURS["fond_app"], fg=COULEURS["texte_principal"]).pack(side="left")
        BoutonModerne(entete, "＋  Ajouter un chauffeur", commande=self._ouvrir_formulaire,
                       largeur=210, hauteur=38, bg_parent=COULEURS["fond_app"]).pack(side="right")

        separateur_horizontal(self).pack(fill="x", padx=ESPACE_XL, pady=(0, ESPACE_L))

        # Bouton supprimer
        barre = tk.Frame(self, bg=COULEURS["fond_app"])
        barre.pack(fill="x", padx=ESPACE_XL, pady=(0, ESPACE_M))
        BoutonModerne(barre, "🗑  Supprimer", commande=self._supprimer,
                       variante="danger", largeur=140, hauteur=34,
                       bg_parent=COULEURS["fond_app"]).pack(side="left")

        # Tableau
        zone = tk.Frame(self, bg=COULEURS["fond_app"])
        zone.pack(fill="both", expand=True, padx=ESPACE_XL, pady=(0, ESPACE_XL))

        carte = Carte(zone, padding=0)
        carte.pack(fill="both", expand=True)

        self._tableau = ttk.Treeview(carte.contenu, columns=self.COLONNES,
                                      show="headings", selectmode="browse")
        for col, titre, larg in zip(self.COLONNES, self.TITRES, self.LARGEURS):
            self._tableau.heading(col, text=titre)
            self._tableau.column(col, width=larg, anchor="center", minwidth=60)
        self._tableau.column("nom", anchor="w")

        sb = ttk.Scrollbar(carte.contenu, orient="vertical", command=self._tableau.yview,
                            style="App.Vertical.TScrollbar")
        self._tableau.configure(yscrollcommand=sb.set)
        self._tableau.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._panneau = None

    def _rafraichir(self):
        self._tableau.delete(*self._tableau.get_children())
        vehicule_par_permis = {
            "A": "Moto", "B": "Voiture", "C": "Camion", "D": "Bus"
        }
        for c in self._ctrl.chauffeurs.liste_chauffeurs():
            self._tableau.insert("", "end", values=(
                c.nom, c.numero_permis, c.type_permis,
                vehicule_par_permis.get(c.type_permis, "—"),
                "✓  Disponible" if c.disponible else "✗  Occupé",
            ))

    def _ouvrir_formulaire(self):
        if self._panneau is not None:
            return
        self._panneau = _PanneauAjoutChauffeur(self, self._ctrl, self._on_ajout)
        self._panneau.place(relx=1.0, rely=0, anchor="ne", relheight=1.0, width=320)

    def _on_ajout(self):
        if self._panneau:
            self._panneau.destroy()
            self._panneau = None
        self._rafraichir()

    def _permis_selectionne(self):
        sel = self._tableau.selection()
        if not sel:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner un chauffeur.", parent=self)
            return None
        return self._tableau.item(sel[0])["values"][1]

    def _supprimer(self):
        permis = self._permis_selectionne()
        if not permis:
            return
        if not messagebox.askyesno("Confirmation", f"Supprimer le chauffeur (permis {permis}) ?", parent=self):
            return
        res = self._ctrl.chauffeurs.supprimer_chauffeur(str(permis))
        if res:
            self._rafraichir()
        else:
            messagebox.showerror("Erreur", res.message, parent=self)


class _PanneauAjoutChauffeur(tk.Frame):

    def __init__(self, parent, controleur, callback):
        super().__init__(parent, bg=COULEURS["fond_carte"],
                          highlightbackground=COULEURS["bordure"], highlightthickness=1)
        self._ctrl = controleur
        self._callback = callback
        self._construire()

    def _construire(self):
        entete = tk.Frame(self, bg=COULEURS["fond_carte"])
        entete.pack(fill="x", padx=ESPACE_M, pady=(ESPACE_L, ESPACE_M))
        tk.Label(entete, text="Nouveau chauffeur", font=Polices.titre_2,
                  bg=COULEURS["fond_carte"], fg=COULEURS["texte_principal"]).pack(side="left")
        BoutonModerne(entete, "✕", commande=self.destroy,
                       variante="fantome", largeur=32, hauteur=32,
                       bg_parent=COULEURS["fond_carte"]).pack(side="right")

        separateur_horizontal(self, bg=COULEURS["separateur"]).pack(fill="x")

        corps = tk.Frame(self, bg=COULEURS["fond_carte"])
        corps.pack(fill="both", expand=True, padx=ESPACE_M, pady=ESPACE_M)

        self._nom = ChampSaisie(corps, "Nom complet")
        self._nom.pack(fill="x", pady=(0, ESPACE_M))

        self._permis_num = ChampSaisie(corps, "Numéro de permis")
        self._permis_num.pack(fill="x", pady=(0, ESPACE_M))

        permis_valides = self._ctrl.chauffeurs.permis_valides()
        self._type_permis = ChampSaisie(corps, "Type de permis",
                                         valeurs=permis_valides,
                                         valeur_initiale=permis_valides[0])
        self._type_permis.pack(fill="x", pady=(0, ESPACE_M))

        # Légende des types de permis
        legende = tk.Frame(corps, bg=COULEURS["fond_carte"])
        legende.pack(fill="x", pady=(0, ESPACE_M))
        for code, veh in [("A", "Moto"), ("B", "Voiture"), ("C", "Camion"), ("D", "Bus")]:
            tk.Label(legende, text=f"Permis {code} → {veh}",
                      font=Polices.petit, bg=COULEURS["fond_carte"],
                      fg=COULEURS["texte_secondaire"]).pack(anchor="w")

        self._erreur = tk.Label(corps, text="", font=Polices.petit, bg=COULEURS["fond_carte"],
                                 fg=COULEURS["danger"], wraplength=280, justify="left")
        self._erreur.pack(fill="x")

        pied = tk.Frame(self, bg=COULEURS["fond_carte"])
        pied.pack(fill="x", side="bottom", padx=ESPACE_M, pady=ESPACE_M)
        separateur_horizontal(pied, bg=COULEURS["separateur"]).pack(fill="x", pady=(0, ESPACE_M))
        BoutonModerne(pied, "Enregistrer le chauffeur", commande=self._valider,
                       largeur=280, hauteur=40, bg_parent=COULEURS["fond_carte"]).pack()

    def _valider(self):
        self._erreur.config(text="")
        res = self._ctrl.chauffeurs.ajouter_chauffeur(
            self._nom.valeur, self._permis_num.valeur, self._type_permis.valeur
        )
        if res:
            self._callback()
        else:
            self._erreur.config(text=f"⚠ {res.message}")

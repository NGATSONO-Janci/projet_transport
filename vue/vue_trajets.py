"""
Module vue_trajets.py — Écran de création et suivi des trajets.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from .theme import COULEURS, Polices, ESPACE_M, ESPACE_L, ESPACE_S, ESPACE_XL
from .widgets import BoutonModerne, Badge, Carte, ChampSaisie, separateur_horizontal


class VueTrajets(tk.Frame):

    COLONNES = ("id", "depart", "arrivee", "distance", "vehicule", "chauffeur", "date", "statut")
    TITRES   = ("#", "Départ", "Arrivée", "Distance", "Véhicule", "Chauffeur", "Date", "Statut")
    LARGEURS = (40, 130, 130, 80, 140, 140, 100, 100)

    def __init__(self, parent, controleur):
        super().__init__(parent, bg=COULEURS["fond_app"])
        self._ctrl = controleur
        self._construire()
        self._rafraichir()

    def _construire(self):
        entete = tk.Frame(self, bg=COULEURS["fond_app"])
        entete.pack(fill="x", padx=ESPACE_XL, pady=(ESPACE_XL, ESPACE_M))
        tk.Label(entete, text="Gestion des trajets", font=Polices.titre_1,
                  bg=COULEURS["fond_app"], fg=COULEURS["texte_principal"]).pack(side="left")
        BoutonModerne(entete, "＋  Nouveau trajet", commande=self._ouvrir_formulaire,
                       largeur=190, hauteur=38, bg_parent=COULEURS["fond_app"]).pack(side="right")

        separateur_horizontal(self).pack(fill="x", padx=ESPACE_XL, pady=(0, ESPACE_L))

        barre = tk.Frame(self, bg=COULEURS["fond_app"])
        barre.pack(fill="x", padx=ESPACE_XL, pady=(0, ESPACE_M))
        BoutonModerne(barre, "✓  Clôturer le trajet", commande=self._cloturer,
                       variante="secondaire", largeur=180, hauteur=34,
                       bg_parent=COULEURS["fond_app"]).pack(side="left")

        zone = tk.Frame(self, bg=COULEURS["fond_app"])
        zone.pack(fill="both", expand=True, padx=ESPACE_XL, pady=(0, ESPACE_XL))

        carte = Carte(zone, padding=0)
        carte.pack(fill="both", expand=True)

        self._tableau = ttk.Treeview(carte.contenu, columns=self.COLONNES,
                                      show="headings", selectmode="browse")
        for col, titre, larg in zip(self.COLONNES, self.TITRES, self.LARGEURS):
            self._tableau.heading(col, text=titre)
            self._tableau.column(col, width=larg, anchor="center", minwidth=50)
        self._tableau.column("depart", anchor="w")
        self._tableau.column("arrivee", anchor="w")
        self._tableau.column("vehicule", anchor="w")
        self._tableau.column("chauffeur", anchor="w")

        sb = ttk.Scrollbar(carte.contenu, orient="vertical", command=self._tableau.yview,
                            style="App.Vertical.TScrollbar")
        self._tableau.configure(yscrollcommand=sb.set)
        self._tableau.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._panneau = None

    def _rafraichir(self):
        self._tableau.delete(*self._tableau.get_children())
        for t in self._ctrl.trajets.liste_trajets():
            self._tableau.insert("", "end", iid=str(t.id), values=(
                t.id,
                t.ville_depart,
                t.ville_arrivee,
                f"{t.distance} km",
                f"{t.vehicule.type_vehicule()} {t.vehicule.immatriculation}",
                t.chauffeur.nom,
                str(t._date),
                "En cours" if t.statut == "en cours" else "Terminé",
            ))

    def _id_selectionne(self):
        sel = self._tableau.selection()
        if not sel:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner un trajet.", parent=self)
            return None
        return int(self._tableau.item(sel[0])["values"][0])

    def _cloturer(self):
        trajet_id = self._id_selectionne()
        if trajet_id is None:
            return
        if not messagebox.askyesno("Confirmation", f"Clôturer le trajet #{trajet_id} ?", parent=self):
            return
        res = self._ctrl.trajets.cloturer_trajet(trajet_id)
        if res:
            self._rafraichir()
        else:
            messagebox.showerror("Erreur", res.message, parent=self)

    def _ouvrir_formulaire(self):
        if self._panneau is not None:
            return
        self._panneau = _PanneauNouveauTrajet(self, self._ctrl, self._on_cree)
        self._panneau.place(relx=1.0, rely=0, anchor="ne", relheight=1.0, width=360)

    def _on_cree(self):
        if self._panneau:
            self._panneau.destroy()
            self._panneau = None
        self._rafraichir()


class _PanneauNouveauTrajet(tk.Frame):

    def __init__(self, parent, controleur, callback):
        super().__init__(parent, bg=COULEURS["fond_carte"],
                          highlightbackground=COULEURS["bordure"], highlightthickness=1)
        self._ctrl = controleur
        self._callback = callback
        self._construire()

    def _construire(self):
        entete = tk.Frame(self, bg=COULEURS["fond_carte"])
        entete.pack(fill="x", padx=ESPACE_M, pady=(ESPACE_L, ESPACE_M))
        tk.Label(entete, text="Nouveau trajet", font=Polices.titre_2,
                  bg=COULEURS["fond_carte"], fg=COULEURS["texte_principal"]).pack(side="left")
        BoutonModerne(entete, "✕", commande=self.destroy, variante="fantome",
                       largeur=32, hauteur=32, bg_parent=COULEURS["fond_carte"]).pack(side="right")

        separateur_horizontal(self, bg=COULEURS["separateur"]).pack(fill="x")

        corps = tk.Frame(self, bg=COULEURS["fond_carte"])
        corps.pack(fill="both", expand=True, padx=ESPACE_M, pady=ESPACE_M)

        self._depart = ChampSaisie(corps, "Ville de départ")
        self._depart.pack(fill="x", pady=(0, ESPACE_M))

        self._arrivee = ChampSaisie(corps, "Ville d'arrivée")
        self._arrivee.pack(fill="x", pady=(0, ESPACE_M))

        self._distance = ChampSaisie(corps, "Distance (km)")
        self._distance.pack(fill="x", pady=(0, ESPACE_M))

        # Combobox véhicules disponibles
        vehicules_dispo = self._ctrl.vehicules.liste_vehicules_disponibles()
        options_v = [f"{v.immatriculation} ({v.type_vehicule()})" for v in vehicules_dispo]
        self._vehicules_data = vehicules_dispo
        self._vehicule_cb = ChampSaisie(corps, "Véhicule disponible",
                                         valeurs=options_v,
                                         valeur_initiale=options_v[0] if options_v else "")
        self._vehicule_cb.pack(fill="x", pady=(0, ESPACE_M))

        # Combobox chauffeurs disponibles
        chauffeurs_dispo = self._ctrl.chauffeurs.liste_chauffeurs_disponibles()
        options_c = [f"{c.nom} (permis {c.type_permis})" for c in chauffeurs_dispo]
        self._chauffeurs_data = chauffeurs_dispo
        self._chauffeur_cb = ChampSaisie(corps, "Chauffeur disponible",
                                          valeurs=options_c,
                                          valeur_initiale=options_c[0] if options_c else "")
        self._chauffeur_cb.pack(fill="x", pady=(0, ESPACE_M))

        self._erreur = tk.Label(corps, text="", font=Polices.petit, bg=COULEURS["fond_carte"],
                                 fg=COULEURS["danger"], wraplength=320, justify="left")
        self._erreur.pack(fill="x")

        pied = tk.Frame(self, bg=COULEURS["fond_carte"])
        pied.pack(fill="x", side="bottom", padx=ESPACE_M, pady=ESPACE_M)
        separateur_horizontal(pied, bg=COULEURS["separateur"]).pack(fill="x", pady=(0, ESPACE_M))
        BoutonModerne(pied, "Créer le trajet", commande=self._valider,
                       largeur=320, hauteur=40, bg_parent=COULEURS["fond_carte"]).pack()

    def _valider(self):
        self._erreur.config(text="")

        immat = self._vehicules_data[self._vehicule_index()].immatriculation if self._vehicules_data else ""
        permis = self._chauffeurs_data[self._chauffeur_index()].numero_permis if self._chauffeurs_data else ""

        if not immat or not permis:
            self._erreur.config(text="⚠ Aucun véhicule ou chauffeur disponible.")
            return

        res = self._ctrl.trajets.creer_trajet(
            self._depart.valeur, self._arrivee.valeur,
            self._distance.valeur, immat, permis,
        )
        if res:
            self._callback()
        else:
            self._erreur.config(text=f"⚠ {res.message}")

    def _vehicule_index(self):
        val = self._vehicule_cb.valeur
        opts = [f"{v.immatriculation} ({v.type_vehicule()})" for v in self._vehicules_data]
        return opts.index(val) if val in opts else 0

    def _chauffeur_index(self):
        val = self._chauffeur_cb.valeur
        opts = [f"{c.nom} (permis {c.type_permis})" for c in self._chauffeurs_data]
        return opts.index(val) if val in opts else 0

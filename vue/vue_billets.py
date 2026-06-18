"""
Module vue_billets.py — Écran de réservation et gestion des billets.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from .theme import COULEURS, Polices, ESPACE_M, ESPACE_L, ESPACE_S, ESPACE_XL
from .widgets import BoutonModerne, Badge, Carte, ChampSaisie, separateur_horizontal


class VueBillets(tk.Frame):

    COLONNES = ("numero", "trajet", "passager", "telephone", "prix", "statut")
    TITRES   = ("N° Billet", "Trajet", "Passager", "Téléphone", "Prix (FCFA)", "Statut")
    LARGEURS = (80, 200, 160, 130, 110, 100)

    def __init__(self, parent, controleur):
        super().__init__(parent, bg=COULEURS["fond_app"])
        self._ctrl = controleur
        self._construire()
        self._rafraichir()

    def _construire(self):
        entete = tk.Frame(self, bg=COULEURS["fond_app"])
        entete.pack(fill="x", padx=ESPACE_XL, pady=(ESPACE_XL, ESPACE_M))
        tk.Label(entete, text="Réservation de billets", font=Polices.titre_1,
                  bg=COULEURS["fond_app"], fg=COULEURS["texte_principal"]).pack(side="left")
        BoutonModerne(entete, "＋  Réserver un billet", commande=self._ouvrir_formulaire,
                       largeur=210, hauteur=38, bg_parent=COULEURS["fond_app"]).pack(side="right")

        separateur_horizontal(self).pack(fill="x", padx=ESPACE_XL, pady=(0, ESPACE_L))

        barre = tk.Frame(self, bg=COULEURS["fond_app"])
        barre.pack(fill="x", padx=ESPACE_XL, pady=(0, ESPACE_M))
        BoutonModerne(barre, "✗  Annuler le billet", commande=self._annuler,
                       variante="danger", largeur=170, hauteur=34,
                       bg_parent=COULEURS["fond_app"]).pack(side="left")

        zone = tk.Frame(self, bg=COULEURS["fond_app"])
        zone.pack(fill="both", expand=True, padx=ESPACE_XL, pady=(0, ESPACE_XL))

        carte = Carte(zone, padding=0)
        carte.pack(fill="both", expand=True)

        self._tableau = ttk.Treeview(carte.contenu, columns=self.COLONNES,
                                      show="headings", selectmode="browse")
        for col, titre, larg in zip(self.COLONNES, self.TITRES, self.LARGEURS):
            self._tableau.heading(col, text=titre)
            self._tableau.column(col, width=larg, anchor="center", minwidth=60)
        self._tableau.column("passager", anchor="w")
        self._tableau.column("trajet", anchor="w")

        sb = ttk.Scrollbar(carte.contenu, orient="vertical", command=self._tableau.yview,
                            style="App.Vertical.TScrollbar")
        self._tableau.configure(yscrollcommand=sb.set)
        self._tableau.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._panneau = None

    def _rafraichir(self):
        self._tableau.delete(*self._tableau.get_children())
        for b in self._ctrl.billets.liste_billets():
            self._tableau.insert("", "end", values=(
                f"#{b.numero}",
                f"#{b.trajet.id} {b.trajet.ville_depart}→{b.trajet.ville_arrivee}",
                b.passager.nom,
                b.passager.telephone,
                f"{b.prix:,.0f}",
                "✓ Réservé" if b.statut == "réservé" else "✗ Annulé",
            ))

    def _numero_selectionne(self):
        sel = self._tableau.selection()
        if not sel:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner un billet.", parent=self)
            return None
        val = self._tableau.item(sel[0])["values"][0]
        return int(str(val).replace("#", ""))

    def _annuler(self):
        num = self._numero_selectionne()
        if num is None:
            return
        if not messagebox.askyesno("Confirmation", f"Annuler le billet #{num} ?", parent=self):
            return
        res = self._ctrl.billets.annuler_billet(num)
        if res:
            self._rafraichir()
        else:
            messagebox.showerror("Erreur", res.message, parent=self)

    def _ouvrir_formulaire(self):
        if self._panneau is not None:
            return
        self._panneau = _PanneauReservation(self, self._ctrl, self._on_reserve)
        self._panneau.place(relx=1.0, rely=0, anchor="ne", relheight=1.0, width=340)

    def _on_reserve(self):
        if self._panneau:
            self._panneau.destroy()
            self._panneau = None
        self._rafraichir()


class _PanneauReservation(tk.Frame):

    def __init__(self, parent, controleur, callback):
        super().__init__(parent, bg=COULEURS["fond_carte"],
                          highlightbackground=COULEURS["bordure"], highlightthickness=1)
        self._ctrl = controleur
        self._callback = callback
        self._construire()

    def _construire(self):
        entete = tk.Frame(self, bg=COULEURS["fond_carte"])
        entete.pack(fill="x", padx=ESPACE_M, pady=(ESPACE_L, ESPACE_M))
        tk.Label(entete, text="Réserver un billet", font=Polices.titre_2,
                  bg=COULEURS["fond_carte"], fg=COULEURS["texte_principal"]).pack(side="left")
        BoutonModerne(entete, "✕", commande=self.destroy, variante="fantome",
                       largeur=32, hauteur=32, bg_parent=COULEURS["fond_carte"]).pack(side="right")

        separateur_horizontal(self, bg=COULEURS["separateur"]).pack(fill="x")

        corps = tk.Frame(self, bg=COULEURS["fond_carte"])
        corps.pack(fill="both", expand=True, padx=ESPACE_M, pady=ESPACE_M)

        # Trajets en cours seulement
        trajets_ec = self._ctrl.trajets.trajets_en_cours()
        opts_t = [f"#{t.id} {t.ville_depart}→{t.ville_arrivee}" for t in trajets_ec]
        self._trajets_data = trajets_ec

        self._trajet_cb = ChampSaisie(corps, "Trajet", valeurs=opts_t,
                                       valeur_initiale=opts_t[0] if opts_t else "")
        self._trajet_cb.pack(fill="x", pady=(0, ESPACE_M))

        # Aperçu du prix (mis à jour dynamiquement)
        self._label_prix = tk.Label(corps, text="", font=Polices.corps_gras,
                                     bg=COULEURS["fond_carte"], fg=COULEURS["accent"])
        self._label_prix.pack(anchor="w", pady=(0, ESPACE_M))

        separateur_horizontal(corps, bg=COULEURS["separateur"]).pack(fill="x", pady=(0, ESPACE_M))

        self._nom = ChampSaisie(corps, "Nom du passager")
        self._nom.pack(fill="x", pady=(0, ESPACE_M))

        self._tel = ChampSaisie(corps, "Téléphone")
        self._tel.pack(fill="x", pady=(0, ESPACE_M))

        self._erreur = tk.Label(corps, text="", font=Polices.petit, bg=COULEURS["fond_carte"],
                                 fg=COULEURS["danger"], wraplength=300, justify="left")
        self._erreur.pack(fill="x")

        pied = tk.Frame(self, bg=COULEURS["fond_carte"])
        pied.pack(fill="x", side="bottom", padx=ESPACE_M, pady=ESPACE_M)
        separateur_horizontal(pied, bg=COULEURS["separateur"]).pack(fill="x", pady=(0, ESPACE_M))
        BoutonModerne(pied, "Confirmer la réservation", commande=self._valider,
                       largeur=300, hauteur=40, bg_parent=COULEURS["fond_carte"]).pack()

        # Mettre à jour le prix affiché quand on change de trajet
        self._mettre_a_jour_prix()

    def _trajet_index(self):
        val = self._trajet_cb.valeur
        opts = [f"#{t.id} {t.ville_depart}→{t.ville_arrivee}" for t in self._trajets_data]
        try:
            return opts.index(val)
        except ValueError:
            return 0

    def _mettre_a_jour_prix(self):
        if not self._trajets_data:
            self._label_prix.config(text="Aucun trajet en cours disponible")
            return
        try:
            trajet = self._trajets_data[self._trajet_index()]
            prix = trajet.vehicule.calculer_cout_trajet(trajet.distance)
            self._label_prix.config(text=f"Prix du billet : {prix:,.0f} FCFA")
        except Exception:
            pass

    def _valider(self):
        self._erreur.config(text="")
        if not self._trajets_data:
            self._erreur.config(text="⚠ Aucun trajet en cours disponible.")
            return
        trajet = self._trajets_data[self._trajet_index()]
        res = self._ctrl.billets.reserver_billet(trajet.id, self._nom.valeur, self._tel.valeur)
        if res:
            self._callback()
        else:
            self._erreur.config(text=f"⚠ {res.message}")

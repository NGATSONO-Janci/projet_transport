"""
Module vue_tableau_de_bord.py

Écran d'accueil de l'application : cartes statistiques clés, liste des
trajets en cours, et aperçu rapide de la flotte.
"""

import tkinter as tk
from .theme import COULEURS, Polices, ESPACE_M, ESPACE_L, ESPACE_S, ESPACE_XL
from .widgets import CarteStatistique, Carte, Badge, separateur_horizontal


class VueTableauDeBord(tk.Frame):
    """Écran d'accueil : vue d'ensemble de la compagnie."""

    def __init__(self, parent, controleur):
        super().__init__(parent, bg=COULEURS["fond_app"])
        self._ctrl = controleur
        self._construire()

    def _construire(self):
        # ── Zone scrollable ────────────────────────────────────
        canvas = tk.Canvas(self, bg=COULEURS["fond_app"], highlightthickness=0)
        scrollbar = tk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)

        contenu = tk.Frame(canvas, bg=COULEURS["fond_app"])
        fenetre_id = canvas.create_window((0, 0), window=contenu, anchor="nw")

        def _redimensionner(_e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(fenetre_id, width=canvas.winfo_width())
        contenu.bind("<Configure>", _redimensionner)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(fenetre_id, width=e.width))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1 * (e.delta // 120), "units"))

        self._remplir(contenu)

    def _remplir(self, parent):
        pad = ESPACE_XL

        # ── En-tête ────────────────────────────────────────────
        entete = tk.Frame(parent, bg=COULEURS["fond_app"])
        entete.pack(fill="x", padx=pad, pady=(ESPACE_XL, ESPACE_L))

        tk.Label(entete, text="Tableau de bord", font=Polices.titre_1,
                  bg=COULEURS["fond_app"], fg=COULEURS["texte_principal"]).pack(anchor="w")
        tk.Label(entete, text=f"Compagnie : {self._ctrl.compagnie.nom}",
                  font=Polices.corps, bg=COULEURS["fond_app"],
                  fg=COULEURS["texte_secondaire"]).pack(anchor="w", pady=(4, 0))

        separateur_horizontal(parent).pack(fill="x", padx=pad, pady=(0, ESPACE_L))

        # ── Cartes statistiques ────────────────────────────────
        rapport = self._ctrl.factures.rapport_revenus()
        vehicules = self._ctrl.vehicules.liste_vehicules()
        dispo = self._ctrl.vehicules.liste_vehicules_disponibles()
        trajets_ec = self._ctrl.trajets.trajets_en_cours()

        stats = [
            ("Véhicules", str(len(vehicules)), COULEURS["accent"]),
            ("Disponibles", str(len(dispo)), COULEURS["succes"]),
            ("Trajets en cours", str(len(trajets_ec)), COULEURS["alerte"]),
            ("Revenus totaux", f"{rapport['revenu_total']:,.0f} F", COULEURS["accent"]),
        ]

        ligne_stats = tk.Frame(parent, bg=COULEURS["fond_app"])
        ligne_stats.pack(fill="x", padx=pad, pady=(0, ESPACE_L))
        ligne_stats.columnconfigure((0, 1, 2, 3), weight=1, uniform="stat")

        for col, (libelle, valeur, couleur) in enumerate(stats):
            carte = CarteStatistique(ligne_stats, libelle, valeur, couleur_accent=couleur)
            carte.grid(row=0, column=col, padx=(0 if col == 0 else ESPACE_M, 0), sticky="ew")

        # ── Trajets en cours ───────────────────────────────────
        tk.Label(parent, text="Trajets en cours", font=Polices.titre_2,
                  bg=COULEURS["fond_app"], fg=COULEURS["texte_principal"]).pack(
            anchor="w", padx=pad, pady=(0, ESPACE_M))

        if not trajets_ec:
            carte_vide = Carte(parent)
            carte_vide.pack(fill="x", padx=pad, pady=(0, ESPACE_L))
            tk.Label(carte_vide.contenu, text="Aucun trajet en cours",
                      font=Polices.corps, fg=COULEURS["texte_tertiaire"],
                      bg=COULEURS["fond_carte"]).pack(pady=ESPACE_M)
        else:
            for trajet in trajets_ec:
                self._carte_trajet(parent, trajet, pad)

        # ── Aperçu flotte ──────────────────────────────────────
        tk.Label(parent, text="État de la flotte", font=Polices.titre_2,
                  bg=COULEURS["fond_app"], fg=COULEURS["texte_principal"]).pack(
            anchor="w", padx=pad, pady=(ESPACE_L, ESPACE_M))

        carte_flotte = Carte(parent)
        carte_flotte.pack(fill="x", padx=pad, pady=(0, ESPACE_XL))

        if not vehicules:
            tk.Label(carte_flotte.contenu, text="Aucun véhicule enregistré",
                      font=Polices.corps, fg=COULEURS["texte_tertiaire"],
                      bg=COULEURS["fond_carte"]).pack(pady=ESPACE_M)
        else:
            for i, v in enumerate(vehicules):
                if i > 0:
                    separateur_horizontal(carte_flotte.contenu, bg=COULEURS["separateur"]).pack(fill="x", pady=ESPACE_S // 2)
                self._ligne_vehicule(carte_flotte.contenu, v)

    def _carte_trajet(self, parent, trajet, pad):
        carte = Carte(parent)
        carte.pack(fill="x", padx=pad, pady=(0, ESPACE_S))

        c = carte.contenu
        ligne = tk.Frame(c, bg=COULEURS["fond_carte"])
        ligne.pack(fill="x")

        # Infos trajet
        infos = tk.Frame(ligne, bg=COULEURS["fond_carte"])
        infos.pack(side="left", fill="x", expand=True)

        tk.Label(infos, text=f"Trajet #{trajet.id}  {trajet.ville_depart} → {trajet.ville_arrivee}",
                  font=Polices.corps_gras, bg=COULEURS["fond_carte"],
                  fg=COULEURS["texte_principal"]).pack(anchor="w")
        tk.Label(infos, text=f"{trajet.vehicule.type_vehicule()} {trajet.vehicule.immatriculation} • {trajet.chauffeur.nom} • {trajet.distance} km",
                  font=Polices.petit, bg=COULEURS["fond_carte"],
                  fg=COULEURS["texte_secondaire"]).pack(anchor="w", pady=(2, 0))

        Badge(ligne, "En cours", style="alerte", bg_parent=COULEURS["fond_carte"]).pack(side="right", padx=(ESPACE_M, 0))

    def _ligne_vehicule(self, parent, vehicule):
        ligne = tk.Frame(parent, bg=COULEURS["fond_carte"])
        ligne.pack(fill="x", pady=4)

        icones = {"Bus": "🚌", "Voiture": "🚗", "Moto": "🏍️", "Camion": "🚛"}
        tk.Label(ligne, text=icones.get(vehicule.type_vehicule(), "🚗"),
                  font=("", 18), bg=COULEURS["fond_carte"]).pack(side="left", padx=(0, ESPACE_M))

        infos = tk.Frame(ligne, bg=COULEURS["fond_carte"])
        infos.pack(side="left", fill="x", expand=True)

        tk.Label(infos, text=f"{vehicule.marque} {vehicule.modele} — {vehicule.immatriculation}",
                  font=Polices.corps_gras, bg=COULEURS["fond_carte"],
                  fg=COULEURS["texte_principal"]).pack(anchor="w")
        tk.Label(infos, text=f"Capacité : {vehicule.capacite} • Vitesse max : {vehicule.vitesse_max} km/h",
                  font=Polices.petit, bg=COULEURS["fond_carte"],
                  fg=COULEURS["texte_secondaire"]).pack(anchor="w")

        style_badge = {"disponible": "succes", "en trajet": "alerte", "maintenance": "danger"}.get(vehicule.etat, "neutre")
        Badge(ligne, vehicule.etat.capitalize(), style=style_badge, bg_parent=COULEURS["fond_carte"]).pack(side="right")

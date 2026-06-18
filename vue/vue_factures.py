"""
Module vue_factures.py — Écran de facturation et rapport de revenus.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from .theme import COULEURS, Polices, ESPACE_M, ESPACE_L, ESPACE_S, ESPACE_XL
from .widgets import BoutonModerne, CarteStatistique, Carte, separateur_horizontal


class VueFactures(tk.Frame):

    COLONNES = ("numero", "billet", "passager", "trajet", "montant", "date")
    TITRES   = ("N° Facture", "N° Billet", "Passager", "Trajet", "Montant (FCFA)", "Date")
    LARGEURS = (100, 90, 160, 200, 130, 110)

    def __init__(self, parent, controleur):
        super().__init__(parent, bg=COULEURS["fond_app"])
        self._ctrl = controleur
        self._construire()
        self._rafraichir()

    def _construire(self):
        entete = tk.Frame(self, bg=COULEURS["fond_app"])
        entete.pack(fill="x", padx=ESPACE_XL, pady=(ESPACE_XL, ESPACE_M))
        tk.Label(entete, text="Facturation & Revenus", font=Polices.titre_1,
                  bg=COULEURS["fond_app"], fg=COULEURS["texte_principal"]).pack(side="left")

        separateur_horizontal(self).pack(fill="x", padx=ESPACE_XL, pady=(0, ESPACE_L))

        # Cartes récapitulatives
        self._zone_stats = tk.Frame(self, bg=COULEURS["fond_app"])
        self._zone_stats.pack(fill="x", padx=ESPACE_XL, pady=(0, ESPACE_L))
        self._zone_stats.columnconfigure((0, 1, 2), weight=1, uniform="stat")

        self._carte_total = CarteStatistique(self._zone_stats, "Revenu total", "—",
                                              couleur_accent=COULEURS["accent"])
        self._carte_total.grid(row=0, column=0, padx=(0, ESPACE_M), sticky="ew")

        self._carte_nb_factures = CarteStatistique(self._zone_stats, "Nombre de factures", "—",
                                                    couleur_accent=COULEURS["succes"])
        self._carte_nb_factures.grid(row=0, column=1, padx=(0, ESPACE_M), sticky="ew")

        self._carte_nb_trajets = CarteStatistique(self._zone_stats, "Trajets facturés", "—",
                                                   couleur_accent=COULEURS["alerte"])
        self._carte_nb_trajets.grid(row=0, column=2, sticky="ew")

        # Barre d'actions
        barre = tk.Frame(self, bg=COULEURS["fond_app"])
        barre.pack(fill="x", padx=ESPACE_XL, pady=(0, ESPACE_M))
        BoutonModerne(barre, "📄  Voir le reçu", commande=self._voir_recu,
                       variante="secondaire", largeur=160, hauteur=34,
                       bg_parent=COULEURS["fond_app"]).pack(side="left")

        # Tableau des factures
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

    def _rafraichir(self):
        # Mise à jour des cartes stats
        rapport = self._ctrl.factures.rapport_revenus()
        # Reconstruire les cartes avec les nouvelles valeurs
        for widget in self._zone_stats.winfo_children():
            widget.destroy()
        self._zone_stats.columnconfigure((0, 1, 2), weight=1, uniform="stat")

        CarteStatistique(self._zone_stats, "Revenu total",
                          f"{rapport['revenu_total']:,.0f} F",
                          couleur_accent=COULEURS["accent"]).grid(row=0, column=0,
                                                                    padx=(0, ESPACE_M), sticky="ew")
        CarteStatistique(self._zone_stats, "Nombre de factures",
                          str(rapport["nombre_factures"]),
                          couleur_accent=COULEURS["succes"]).grid(row=0, column=1,
                                                                   padx=(0, ESPACE_M), sticky="ew")
        CarteStatistique(self._zone_stats, "Trajets facturés",
                          str(rapport["nombre_trajets"]),
                          couleur_accent=COULEURS["alerte"]).grid(row=0, column=2, sticky="ew")

        # Mise à jour du tableau
        self._tableau.delete(*self._tableau.get_children())
        for f in self._ctrl.factures.liste_factures():
            b = f.billet
            self._tableau.insert("", "end", values=(
                f"#{f.numero}",
                f"#{b.numero}",
                b.passager.nom,
                f"#{b.trajet.id} {b.trajet.ville_depart}→{b.trajet.ville_arrivee}",
                f"{f.montant:,.0f}",
                str(f._date),
            ))

    def _numero_selectionne(self):
        sel = self._tableau.selection()
        if not sel:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner une facture.", parent=self)
            return None
        val = self._tableau.item(sel[0])["values"][0]
        return int(str(val).replace("#", ""))

    def _voir_recu(self):
        num = self._numero_selectionne()
        if num is None:
            return
        res = self._ctrl.factures.obtenir_recu(num)
        if res:
            _FenetreRecu(self, res.donnee)
        else:
            messagebox.showerror("Erreur", res.message, parent=self)


class _FenetreRecu(tk.Toplevel):
    """Fenêtre modale affichant le reçu complet d'une facture."""

    def __init__(self, parent, texte_recu: str):
        super().__init__(parent)
        self.title("Reçu de facture")
        self.configure(bg=COULEURS["fond_carte"])
        self.resizable(False, False)

        # Centrage par rapport à la fenêtre parente
        self.update_idletasks()
        px = parent.winfo_rootx() + parent.winfo_width() // 2 - 220
        py = parent.winfo_rooty() + parent.winfo_height() // 2 - 160
        self.geometry(f"440x340+{px}+{py}")
        self.grab_set()  # rend la fenêtre modale

        tk.Label(self, text="Reçu de facture", font=Polices.titre_2,
                  bg=COULEURS["fond_carte"], fg=COULEURS["texte_principal"]).pack(
            padx=ESPACE_L, pady=(ESPACE_L, ESPACE_M), anchor="w")

        separateur_horizontal(self, bg=COULEURS["separateur"]).pack(fill="x")

        zone_texte = tk.Text(self, font=Polices.corps, bg=COULEURS["fond_carte"],
                              fg=COULEURS["texte_principal"], relief="flat",
                              borderwidth=0, padx=ESPACE_L, pady=ESPACE_M,
                              wrap="word", state="normal", height=10)
        zone_texte.pack(fill="both", expand=True, padx=ESPACE_S)
        zone_texte.insert("1.0", texte_recu)
        zone_texte.configure(state="disabled")  # lecture seule

        separateur_horizontal(self, bg=COULEURS["separateur"]).pack(fill="x")

        BoutonModerne(self, "Fermer", commande=self.destroy,
                       variante="secondaire", largeur=120, hauteur=36,
                       bg_parent=COULEURS["fond_carte"]).pack(pady=ESPACE_M)
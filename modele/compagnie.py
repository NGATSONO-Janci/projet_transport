"""
Module compagnie.py

Définit la classe CompagnieTransport : le point d'entrée central du modèle.
Elle agrège (composition) les véhicules, chauffeurs, passagers, trajets et
factures, et expose les opérations métier de haut niveau utilisées par le
Contrôleur (qui ne doit JAMAIS manipuler directement les listes internes).
"""

import os

from .billet import Billet
from .facture import Facture
from .chauffeur import Chauffeur
from .passager import Passager
from .trajet import Trajet
from .vehicule import creer_vehicule_depuis_dict
from utils.gestion_json import charger_json, sauvegarder_json

DOSSIER_DONNEES_DEFAUT = "donnees"


class CompagnieTransport:
    """Classe centrale représentant la compagnie de transport et son fonctionnement global."""

    def __init__(self, nom: str):
        self._nom = nom
        self._vehicules = []
        self._chauffeurs = []
        self._passagers = []
        self._trajets = []
        self._factures = []

    @property
    def nom(self):
        return self._nom

    # ==================== Véhicules ====================

    def ajouter_vehicule(self, vehicule):
        self._vehicules.append(vehicule)
        return vehicule

    def supprimer_vehicule(self, immatriculation: str):
        self._vehicules = [v for v in self._vehicules if v.immatriculation != immatriculation]

    def trouver_vehicule(self, immatriculation: str):
        return next((v for v in self._vehicules if v.immatriculation == immatriculation), None)

    def liste_vehicules_disponibles(self):
        return [v for v in self._vehicules if v.etat == "disponible"]

    @property
    def vehicules(self):
        return list(self._vehicules)

    # ==================== Chauffeurs ====================

    def ajouter_chauffeur(self, chauffeur):
        self._chauffeurs.append(chauffeur)
        return chauffeur

    def supprimer_chauffeur(self, numero_permis: str):
        self._chauffeurs = [c for c in self._chauffeurs if c.numero_permis != numero_permis]

    def liste_chauffeurs_disponibles(self):
        return [c for c in self._chauffeurs if c.disponible]

    @property
    def chauffeurs(self):
        return list(self._chauffeurs)

    # ==================== Passagers ====================

    def ajouter_passager(self, passager):
        self._passagers.append(passager)
        return passager

    @property
    def passagers(self):
        return list(self._passagers)

    # ==================== Trajets ====================

    def creer_trajet(self, ville_depart, ville_arrivee, distance, vehicule, chauffeur):
        trajet = Trajet(ville_depart, ville_arrivee, distance, vehicule, chauffeur)
        self._trajets.append(trajet)
        return trajet

    def cloturer_trajet(self, trajet):
        trajet.cloturer()

    @property
    def trajets(self):
        return list(self._trajets)

    # ==================== Billets & Facturation ====================

    def reserver_billet(self, trajet, passager) -> Billet:
        """
        Réserve une place pour un passager sur un trajet.
        Le prix est calculé de façon polymorphe : peu importe le type réel du
        véhicule (Voiture, Bus, Moto, Camion), on appelle la même méthode.
        """
        prix = trajet.vehicule.calculer_cout_trajet(trajet.distance)
        billet = Billet(trajet, passager, prix)
        trajet.ajouter_billet(billet)   # peut lever CapaciteDepasseeException
        passager.ajouter_billet(billet)

        facture = Facture(billet)
        self._factures.append(facture)
        return billet

    def annuler_billet(self, billet: Billet):
        billet.annuler()

    @property
    def factures(self):
        return list(self._factures)

    def generer_rapport_revenus(self) -> dict:
        """Calcule un petit rapport global : revenu total, revenu par trajet, etc."""
        revenu_total = sum(f.montant for f in self._factures)
        revenu_par_trajet = {t.id: t.calculer_revenu_total() for t in self._trajets}
        return {
            "revenu_total": revenu_total,
            "revenu_par_trajet": revenu_par_trajet,
            "nombre_factures": len(self._factures),
            "nombre_trajets": len(self._trajets),
        }

    def __str__(self):
        return (f"Compagnie '{self._nom}' - {len(self._vehicules)} véhicule(s), "
                f"{len(self._chauffeurs)} chauffeur(s), {len(self._trajets)} trajet(s), "
                f"{len(self._factures)} facture(s)")

    # ==================== Persistance JSON ====================

    def sauvegarder(self, dossier: str = DOSSIER_DONNEES_DEFAUT) -> None:
        """
        Sauvegarde l'état complet de la compagnie dans plusieurs fichiers JSON
        (un fichier par type d'objet). Les billets sont récupérés via les
        trajets, car c'est là qu'ils sont réellement stockés (composition).
        """
        tous_les_billets = [billet for trajet in self._trajets for billet in trajet.billets]

        sauvegarder_json(os.path.join(dossier, "vehicules.json"),
                          [v.to_dict() for v in self._vehicules])
        sauvegarder_json(os.path.join(dossier, "chauffeurs.json"),
                          [c.to_dict() for c in self._chauffeurs])
        sauvegarder_json(os.path.join(dossier, "passagers.json"),
                          [p.to_dict() for p in self._passagers])
        sauvegarder_json(os.path.join(dossier, "trajets.json"),
                          [t.to_dict() for t in self._trajets])
        sauvegarder_json(os.path.join(dossier, "billets.json"),
                          [b.to_dict() for b in tous_les_billets])
        sauvegarder_json(os.path.join(dossier, "factures.json"),
                          [f.to_dict() for f in self._factures])

    @classmethod
    def charger(cls, dossier: str = DOSSIER_DONNEES_DEFAUT, nom: str = "Compagnie") -> "CompagnieTransport":
        """
        Recharge une compagnie complète depuis les fichiers JSON du dossier
        donné, en respectant un ordre précis car chaque type d'objet dépend
        du précédent :
            véhicules -> chauffeurs -> passagers -> trajets -> billets -> factures
        """
        compagnie = cls(nom)

        # 1. Véhicules (utilise la fabrique pour recréer le bon sous-type)
        for d in charger_json(os.path.join(dossier, "vehicules.json")):
            compagnie._vehicules.append(creer_vehicule_depuis_dict(d))

        # 2. Chauffeurs
        for d in charger_json(os.path.join(dossier, "chauffeurs.json")):
            compagnie._chauffeurs.append(Chauffeur.depuis_dict(d))

        # 3. Passagers
        for d in charger_json(os.path.join(dossier, "passagers.json")):
            compagnie._passagers.append(Passager.depuis_dict(d))
        if compagnie._passagers:
            Passager._compteur_id = max(p.id for p in compagnie._passagers)

        # Dictionnaires d'accès rapide pour reconstituer les relations entre objets
        vehicules_par_immat = {v.immatriculation: v for v in compagnie._vehicules}
        chauffeurs_par_permis = {c.numero_permis: c for c in compagnie._chauffeurs}
        passagers_par_id = {p.id: p for p in compagnie._passagers}

        # 4. Trajets (référencent un véhicule + un chauffeur déjà chargés)
        trajets_par_id = {}
        for d in charger_json(os.path.join(dossier, "trajets.json")):
            vehicule = vehicules_par_immat.get(d["immatriculation_vehicule"])
            chauffeur = chauffeurs_par_permis.get(d["numero_permis_chauffeur"])
            trajet = Trajet.depuis_dict(d, vehicule, chauffeur)
            compagnie._trajets.append(trajet)
            trajets_par_id[trajet.id] = trajet

        # 5. Billets (référencent un trajet + un passager déjà chargés)
        billets_par_numero = {}
        for d in charger_json(os.path.join(dossier, "billets.json")):
            trajet = trajets_par_id.get(d["trajet_id"])
            passager = passagers_par_id.get(d["passager_id"])
            billet = Billet.depuis_dict(d, trajet, passager)
            trajet._restaurer_billet(billet)
            passager.ajouter_billet(billet)
            billets_par_numero[billet.numero] = billet

        # 6. Factures (référencent un billet déjà chargé)
        for d in charger_json(os.path.join(dossier, "factures.json")):
            billet = billets_par_numero.get(d["billet_numero"])
            facture = Facture.depuis_dict(d, billet)
            compagnie._factures.append(facture)

        return compagnie

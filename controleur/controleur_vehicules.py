"""
Module controleur_vehicules.py

Fait le lien entre la Vue (Tkinter) et le Modèle pour tout ce qui concerne la
gestion de la flotte de véhicules. Aucune logique métier ici : on délègue
toujours au modèle, et on traduit les erreurs en messages clairs pour
l'utilisateur final (la Vue n'a jamais à connaître les exceptions du modèle).
"""

from modele.vehicule import TYPES_VEHICULES
from .resultat import Resultat


class ControleurVehicules:
    """Contrôleur dédié à la gestion des véhicules de la flotte."""

    def __init__(self, compagnie, sauvegarder_callback):
        self._compagnie = compagnie
        self._sauvegarder = sauvegarder_callback

    def ajouter_vehicule(self, type_vehicule: str, immatriculation: str, marque: str,
                          modele: str, vitesse_max: str, capacite: str) -> Resultat:
        """
        Crée un nouveau véhicule à partir des champs saisis dans la Vue (de
        simples chaînes de caractères issues d'un formulaire) et l'ajoute à
        la flotte de la compagnie.
        """
        immatriculation = immatriculation.strip()
        marque = marque.strip()
        modele = modele.strip()

        if not immatriculation or not marque or not modele:
            return Resultat(False, "L'immatriculation, la marque et le modèle sont obligatoires.")

        if self._compagnie.trouver_vehicule(immatriculation) is not None:
            return Resultat(False, f"Un véhicule avec l'immatriculation '{immatriculation}' existe déjà.")

        classe = TYPES_VEHICULES.get(type_vehicule)
        if classe is None:
            types_valides = list(TYPES_VEHICULES.keys())
            return Resultat(False, f"Type de véhicule inconnu. Valeurs possibles : {types_valides}")

        try:
            vitesse_max_val = float(vitesse_max)
            capacite_val = int(capacite)
        except ValueError:
            return Resultat(False, "La vitesse maximale et la capacité doivent être des nombres.")

        try:
            vehicule = classe(immatriculation, marque, modele, vitesse_max_val, capacite_val)
        except ValueError as e:
            # Levée par le constructeur de Vehicule si capacité/vitesse <= 0
            return Resultat(False, str(e))

        self._compagnie.ajouter_vehicule(vehicule)
        self._sauvegarder()
        return Resultat(True, f"Véhicule '{immatriculation}' ajouté avec succès.", vehicule)

    def supprimer_vehicule(self, immatriculation: str) -> Resultat:
        vehicule = self._compagnie.trouver_vehicule(immatriculation)
        if vehicule is None:
            return Resultat(False, f"Aucun véhicule trouvé avec l'immatriculation '{immatriculation}'.")
        if vehicule.etat == "en trajet":
            return Resultat(False, "Impossible de supprimer un véhicule actuellement en trajet.")

        self._compagnie.supprimer_vehicule(immatriculation)
        self._sauvegarder()
        return Resultat(True, f"Véhicule '{immatriculation}' supprimé.")

    def mettre_en_maintenance(self, immatriculation: str) -> Resultat:
        vehicule = self._compagnie.trouver_vehicule(immatriculation)
        if vehicule is None:
            return Resultat(False, f"Aucun véhicule trouvé avec l'immatriculation '{immatriculation}'.")
        if vehicule.etat == "en trajet":
            return Resultat(False, "Impossible de mettre en maintenance un véhicule actuellement en trajet.")

        vehicule.etat = "maintenance"
        self._sauvegarder()
        return Resultat(True, f"Véhicule '{immatriculation}' mis en maintenance.")

    def remettre_en_service(self, immatriculation: str) -> Resultat:
        vehicule = self._compagnie.trouver_vehicule(immatriculation)
        if vehicule is None:
            return Resultat(False, f"Aucun véhicule trouvé avec l'immatriculation '{immatriculation}'.")

        vehicule.etat = "disponible"
        self._sauvegarder()
        return Resultat(True, f"Véhicule '{immatriculation}' remis en service.")

    def liste_vehicules(self) -> list:
        """Retourne tous les véhicules (pour affichage dans un Treeview Tkinter, par exemple)."""
        return self._compagnie.vehicules

    def liste_vehicules_disponibles(self) -> list:
        return self._compagnie.liste_vehicules_disponibles()

    def types_disponibles(self) -> list:
        """Utilisé par la Vue pour remplir une liste déroulante (Combobox) des types de véhicules."""
        return list(TYPES_VEHICULES.keys())

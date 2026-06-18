"""
Module controleur_trajets.py

Lien entre la Vue et le Modèle pour la création et le suivi des trajets.
C'est ici que les exceptions métier (véhicule/chauffeur indisponible, permis
incompatible) sont capturées et transformées en messages compréhensibles.
"""

from modele.exceptions import (
    VehiculeIndisponibleException,
    ChauffeurIndisponibleException,
    PermisIncompatibleException,
)
from .resultat import Resultat


class ControleurTrajets:
    """Contrôleur dédié à la création et au suivi des trajets."""

    def __init__(self, compagnie, sauvegarder_callback):
        self._compagnie = compagnie
        self._sauvegarder = sauvegarder_callback

    def creer_trajet(self, ville_depart: str, ville_arrivee: str, distance: str,
                      immatriculation_vehicule: str, numero_permis_chauffeur: str) -> Resultat:
        ville_depart = ville_depart.strip()
        ville_arrivee = ville_arrivee.strip()

        if not ville_depart or not ville_arrivee:
            return Resultat(False, "La ville de départ et la ville d'arrivée sont obligatoires.")

        try:
            distance_val = float(distance)
        except ValueError:
            return Resultat(False, "La distance doit être un nombre.")
        if distance_val <= 0:
            return Resultat(False, "La distance doit être strictement positive.")

        vehicule = self._compagnie.trouver_vehicule(immatriculation_vehicule)
        if vehicule is None:
            return Resultat(False, "Veuillez sélectionner un véhicule valide.")

        chauffeur = next(
            (c for c in self._compagnie.chauffeurs if c.numero_permis == numero_permis_chauffeur), None
        )
        if chauffeur is None:
            return Resultat(False, "Veuillez sélectionner un chauffeur valide.")

        try:
            trajet = self._compagnie.creer_trajet(
                ville_depart, ville_arrivee, distance_val, vehicule, chauffeur
            )
        except (VehiculeIndisponibleException, ChauffeurIndisponibleException,
                PermisIncompatibleException) as e:
            return Resultat(False, str(e))

        self._sauvegarder()
        return Resultat(True, f"Trajet #{trajet.id} créé avec succès.", trajet)

    def cloturer_trajet(self, trajet_id: int) -> Resultat:
        trajet = self._trouver(trajet_id)
        if trajet is None:
            return Resultat(False, f"Aucun trajet trouvé avec l'identifiant #{trajet_id}.")
        if trajet.statut == "terminé":
            return Resultat(False, f"Le trajet #{trajet_id} est déjà clôturé.")

        self._compagnie.cloturer_trajet(trajet)
        self._sauvegarder()
        return Resultat(True, f"Trajet #{trajet_id} clôturé. Véhicule et chauffeur libérés.")

    def liste_trajets(self) -> list:
        return self._compagnie.trajets

    def trajets_en_cours(self) -> list:
        return [t for t in self._compagnie.trajets if t.statut == "en cours"]

    def _trouver(self, trajet_id: int):
        return next((t for t in self._compagnie.trajets if t.id == trajet_id), None)

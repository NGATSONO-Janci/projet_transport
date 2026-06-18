"""
Module controleur_chauffeurs.py

Lien entre la Vue et le Modèle pour la gestion des chauffeurs.
"""

from modele.chauffeur import Chauffeur
from .resultat import Resultat


class ControleurChauffeurs:
    """Contrôleur dédié à la gestion des chauffeurs de la compagnie."""

    def __init__(self, compagnie, sauvegarder_callback):
        self._compagnie = compagnie
        self._sauvegarder = sauvegarder_callback

    def ajouter_chauffeur(self, nom: str, numero_permis: str, type_permis: str) -> Resultat:
        nom = nom.strip()
        numero_permis = numero_permis.strip()
        type_permis = type_permis.strip().upper()

        if not nom or not numero_permis:
            return Resultat(False, "Le nom et le numéro de permis sont obligatoires.")

        permis_valides = sorted(set(Chauffeur.PERMIS_REQUIS.values()))
        if type_permis not in permis_valides:
            return Resultat(False, f"Type de permis invalide. Valeurs possibles : {permis_valides}")

        if any(c.numero_permis == numero_permis for c in self._compagnie.chauffeurs):
            return Resultat(False, f"Un chauffeur avec le permis '{numero_permis}' existe déjà.")

        chauffeur = Chauffeur(nom, numero_permis, type_permis)
        self._compagnie.ajouter_chauffeur(chauffeur)
        self._sauvegarder()
        return Resultat(True, f"Chauffeur '{nom}' ajouté avec succès.", chauffeur)

    def supprimer_chauffeur(self, numero_permis: str) -> Resultat:
        chauffeur = self._trouver(numero_permis)
        if chauffeur is None:
            return Resultat(False, f"Aucun chauffeur trouvé avec le permis '{numero_permis}'.")
        if not chauffeur.disponible:
            return Resultat(False, "Impossible de supprimer un chauffeur actuellement en trajet.")

        self._compagnie.supprimer_chauffeur(numero_permis)
        self._sauvegarder()
        return Resultat(True, f"Chauffeur '{chauffeur.nom}' supprimé.")

    def liste_chauffeurs(self) -> list:
        return self._compagnie.chauffeurs

    def liste_chauffeurs_disponibles(self) -> list:
        return self._compagnie.liste_chauffeurs_disponibles()

    def permis_valides(self) -> list:
        """Utilisé par la Vue pour remplir une Combobox des types de permis."""
        return sorted(set(Chauffeur.PERMIS_REQUIS.values()))

    def _trouver(self, numero_permis: str):
        return next((c for c in self._compagnie.chauffeurs if c.numero_permis == numero_permis), None)

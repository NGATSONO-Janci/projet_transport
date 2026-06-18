"""
Module controleur_billets.py

Lien entre la Vue et le Modèle pour la réservation de billets passagers.
Le passager est automatiquement retrouvé (par téléphone) ou créé s'il
réserve pour la première fois, pour éviter les doublons dans la base.
"""

from modele.passager import Passager
from modele.exceptions import CapaciteDepasseeException
from .resultat import Resultat


class ControleurBillets:
    """Contrôleur dédié à la réservation et l'annulation de billets."""

    def __init__(self, compagnie, sauvegarder_callback):
        self._compagnie = compagnie
        self._sauvegarder = sauvegarder_callback

    def reserver_billet(self, trajet_id: int, nom_passager: str, telephone_passager: str) -> Resultat:
        nom_passager = nom_passager.strip()
        telephone_passager = telephone_passager.strip()

        if not nom_passager or not telephone_passager:
            return Resultat(False, "Le nom et le téléphone du passager sont obligatoires.")

        trajet = next((t for t in self._compagnie.trajets if t.id == trajet_id), None)
        if trajet is None:
            return Resultat(False, f"Aucun trajet trouvé avec l'identifiant #{trajet_id}.")
        if trajet.statut != "en cours":
            return Resultat(False, "Impossible de réserver un billet sur un trajet déjà clôturé.")

        # Réutilise un passager déjà connu (même téléphone) au lieu d'en recréer un
        passager = next(
            (p for p in self._compagnie.passagers if p.telephone == telephone_passager), None
        )
        if passager is None:
            passager = self._compagnie.ajouter_passager(Passager(nom_passager, telephone_passager))

        try:
            billet = self._compagnie.reserver_billet(trajet, passager)
        except CapaciteDepasseeException as e:
            return Resultat(False, str(e))

        self._sauvegarder()
        return Resultat(
            True,
            f"Billet #{billet.numero} réservé pour {nom_passager} ({billet.prix:.0f} FCFA).",
            billet,
        )

    def annuler_billet(self, numero_billet: int) -> Resultat:
        billet = self._trouver_billet(numero_billet)
        if billet is None:
            return Resultat(False, f"Aucun billet trouvé avec le numéro #{numero_billet}.")
        if billet.statut == "annulé":
            return Resultat(False, f"Le billet #{numero_billet} est déjà annulé.")

        self._compagnie.annuler_billet(billet)
        self._sauvegarder()
        return Resultat(True, f"Billet #{numero_billet} annulé.")

    def liste_billets(self, trajet_id: int = None) -> list:
        """Si trajet_id est fourni, ne retourne que les billets de ce trajet."""
        tous = [b for t in self._compagnie.trajets for b in t.billets]
        if trajet_id is not None:
            return [b for b in tous if b.trajet.id == trajet_id]
        return tous

    def _trouver_billet(self, numero_billet: int):
        for trajet in self._compagnie.trajets:
            for billet in trajet.billets:
                if billet.numero == numero_billet:
                    return billet
        return None

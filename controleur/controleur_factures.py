"""
Module controleur_factures.py

Lien entre la Vue et le Modèle pour la consultation des factures et des
rapports de revenus. Contrôleur en lecture seule : il ne modifie jamais
directement les données (les factures sont créées automatiquement par
CompagnieTransport.reserver_billet()), donc pas de sauvegarde ici.
"""

from .resultat import Resultat


class ControleurFactures:
    """Contrôleur dédié à la consultation des factures et des rapports financiers."""

    def __init__(self, compagnie, sauvegarder_callback):
        self._compagnie = compagnie
        self._sauvegarder = sauvegarder_callback  # gardé pour cohérence, non utilisé pour l'instant

    def liste_factures(self) -> list:
        return self._compagnie.factures

    def obtenir_recu(self, numero_facture: int) -> Resultat:
        facture = next((f for f in self._compagnie.factures if f.numero == numero_facture), None)
        if facture is None:
            return Resultat(False, f"Aucune facture trouvée avec le numéro #{numero_facture}.")
        return Resultat(True, "Reçu généré avec succès.", facture.generer_recu())

    def rapport_revenus(self) -> dict:
        return self._compagnie.generer_rapport_revenus()

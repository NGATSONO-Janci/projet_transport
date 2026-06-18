"""
Module controleur_application.py

Point d'entrée du Contrôleur. Charge la compagnie au démarrage (ou en crée
une neuve si aucune donnée n'existe encore), instancie tous les
sous-contrôleurs spécialisés, et centralise la sauvegarde automatique.

La Vue (Tkinter) ne doit jamais accéder directement au Modèle : elle passe
toujours par une instance de ControleurApplication.
"""

from modele.compagnie import CompagnieTransport
from .controleur_vehicules import ControleurVehicules
from .controleur_chauffeurs import ControleurChauffeurs
from .controleur_trajets import ControleurTrajets
from .controleur_billets import ControleurBillets
from .controleur_factures import ControleurFactures

DOSSIER_DONNEES_DEFAUT = "donnees"


class ControleurApplication:
    """Contrôleur principal : point d'accès unique de la Vue vers le Modèle."""

    def __init__(self, nom_compagnie: str = "Ma Compagnie de Transport",
                 dossier: str = DOSSIER_DONNEES_DEFAUT):
        self._dossier = dossier

        # Recharge automatiquement les données existantes (ou démarre à vide)
        self._compagnie = CompagnieTransport.charger(dossier, nom=nom_compagnie)

        # Chaque sous-contrôleur partage la MÊME instance de compagnie et la
        # même fonction de sauvegarde, pour garantir la cohérence des données.
        self.vehicules = ControleurVehicules(self._compagnie, self.sauvegarder)
        self.chauffeurs = ControleurChauffeurs(self._compagnie, self.sauvegarder)
        self.trajets = ControleurTrajets(self._compagnie, self.sauvegarder)
        self.billets = ControleurBillets(self._compagnie, self.sauvegarder)
        self.factures = ControleurFactures(self._compagnie, self.sauvegarder)

    @property
    def compagnie(self):
        """Accès en lecture seule à la compagnie (utile pour l'affichage du nom, par exemple)."""
        return self._compagnie

    def sauvegarder(self) -> None:
        """
        Sauvegarde automatique : appelée par tous les sous-contrôleurs après
        chaque opération qui modifie les données. La Vue n'a donc jamais à
        s'en préoccuper elle-même.
        """
        self._compagnie.sauvegarder(self._dossier)

    def __str__(self):
        return str(self._compagnie)

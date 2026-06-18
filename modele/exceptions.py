"""
Exceptions personnalisées utilisées dans toute l'application.

Démontre la gestion d'exceptions orientée objet : on définit nos propres
classes d'erreurs métier, plus précises que les exceptions génériques de Python.
"""


class CapaciteDepasseeException(Exception):
    """Levée quand on tente de réserver plus de places que la capacité du véhicule."""
    pass


class PermisIncompatibleException(Exception):
    """Levée quand le type de permis du chauffeur n'est pas compatible avec le véhicule."""
    pass


class VehiculeIndisponibleException(Exception):
    """Levée quand on tente d'utiliser un véhicule qui n'est pas disponible (déjà en trajet ou en maintenance)."""
    pass


class ChauffeurIndisponibleException(Exception):
    """Levée quand on tente d'affecter un chauffeur déjà occupé sur un autre trajet."""
    pass

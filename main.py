from modele.vehicule import Voiture, Moto, Bus, Camion, Vehicule
from modele.chauffeur import Chauffeur
from modele.passager import Passager
from modele.compagnie import CompagnieTransport
from modele.exceptions import (
    CapaciteDepasseeException,
    PermisIncompatibleException,
    VehiculeIndisponibleException,
)
from controleur import ControleurApplication
from vue.vue_principale import VuePrincipale


def ligne(titre):
    print("\n" + "=" * 60)
    print(titre)
    print("=" * 60)


def main():
    # 1. Contrôleur : charge les données JSON (ou démarre à vide)
    controleur = ControleurApplication(
        nom_compagnie="Transport Express CG",
        dossier="donnees"
    )

    # 2. Vue : fenêtre principale Tkinter
    app = VuePrincipale(controleur)
    app.mainloop()

if __name__ == "__main__":
    main()

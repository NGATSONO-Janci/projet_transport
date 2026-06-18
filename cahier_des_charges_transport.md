# Cahier des charges
## Système de Gestion d'une Compagnie de Transport Routier

---

## 1. Objectif du projet

Développer une application desktop en Python permettant de gérer une compagnie de transport routier (voitures, bus, motos, camions), incluant la gestion de la flotte, des chauffeurs, des trajets, la réservation de billets passagers et la facturation.

Le projet a un objectif pédagogique : mettre en pratique l'ensemble des concepts de la Programmation Orientée Objet (encapsulation, héritage, polymorphisme, abstraction) au sein d'une architecture **MVC** (Modèle - Vue - Contrôleur), avec persistance des données en **JSON** et une interface graphique **Tkinter**.

---

## 2. Périmètre fonctionnel

### 2.1 Gestion de la flotte de véhicules
- Ajouter / modifier / supprimer un véhicule (Voiture, Bus, Moto, Camion)
- Afficher la liste des véhicules avec leurs caractéristiques
- Suivre l'état d'un véhicule (disponible, en trajet, en maintenance)

### 2.2 Gestion des chauffeurs
- Ajouter / modifier / supprimer un chauffeur
- Affecter un chauffeur à un véhicule (vérification : permis valide pour le type de véhicule)
- Consulter la disponibilité d'un chauffeur

### 2.3 Gestion des trajets
- Créer un trajet (ville de départ, ville d'arrivée, distance, véhicule, chauffeur, date)
- Calculer automatiquement le coût du trajet selon le type de véhicule
- Clôturer un trajet (libère le véhicule et le chauffeur)

### 2.4 Réservation de billets (passagers)
- Enregistrer un passager
- Réserver une place sur un trajet (avec vérification de la capacité du véhicule)
- Générer un billet (numéro, prix, trajet associé)
- Annuler une réservation

### 2.5 Facturation
- Générer une facture pour un billet ou un trajet
- Calculer le revenu total par trajet / par véhicule / global
- Historique des factures

### 2.6 Persistance des données
- Sauvegarde automatique en fichiers JSON (véhicules, chauffeurs, trajets, passagers, factures)
- Chargement des données au démarrage de l'application

---

## 3. Architecture technique (MVC)

```
projet_transport/
│
├── main.py                     # Point d'entrée de l'application
│
├── modele/                     # MODELE (logique métier + POO)
│   ├── __init__.py
│   ├── vehicule.py             # Classe abstraite Vehicule + sous-classes
│   ├── chauffeur.py            # Classe Chauffeur
│   ├── passager.py             # Classe Passager
│   ├── trajet.py                # Classe Trajet
│   ├── billet.py                # Classe Billet
│   ├── facture.py               # Classe Facture
│   ├── compagnie.py             # Classe CompagnieTransport (agrège tout)
│   └── exceptions.py            # Exceptions personnalisées
│
├── vue/                         # VUE (Tkinter)
│   ├── __init__.py
│   ├── vue_principale.py        # Fenêtre principale / menu
│   ├── vue_vehicules.py         # Écran gestion véhicules
│   ├── vue_chauffeurs.py        # Écran gestion chauffeurs
│   ├── vue_trajets.py           # Écran gestion trajets
│   ├── vue_billets.py           # Écran réservation billets
│   └── vue_factures.py          # Écran facturation / rapports
│
├── controleur/                  # CONTROLEUR
│   ├── __init__.py
│   ├── controleur_vehicules.py
│   ├── controleur_chauffeurs.py
│   ├── controleur_trajets.py
│   ├── controleur_billets.py
│   └── controleur_factures.py
│
├── donnees/                      # Persistance JSON
│   ├── vehicules.json
│   ├── chauffeurs.json
│   ├── trajets.json
│   ├── passagers.json
│   └── factures.json
│
└── utils/
    ├── __init__.py
    └── gestion_json.py          # Fonctions génériques de lecture/écriture JSON
```

**Principe MVC appliqué :**
- **Modèle** : ne connaît rien à Tkinter, contient uniquement la logique métier et les classes POO.
- **Vue** : ne contient aucune logique métier, uniquement l'affichage et la capture des interactions utilisateur. Délègue tout au contrôleur.
- **Contrôleur** : fait le lien entre la vue et le modèle, orchestre les actions (créer un trajet, réserver un billet, etc.) et déclenche la sauvegarde JSON.

---

## 4. Modélisation des classes (Modèle)

### 4.1 Classe abstraite `Vehicule`
Attributs (privés/encapsulés) :
- `_immatriculation`, `_marque`, `_modele`, `_capacite`, `_vitesse_max`, `_etat` (disponible/en trajet/maintenance)

Méthodes abstraites :
- `calculer_cout_trajet(distance)` → chaque sous-classe a sa propre formule
- `afficher_info()`

Méthodes communes :
- `changer_etat(nouvel_etat)`, propriétés `@property` pour accès contrôlé

### 4.2 Sous-classes (héritage + polymorphisme)
| Classe | Spécificités |
|---|---|
| `Voiture(Vehicule)` | capacité réduite, tarif au km standard |
| `Bus(Vehicule)` | grande capacité, tarif par passager |
| `Moto(Vehicule)` | capacité 1-2 personnes, tarif réduit |
| `Camion(Vehicule)` | transport de marchandises, tarif au poids/volume (pas de passagers) |

### 4.3 Classe `Chauffeur`
- `_nom`, `_numero_permis`, `_type_permis` (A, B, C, D selon véhicule autorisé), `_disponible`
- Méthode `peut_conduire(vehicule)` → vérifie la compatibilité du permis

### 4.4 Classe `Passager`
- `_nom`, `_telephone`, liste de billets réservés

### 4.5 Classe `Trajet`
- `_ville_depart`, `_ville_arrivee`, `_distance`, `_date`, `_vehicule`, `_chauffeur`, `_liste_passagers`, `_statut`
- Méthode `calculer_revenu_total()`

### 4.6 Classe `Billet`
- `_numero`, `_trajet`, `_passager`, `_prix`, `_statut` (réservé/annulé)

### 4.7 Classe `Facture`
- `_numero`, `_billet_ou_trajet`, `_montant`, `_date`
- Méthode `generer_recu()`

### 4.8 Classe `CompagnieTransport` (composition)
- Agrège des listes de `Vehicule`, `Chauffeur`, `Trajet`, `Passager`, `Facture`
- Méthodes de haut niveau : `ajouter_vehicule()`, `affecter_chauffeur()`, `creer_trajet()`, `reserver_billet()`, `generer_rapport_revenus()`

### 4.9 Exceptions personnalisées (`exceptions.py`)
- `CapaciteDepasseeException`
- `PermisIncompatibleException`
- `VehiculeIndisponibleException`

---

## 5. Concepts POO démontrés — récapitulatif

| Concept | Application concrète |
|---|---|
| **Encapsulation** | Attributs privés avec `_` + `@property`/`@setter` validant les données (ex: capacité > 0) |
| **Abstraction** | `Vehicule` est une classe abstraite (`ABC`, `@abstractmethod`), jamais instanciée directement |
| **Héritage** | `Voiture`, `Bus`, `Moto`, `Camion` héritent de `Vehicule` |
| **Polymorphisme** | `calculer_cout_trajet()` appelée de façon identique sur tous les véhicules mais avec un comportement différent selon la sous-classe |
| **Composition/Agrégation** | `Trajet` contient un `Vehicule` + un `Chauffeur` ; `CompagnieTransport` contient tout |
| **Gestion d'exceptions** | Exceptions personnalisées levées lors de réservations invalides |

---

## 6. Structure des fichiers JSON (exemple)

**`vehicules.json`**
```json
[
  {
    "type": "Bus",
    "immatriculation": "CG-1234-AB",
    "marque": "Mercedes",
    "capacite": 50,
    "vitesse_max": 100,
    "etat": "disponible"
  }
]
```

**`trajets.json`**
```json
[
  {
    "id": 1,
    "ville_depart": "Pointe-Noire",
    "ville_arrivee": "Brazzaville",
    "distance": 510,
    "immatriculation_vehicule": "CG-1234-AB",
    "chauffeur": "Jean Mabiala",
    "statut": "en cours"
  }
]
```

---

## 7. Interface Tkinter — écrans prévus

1. **Menu principal** : navigation vers les différents modules
2. **Gestion véhicules** : tableau (Treeview) + formulaire d'ajout/modification
3. **Gestion chauffeurs** : tableau + formulaire
4. **Gestion trajets** : création de trajet avec sélection véhicule/chauffeur disponibles
5. **Réservation billets** : sélection trajet + infos passager + génération billet
6. **Facturation/Rapports** : liste des factures + revenu total

---

## 8. Étapes de développement suggérées

1. Créer les classes du modèle (`Vehicule` et sous-classes, `Chauffeur`, etc.) et les tester en console
2. Implémenter `gestion_json.py` (lecture/écriture générique)
3. Implémenter `CompagnieTransport` (logique métier complète)
4. Construire les vues Tkinter (écran par écran)
5. Connecter chaque vue à son contrôleur
6. Tests d'intégration (ajout véhicule → création trajet → réservation → facture)
7. Finalisation (gestion des erreurs, interface soignée)

---

## 9. Livrables attendus

- Code source complet (structure MVC ci-dessus)
- Fichiers JSON de données
- Rapport/documentation expliquant l'usage de chaque concept POO
- Application fonctionnelle avec interface Tkinter

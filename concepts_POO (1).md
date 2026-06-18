# Concepts de la Programmation Orientée Objet (POO)
## Appliqués au Système de Gestion de Transport

---

## Introduction

Ce document présente tous les concepts de la **Programmation Orientée Objet** mis en œuvre dans le projet de gestion de compagnie de transport routier. Chaque concept est expliqué, illustré par un extrait de code tiré directement du projet, et accompagné d'une explication pédagogique.

---

## 1. La Classe et l'Objet

Une **classe** est un modèle (ou "plan") qui décrit la structure et le comportement d'un type d'objet. Un **objet** est une instance concrète créée à partir de ce modèle.

```python
# Définition de la classe (le modèle)
class Chauffeur:
    def __init__(self, nom, numero_permis, type_permis):
        self._nom = nom
        self._numero_permis = numero_permis
        self._type_permis = type_permis

# Création d'un objet (une instance concrète)
jean = Chauffeur("Jean Mabiala", "P001", "D")
paul = Chauffeur("Paul Nkounkou", "P002", "B")
```

`jean` et `paul` sont deux **objets** distincts, tous les deux créés à partir du même modèle `Chauffeur`. Chacun possède ses propres données.

---

## 2. Le Constructeur `__init__`

La méthode `__init__` est le **constructeur** de la classe. Elle est appelée automatiquement à la création de chaque objet et initialise ses attributs.

```python
class Passager:
    def __init__(self, nom: str, telephone: str):
        self._nom = nom          # attribut initialisé à la création
        self._telephone = telephone
        self._billets = []       # liste vide prête à recevoir des billets
```

Dès qu'on écrit `Passager("Alice", "06-111")`, Python appelle automatiquement `__init__` avec les arguments fournis.

---

## 3. L'Encapsulation

L'**encapsulation** consiste à protéger les données internes d'un objet en les rendant privées, et à contrôler leur accès via des méthodes. En Python, le préfixe `_` signale qu'un attribut est privé (convention).

```python
class Vehicule(ABC):
    def __init__(self, immatriculation, capacite):
        self._immatriculation = immatriculation  # attribut privé (protégé)
        self._capacite = capacite
        self._etat = "disponible"
```

L'attribut `_etat` ne doit pas être modifié directement depuis l'extérieur sans validation. C'est là qu'intervient le décorateur `@property`.

### Le décorateur `@property`

`@property` transforme une méthode en **attribut calculé en lecture seule**. Il permet d'accéder à une valeur privée proprement, sans exposer l'attribut directement.

```python
@property
def etat(self):
    return self._etat   # on lit _etat via une méthode, comme si c'était un attribut
```

Usage :
```python
print(bus.etat)   # affiche "disponible" — appelle la méthode, mais sans parenthèses
```

### Le décorateur `@etat.setter`

Le **setter** permet de modifier un attribut privé tout en y ajoutant une **validation**. Si la valeur fournie est invalide, on lève une erreur avant de modifier quoi que ce soit.

```python
ETATS_VALIDES = {"disponible", "en trajet", "maintenance"}

@etat.setter
def etat(self, nouvel_etat: str):
    if nouvel_etat not in self.ETATS_VALIDES:
        raise ValueError(f"État invalide : '{nouvel_etat}'")
    self._etat = nouvel_etat   # modification acceptée seulement si valide
```

Usage :
```python
bus.etat = "maintenance"   # OK — appelle le setter
bus.etat = "casse"         # ValueError levée automatiquement
```

> **Résumé encapsulation** : les données sont protégées, l'accès est contrôlé, les erreurs sont détectées tôt.

---

## 4. L'Abstraction

L'**abstraction** consiste à définir une **classe abstraite** qui représente un concept général (ici `Vehicule`), sans jamais pouvoir être instanciée directement. Elle impose un contrat : toute sous-classe **doit** implémenter les méthodes abstraites.

```python
from abc import ABC, abstractmethod

class Vehicule(ABC):   # ABC = Abstract Base Class

    @abstractmethod
    def calculer_cout_trajet(self, distance: float) -> float:
        raise NotImplementedError   # les sous-classes DOIVENT redéfinir cette méthode

    @abstractmethod
    def type_vehicule(self) -> str:
        raise NotImplementedError
```

Si on essaie d'instancier `Vehicule` directement, Python refuse :

```python
v = Vehicule("CG-001", "Toyota", "Corolla", 4, 120)
# TypeError: Can't instantiate abstract class Vehicule
# with abstract methods calculer_cout_trajet, type_vehicule
```

> **Résumé abstraction** : on définit le "quoi faire" (l'interface), mais pas le "comment". Chaque sous-classe fournit son propre "comment".

---

## 5. L'Héritage

L'**héritage** permet à une classe enfant de réutiliser et d'étendre le code d'une classe parente. Dans le projet, `Voiture`, `Moto`, `Bus` et `Camion` héritent toutes de `Vehicule`.

```python
class Bus(Vehicule):   # Bus hérite de Vehicule
    TARIF_KM = 50

    def __init__(self, immatriculation, marque, modele, vitesse_max=100, capacite=50):
        super().__init__(immatriculation, marque, modele, capacite, vitesse_max)
        # super() appelle le __init__ de Vehicule — pas besoin de tout réécrire

    def calculer_cout_trajet(self, distance: float) -> float:
        return distance * self.TARIF_KM   # implémentation propre au Bus

    def type_vehicule(self) -> str:
        return "Bus"
```

`super().__init__(...)` appelle le constructeur de la classe parente `Vehicule`, ce qui évite de dupliquer le code d'initialisation des attributs communs (`_immatriculation`, `_marque`, etc.).

### Héritage multi-niveaux

Toutes les sous-classes héritent également de toutes les méthodes concrètes de `Vehicule` (comme `afficher_info()`, `verifier_capacite()`, `to_dict()`) sans avoir à les réécrire.

```python
bus = Bus("CG-1234-AB", "Mercedes", "Sprinter")
print(bus.afficher_info())
# [Bus] Mercedes Sprinter (CG-1234-AB) - Capacité: 50 - Vitesse max: 100 km/h - État: disponible
# afficher_info() est définie dans Vehicule, mais fonctionne parfaitement sur Bus
```

> **Résumé héritage** : le code commun est écrit une seule fois dans la classe parente. Les enfants en héritent automatiquement et n'ajoutent que ce qui leur est spécifique.

---

## 6. Le Polymorphisme

Le **polymorphisme** signifie qu'on peut appeler la **même méthode** sur des objets de types différents, et obtenir un **comportement différent** selon le type réel de l'objet.

Dans le projet, chaque véhicule calcule le coût d'un trajet différemment, mais on les appelle tous de la même façon :

```python
vehicules = [
    Bus("CG-001", "Mercedes", "Sprinter"),
    Voiture("CG-002", "Toyota", "Corolla"),
    Moto("CG-003", "Yamaha", "YBR"),
    Camion("CG-004", "Volvo", "FH16"),
]

for v in vehicules:
    cout = v.calculer_cout_trajet(100)   # même appel pour tous
    print(f"{v.type_vehicule():10s} -> {cout} FCFA")

# Bus        -> 5000 FCFA
# Voiture    -> 15000 FCFA
# Moto       -> 7500 FCFA
# Camion     -> 20000 FCFA
```

Le même code `v.calculer_cout_trajet(100)` produit des résultats différents selon que `v` est un `Bus`, une `Voiture`, une `Moto` ou un `Camion`. Python choisit automatiquement la bonne version de la méthode au moment de l'exécution.

> **Résumé polymorphisme** : un seul code générique fonctionne avec tous les types de véhicules, présents et futurs. Si on ajoute un jour une classe `Train`, elle s'intègre sans modifier la boucle.

---

## 7. La Composition et l'Agrégation

### Composition

La **composition** est une relation "contient" forte : un objet possède un autre objet, et si l'objet principal est détruit, les objets contenus le sont aussi. Dans le projet, un `Trajet` contient des `Billet` — sans trajet, pas de billets.

```python
class Trajet:
    def __init__(self, ville_depart, ville_arrivee, distance, vehicule, chauffeur):
        self._vehicule = vehicule     # référence vers un objet Vehicule
        self._chauffeur = chauffeur   # référence vers un objet Chauffeur
        self._billets = []            # liste de Billet (composition forte)
```

### Agrégation

L'**agrégation** est une relation "contient" plus souple : la classe `CompagnieTransport` regroupe des véhicules, des chauffeurs, des trajets — mais ces objets peuvent exister indépendamment.

```python
class CompagnieTransport:
    def __init__(self, nom: str):
        self._vehicules = []    # agrégation : liste d'objets Vehicule
        self._chauffeurs = []   # agrégation : liste d'objets Chauffeur
        self._trajets = []
        self._factures = []
```

> **Résumé** : la composition et l'agrégation permettent de modéliser des relations entre objets du monde réel (un trajet a un véhicule, une compagnie a des chauffeurs, etc.).

---

## 8. Les Méthodes Spéciales (Surcharge d'opérateurs)

Python permet de **redéfinir le comportement des opérateurs** (`==`, `<`, etc.) et des fonctions natives (`str()`, `repr()`) en implémentant des méthodes spéciales (dites "dunder methods" car entourées de doubles underscores).

### `__str__` — représentation textuelle

```python
class Chauffeur:
    def __str__(self):
        statut = "disponible" if self._disponible else "occupé"
        return f"{self._nom} (permis {self._type_permis}) - {statut}"

jean = Chauffeur("Jean Mabiala", "P001", "D")
print(jean)   # Jean Mabiala (permis D) - disponible
```

### `__eq__` — comparaison d'égalité

```python
class Vehicule(ABC):
    def __eq__(self, other):
        if not isinstance(other, Vehicule):
            return NotImplemented
        return self._immatriculation == other._immatriculation
        # deux véhicules sont "égaux" s'ils ont la même immatriculation

bus1 = Bus("CG-001", "Mercedes", "Sprinter")
bus2 = Bus("CG-001", "Renault", "Master")
print(bus1 == bus2)   # True (même immatriculation)
```

### `__lt__` — comparaison d'ordre (pour le tri)

```python
class Vehicule(ABC):
    def __lt__(self, other):
        return self._vitesse_max < other._vitesse_max

vehicules = [bus1, voiture1, moto1]
vehicules_tries = sorted(vehicules)   # tri automatique par vitesse max
```

> **Résumé** : les méthodes spéciales permettent à nos objets de se comporter comme des types natifs Python (comparables, affichables, triables).

---

## 9. Les Méthodes de Classe et Méthodes Statiques

### `@classmethod` — méthode de classe

Une méthode de classe reçoit la **classe elle-même** (via `cls`) plutôt qu'une instance. Elle est partagée par toutes les instances et peut accéder aux attributs de classe.

```python
class Vehicule(ABC):
    _compteur_vehicules = 0   # attribut de classe : partagé par toutes les instances

    def __init__(self, ...):
        Vehicule._compteur_vehicules += 1   # incrémenté à chaque création

    @classmethod
    def compter_total(cls) -> int:
        return cls._compteur_vehicules   # retourne le compteur global

# Utilisation
Bus("CG-001", ...)
Voiture("CG-002", ...)
print(Vehicule.compter_total())   # 2 — sans avoir besoin d'une instance précise
```

Les `@classmethod` sont aussi utilisés comme **constructeurs alternatifs** (méthodes `depuis_dict`) pour recréer un objet depuis des données JSON :

```python
class Chauffeur:
    @classmethod
    def depuis_dict(cls, d: dict) -> "Chauffeur":
        chauffeur = cls(d["nom"], d["numero_permis"], d["type_permis"])
        chauffeur.disponible = d["disponible"]
        return chauffeur   # construit un Chauffeur depuis un dictionnaire

# Utilisation
donnees = {"nom": "Jean", "numero_permis": "P001", "type_permis": "D", "disponible": True}
jean = Chauffeur.depuis_dict(donnees)   # constructeur alternatif
```

> **Résumé** : `@classmethod` permet d'agir sur la classe entière plutôt que sur une instance, utile pour les compteurs, les fabriques, et les constructeurs alternatifs.

---

## 10. Les Exceptions Personnalisées

Les **exceptions personnalisées** permettent de définir des erreurs métier précises et significatives, bien plus parlantes que les exceptions génériques de Python (`ValueError`, `Exception`).

```python
# Définition (dans exceptions.py)
class CapaciteDepasseeException(Exception):
    pass

class PermisIncompatibleException(Exception):
    pass

class VehiculeIndisponibleException(Exception):
    pass
```

Utilisation dans la logique métier :

```python
class Vehicule(ABC):
    def verifier_capacite(self, nombre_unites: int):
        if nombre_unites > self._capacite:
            raise CapaciteDepasseeException(
                f"Capacité dépassée : {nombre_unites} demandé(s), "
                f"{self._capacite} disponible(s)."
            )

class Chauffeur:
    def affecter_vehicule(self, vehicule):
        if not self.peut_conduire(vehicule):
            raise PermisIncompatibleException(
                f"{self._nom} a un permis {self._type_permis}, "
                f"mais un permis {permis_necessaire} est requis."
            )
```

Capture dans le contrôleur :

```python
try:
    trajet = compagnie.creer_trajet("Pointe-Noire", "Brazzaville", 510, bus, paul)
except PermisIncompatibleException as e:
    print(f"Erreur : {e}")   # message clair et précis
except VehiculeIndisponibleException as e:
    print(f"Erreur : {e}")
```

> **Résumé** : les exceptions personnalisées rendent les erreurs lisibles, faciles à attraper précisément, et documentent implicitement les règles métier du programme.

---

## 11. Le Pattern Factory (Fabrique)

Le **pattern Factory** est un patron de conception qui centralise la création d'objets. Plutôt que de multiplier les `if/elif` partout dans le code, on délègue la construction à une fonction ou classe dédiée.

Dans le projet, il est utilisé pour recréer le bon type de véhicule à partir d'un dictionnaire JSON :

```python
# Dictionnaire de correspondance type → classe (la "fabrique")
TYPES_VEHICULES = {
    "Voiture": Voiture,
    "Moto": Moto,
    "Bus": Bus,
    "Camion": Camion,
}

def creer_vehicule_depuis_dict(d: dict) -> Vehicule:
    classe = TYPES_VEHICULES.get(d["type"])   # on récupère la bonne classe
    if classe is None:
        raise ValueError(f"Type inconnu : '{d['type']}'")
    return classe(                            # on instancie dynamiquement
        immatriculation=d["immatriculation"],
        marque=d["marque"],
        modele=d["modele"],
        vitesse_max=d["vitesse_max"],
        capacite=d["capacite"],
    )
```

Usage :
```python
donnees = {"type": "Bus", "immatriculation": "CG-001", ...}
vehicule = creer_vehicule_depuis_dict(donnees)
# Retourne automatiquement un objet Bus, sans if/elif dans le code appelant
```

> **Résumé** : la fabrique crée des objets de manière flexible et centralisée. Ajouter un nouveau type de véhicule ne nécessite que d'ajouter une ligne dans `TYPES_VEHICULES`.

---

## 12. L'Architecture MVC (Modèle - Vue - Contrôleur)

### Qu'est-ce que le MVC ?

Le **MVC** est un patron d'architecture logicielle qui divise une application en trois couches indépendantes, chacune ayant une responsabilité précise et unique. L'objectif principal est la **séparation des préoccupations** : chaque partie du code ne fait qu'une seule chose, ce qui rend le projet plus facile à comprendre, à modifier et à maintenir.

```
┌─────────────────────────────────────────────────────────────┐
│                        UTILISATEUR                          │
│              (clique sur un bouton Tkinter)                 │
└──────────────────────────┬──────────────────────────────────┘
                           │ événement (clic, saisie...)
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                      VUE (vue/)                              │
│         Interface graphique Tkinter — aucune logique         │
│   Capture les actions utilisateur → les envoie au Contrôleur │
└──────────────────────────┬───────────────────────────────────┘
                           │ appel de méthode
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                  CONTRÔLEUR (controleur/)                    │
│   Reçoit la demande, valide les données, orchestre l'action  │
│        Appelle le Modèle → retourne un Résultat à la Vue     │
└──────────────────────────┬───────────────────────────────────┘
                           │ appel de méthode métier
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                    MODÈLE (modele/)                          │
│   Classes POO, règles métier, persistance JSON               │
│   Ne connaît ni Tkinter, ni le Contrôleur                    │
└──────────────────────────────────────────────────────────────┘
```

---

### Le Modèle — Le cœur du projet

Le **Modèle** représente les données et la logique métier de l'application. C'est là que vivent toutes les classes POO du projet (`Vehicule`, `Chauffeur`, `Trajet`, `Billet`, `Facture`, `CompagnieTransport`).

**Responsabilités du Modèle :**
- Définir les règles métier (un chauffeur doit avoir le bon permis, un véhicule ne peut pas être sur deux trajets à la fois, etc.)
- Gérer les données (créer, modifier, supprimer des objets)
- Persister les données en JSON via `to_dict()` / `depuis_dict()`
- Lever des exceptions si une règle est violée

**Ce que le Modèle ne fait PAS :**
- Il ne sait pas que Tkinter existe
- Il ne sait pas comment les données lui parviennent (formulaire, ligne de commande, API...)
- Il ne formate jamais de message pour l'utilisateur final

```python
# Exemple : CompagnieTransport (modele/compagnie.py)
# Le Modèle applique la règle métier et lève une exception si besoin.
# Il ne sait pas comment cette erreur sera affichée à l'écran.

def creer_trajet(self, ville_depart, ville_arrivee, distance, vehicule, chauffeur):
    # Trajet() vérifie les règles : véhicule disponible ? permis valide ?
    # Si non → exception levée (PermisIncompatibleException, etc.)
    trajet = Trajet(ville_depart, ville_arrivee, distance, vehicule, chauffeur)
    self._trajets.append(trajet)
    return trajet
```

**Importance du Modèle :** C'est la partie la plus stable du projet. On peut changer toute l'interface graphique (passer de Tkinter à une interface web, par exemple) sans toucher une seule ligne du Modèle.

---

### La Vue — Ce que l'utilisateur voit

La **Vue** est l'interface graphique construite avec **Tkinter**. Elle présente les données à l'utilisateur et capture ses interactions (clics, saisies de texte, sélections dans des listes).

**Responsabilités de la Vue :**
- Afficher les données (tableaux, cartes, badges de statut)
- Capturer les actions utilisateur (boutons, formulaires)
- Déléguer immédiatement chaque action au Contrôleur
- Afficher le résultat retourné par le Contrôleur (message de succès ou d'erreur)

**Ce que la Vue ne fait PAS :**
- Elle ne contient aucune règle métier
- Elle ne parle jamais directement au Modèle
- Elle ne valide pas les données (c'est le rôle du Contrôleur)

```python
# Exemple : VueVehicules (vue/vue_vehicules.py)
# La Vue se contente d'appeler le Contrôleur et d'afficher le résultat.
# Elle ne sait pas comment un véhicule est créé ni quelles règles s'appliquent.

def _valider(self):
    # 1. Récupère les valeurs brutes du formulaire
    # 2. Les envoie au Contrôleur (sans validation propre)
    res = self._ctrl.vehicules.ajouter_vehicule(
        self._champ_type.valeur,
        self._champ_immat.valeur,
        self._champ_marque.valeur,
        self._champ_modele.valeur,
        self._champ_vitesse.valeur,
        self._champ_capacite.valeur,
    )
    # 3. Affiche simplement le résultat — succès ou erreur
    if res:
        self._callback()                            # ferme le formulaire, rafraîchit le tableau
    else:
        self._label_erreur.config(text=res.message) # affiche le message d'erreur en rouge
```

**Importance de la Vue :** En la séparant du Modèle, on peut modifier entièrement le design (couleurs, disposition, widgets) ou même remplacer Tkinter par une autre technologie, sans risquer de casser la logique métier.

---

### Le Contrôleur — Le chef d'orchestre

Le **Contrôleur** fait le lien entre la Vue et le Modèle. Il reçoit les actions de la Vue (des données brutes, souvent des chaînes de texte issues de formulaires), les valide, appelle les méthodes appropriées du Modèle, et retourne un objet `Resultat` standardisé que la Vue peut afficher directement.

**Responsabilités du Contrôleur :**
- Valider les entrées utilisateur (champs vides, types incorrects, doublons)
- Traduire les exceptions du Modèle en messages compréhensibles pour l'utilisateur
- Déclencher la sauvegarde automatique en JSON après chaque modification
- Retourner un `Resultat` clair (succès/échec + message + objet créé éventuellement)

**Ce que le Contrôleur ne fait PAS :**
- Il ne modifie jamais l'interface graphique directement
- Il ne contient pas de logique métier profonde (c'est le rôle du Modèle)

```python
# Exemple : ControleurVehicules (controleur/controleur_vehicules.py)
# Le Contrôleur valide, appelle le Modèle, capture les exceptions, retourne un Résultat.

def ajouter_vehicule(self, type_vehicule, immatriculation, marque,
                      modele, vitesse_max, capacite) -> Resultat:

    # 1. Validation des entrées (données brutes venant de la Vue)
    if not immatriculation.strip() or not marque.strip():
        return Resultat(False, "L'immatriculation et la marque sont obligatoires.")

    if self._compagnie.trouver_vehicule(immatriculation) is not None:
        return Resultat(False, f"Le véhicule '{immatriculation}' existe déjà.")

    try:
        vitesse_max_val = float(vitesse_max)
        capacite_val    = int(capacite)
    except ValueError:
        return Resultat(False, "La vitesse et la capacité doivent être des nombres.")

    # 2. Appel du Modèle
    try:
        classe = TYPES_VEHICULES[type_vehicule]
        vehicule = classe(immatriculation, marque, modele, vitesse_max_val, capacite_val)
    except ValueError as e:
        return Resultat(False, str(e))

    self._compagnie.ajouter_vehicule(vehicule)

    # 3. Sauvegarde automatique
    self._sauvegarder()

    # 4. Résultat retourné à la Vue
    return Resultat(True, f"Véhicule '{immatriculation}' ajouté avec succès.", vehicule)
```

L'objet `Resultat` est le "langage commun" entre le Contrôleur et la Vue :

```python
class Resultat:
    def __init__(self, succes: bool, message: str, donnee=None):
        self.succes  = succes   # True ou False
        self.message = message  # texte lisible par l'utilisateur
        self.donnee  = donnee   # l'objet créé, si besoin

    def __bool__(self):
        return self.succes  # permet d'écrire : if resultat: ...
```

**Importance du Contrôleur :** Il protège le Modèle des données mal formées et protège la Vue des exceptions techniques. Sans lui, la Vue devrait connaître toutes les règles métier, et le Modèle devrait gérer les mauvaises saisies des utilisateurs.

---

### Flux complet d'une action — Exemple : Ajouter un véhicule

```
1. L'utilisateur remplit le formulaire et clique "Enregistrer"
         │
         ▼
2. [VUE] vue_vehicules.py → _valider()
   Récupère les valeurs brutes du formulaire et appelle :
   res = ctrl.vehicules.ajouter_vehicule("Bus", "CG-001", "Mercedes", "Sprinter", "100", "50")
         │
         ▼
3. [CONTRÔLEUR] controleur_vehicules.py → ajouter_vehicule()
   - Vérifie que les champs ne sont pas vides
   - Vérifie que l'immatriculation n'existe pas déjà
   - Convertit "100" → 100.0  et  "50" → 50  (str → number)
   - Crée l'objet Bus via la fabrique
   - Appelle compagnie.ajouter_vehicule(bus)
   - Déclenche la sauvegarde JSON
   - Retourne Resultat(True, "Véhicule 'CG-001' ajouté avec succès.", bus)
         │
         ▼
4. [MODÈLE] compagnie.py → ajouter_vehicule()
   Ajoute le Bus à la liste interne self._vehicules
         │
         ▼
5. [CONTRÔLEUR] retourne Resultat(True, ...) à la Vue
         │
         ▼
6. [VUE] Vérifie if res: → True
   Ferme le formulaire, rafraîchit le tableau → le nouveau bus apparaît
```

---

### Pourquoi le MVC est important ?

| Sans MVC | Avec MVC |
|---|---|
| La logique métier est mélangée aux boutons Tkinter | Chaque couche a une responsabilité unique |
| Modifier le design casse les règles métier | On peut refaire toute l'interface sans toucher au Modèle |
| Déboguer est difficile (tout est imbriqué) | On teste chaque couche indépendamment |
| Ajouter une fonctionnalité risque de tout casser | On ajoute une méthode dans le Contrôleur + la Vue, le Modèle est stable |
| Code difficile à lire et à expliquer | Architecture claire, chaque fichier a un rôle évident |

> **En résumé :** Le MVC n'est pas une contrainte, c'est une discipline qui rend le projet professionnel, maintenable et évolutif. Dans ce projet, le Modèle peut être testé entièrement en console (cf. `test_modele.py`) **sans lancer Tkinter** — preuve que la séparation est réelle et efficace.

---

## 13. La Persistance JSON et la Sérialisation

Chaque classe du modèle implémente deux méthodes miroir :

- `to_dict()` → transforme l'objet en dictionnaire Python (pour la sauvegarde JSON)
- `depuis_dict()` → recrée un objet depuis un dictionnaire (pour le rechargement)

```python
class Chauffeur:
    def to_dict(self) -> dict:
        return {
            "nom": self._nom,
            "numero_permis": self._numero_permis,
            "type_permis": self._type_permis,
            "disponible": self._disponible,
        }

    @classmethod
    def depuis_dict(cls, d: dict) -> "Chauffeur":
        chauffeur = cls(d["nom"], d["numero_permis"], d["type_permis"])
        chauffeur.disponible = d["disponible"]
        return chauffeur
```

La classe `CompagnieTransport` orchestre la sauvegarde complète :

```python
def sauvegarder(self, dossier="donnees"):
    sauvegarder_json("vehicules.json",  [v.to_dict() for v in self._vehicules])
    sauvegarder_json("chauffeurs.json", [c.to_dict() for c in self._chauffeurs])
    sauvegarder_json("trajets.json",    [t.to_dict() for t in self._trajets])
    # ...
```

Exemple de fichier JSON généré (`vehicules.json`) :
```json
[
  {
    "type": "Bus",
    "immatriculation": "CG-1234-AB",
    "marque": "Mercedes",
    "modele": "Sprinter",
    "capacite": 50,
    "vitesse_max": 100,
    "etat": "disponible"
  }
]
```

> **Résumé** : la sérialisation/désérialisation permet de sauvegarder l'état complet du programme et de le restaurer à l'identique au prochain démarrage.

---

## Tableau récapitulatif

| Concept | Où dans le projet | Fichier(s) |
|---|---|---|
| Classe & Objet | Toutes les classes métier | `modele/*.py` |
| Constructeur `__init__` | Toutes les classes | `modele/*.py` |
| Encapsulation (`_`, `@property`, `@setter`) | `Vehicule`, `Chauffeur`, `Passager`... | `modele/vehicule.py`, `modele/chauffeur.py` |
| Abstraction (`ABC`, `@abstractmethod`) | `Vehicule` | `modele/vehicule.py` |
| Héritage (`super()`) | `Voiture`, `Moto`, `Bus`, `Camion` | `modele/vehicule.py` |
| Polymorphisme | `calculer_cout_trajet()`, `type_vehicule()` | `modele/vehicule.py` |
| Composition / Agrégation | `Trajet`, `CompagnieTransport` | `modele/trajet.py`, `modele/compagnie.py` |
| Méthodes spéciales (`__str__`, `__eq__`, `__lt__`) | `Vehicule`, `Chauffeur` | `modele/vehicule.py`, `modele/chauffeur.py` |
| `@classmethod` | `compter_total()`, `depuis_dict()` | Toutes les classes modèle |
| Exceptions personnalisées | `CapaciteDepasseeException`... | `modele/exceptions.py` |
| Pattern Factory | `creer_vehicule_depuis_dict()` | `modele/vehicule.py` |
| Architecture MVC | Toute la structure du projet | `modele/`, `vue/`, `controleur/` |
| Sérialisation JSON | `to_dict()`, `depuis_dict()` | Toutes les classes + `utils/` |

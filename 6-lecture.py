"""
6-lecture.py
------------
Lecture d'un tableau de contraintes dans un fichier .txt et mise en mémoire.

Format attendu (une ligne par tâche) :
    numero_tache  duree  predecesseur1  predecesseur2 ...
Les N tâches doivent être numérotées de 1 à N.

En mémoire, le tableau est stocké dans deux dictionnaires :
    durees[tache]         -> durée de la tâche
    predecesseurs[tache]  -> liste des prédécesseurs de la tâche
"""

import importlib

affichage = importlib.import_module("6-affichage")
afficher = affichage.afficher


def lire_tableau_contraintes(chemin_fichier):
    """
    Lit le fichier et renvoie le couple (durees, predecesseurs).

    La lecture est tolérante : lignes vides, espaces multiples, tabulations
    et fins de ligne Windows (\\r\\n) sont acceptés, car split() découpe
    sur n'importe quel blanc.
    En cas de fichier mal formé, on lève une ValueError avec un message
    clair en français (le programme principal l'affiche et revient au menu).
    """
    durees = {}
    predecesseurs = {}

    # "utf-8-sig" ignore un éventuel BOM ajouté par certains éditeurs Windows
    with open(chemin_fichier, "r", encoding="utf-8-sig") as fichier:
        lignes = fichier.readlines()

    numero_ligne = 0
    for ligne in lignes:
        numero_ligne = numero_ligne + 1
        morceaux = ligne.split()

        # Ligne vide (ou seulement des espaces) : on l'ignore
        if len(morceaux) == 0:
            continue

        # Conversion de chaque morceau en nombre entier
        nombres = []
        for morceau in morceaux:
            try:
                nombres.append(int(morceau))
            except ValueError:
                raise ValueError("Ligne " + str(numero_ligne) + " : '" + morceau
                                 + "' n'est pas un nombre entier.")

        if len(nombres) < 2:
            raise ValueError("Ligne " + str(numero_ligne)
                             + " : il faut au moins un numéro de tâche et une durée.")

        tache = nombres[0]
        duree = nombres[1]

        if tache in durees:
            raise ValueError("Ligne " + str(numero_ligne) + " : la tâche " + str(tache)
                             + " est définie plusieurs fois.")

        # Les nombres suivants sont les prédécesseurs (on ignore les doublons)
        liste_predecesseurs = []
        for predecesseur in nombres[2:]:
            if predecesseur not in liste_predecesseurs:
                liste_predecesseurs.append(predecesseur)

        durees[tache] = duree
        predecesseurs[tache] = liste_predecesseurs

    # Vérifications globales
    nombre_taches = len(durees)
    if nombre_taches == 0:
        raise ValueError("Le fichier ne contient aucune tâche.")

    # Les tâches doivent être exactement 1, 2, ..., N
    for tache in range(1, nombre_taches + 1):
        if tache not in durees:
            raise ValueError("Les tâches doivent être numérotées de 1 à " + str(nombre_taches)
                             + " : la tâche " + str(tache) + " est absente.")

    # Chaque prédécesseur doit être une tâche existante
    for tache in range(1, nombre_taches + 1):
        for predecesseur in predecesseurs[tache]:
            if predecesseur < 1 or predecesseur > nombre_taches:
                raise ValueError("La tâche " + str(tache) + " a pour prédécesseur "
                                 + str(predecesseur) + ", qui n'existe pas.")

    return durees, predecesseurs


def afficher_tableau_contraintes(durees, predecesseurs):
    """Affiche le tableau de contraintes tel qu'il est stocké en mémoire."""
    lignes = []
    for tache in range(1, len(durees) + 1):
        lignes.append([str(tache),
                       str(durees[tache]),
                       affichage.liste_en_texte(predecesseurs[tache])])
    afficher("Nombre de tâches : " + str(len(durees)))
    afficher()
    affichage.afficher_tableau(["Tâche", "Durée", "Prédécesseurs"], lignes)

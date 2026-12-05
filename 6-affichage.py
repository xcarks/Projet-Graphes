"""
6-affichage.py
--------------
Fonctions d'affichage du projet d'ordonnancement (équipe 6).

Tout ce qui est affiché à l'écran pendant le traitement d'un tableau de
contraintes doit AUSSI être écrit dans un fichier de trace (.txt).
Pour être sûr que l'écran et la trace soient identiques, on n'utilise
jamais print() directement dans les autres fichiers : on appelle toujours
la fonction afficher() définie ici, qui fait les deux en même temps.
"""

# Fichier de trace actuellement ouvert (None si aucune trace n'est en cours).
# C'est une variable globale du module : tous les autres fichiers qui
# appellent afficher() écrivent donc dans le même fichier de trace.
fichier_trace = None


def ouvrir_trace(chemin_trace):
    """Ouvre (ou écrase) le fichier de trace dans lequel afficher() va écrire."""
    global fichier_trace
    fichier_trace = open(chemin_trace, "w", encoding="utf-8")


def fermer_trace():
    """Ferme le fichier de trace en cours (s'il y en a un)."""
    global fichier_trace
    if fichier_trace is not None:
        fichier_trace.close()
        fichier_trace = None


def afficher(texte=""):
    """
    Affiche une ligne à l'écran ET l'écrit dans le fichier de trace.
    C'est la seule fonction d'affichage utilisée pendant le traitement
    d'une table : écran et trace sont donc forcément identiques.
    """
    print(texte)
    if fichier_trace is not None:
        fichier_trace.write(texte + "\n")


def afficher_titre(titre):
    """Affiche un titre de section encadré par des lignes de '='."""
    afficher()
    afficher("=" * 70)
    afficher(titre)
    afficher("=" * 70)


def formater_ligne(cellules, largeurs):
    """
    Construit une ligne de tableau : chaque cellule est alignée à droite
    sur la largeur de sa colonne, et les colonnes sont séparées par ' | '.
    """
    morceaux = []
    for numero_colonne in range(len(cellules)):
        morceaux.append(cellules[numero_colonne].rjust(largeurs[numero_colonne]))
    return " | ".join(morceaux)


def afficher_tableau(entetes, lignes):
    """
    Affiche un tableau aligné.
    - entetes : liste des titres de colonnes (chaînes) ;
    - lignes  : liste de lignes, chaque ligne étant une liste de chaînes.
    La largeur de chaque colonne est la longueur du plus long texte de la
    colonne (titre compris), ce qui garantit un bon alignement même avec
    des nombres à 2 ou 3 chiffres.
    """
    # 1) Calcul de la largeur de chaque colonne
    largeurs = []
    for numero_colonne in range(len(entetes)):
        largeur = len(entetes[numero_colonne])
        for ligne in lignes:
            if len(ligne[numero_colonne]) > largeur:
                largeur = len(ligne[numero_colonne])
        largeurs.append(largeur)

    # 2) Ligne de séparation sous les titres (des '-' et des '+')
    morceaux_separation = []
    for largeur in largeurs:
        morceaux_separation.append("-" * largeur)
    separation = "-+-".join(morceaux_separation)

    # 3) Affichage
    afficher(formater_ligne(entetes, largeurs))
    afficher(separation)
    for ligne in lignes:
        afficher(formater_ligne(ligne, largeurs))


def liste_en_texte(liste_nombres):
    """Transforme une liste de nombres en texte '1 2 3' (ou 'Aucun' si vide)."""
    if len(liste_nombres) == 0:
        return "Aucun"
    morceaux = []
    for nombre in liste_nombres:
        morceaux.append(str(nombre))
    return " ".join(morceaux)

"""
6-main.py
---------
Programme principal du projet d'ordonnancement (SM501, équipe 6).

Utilisation :
    python3 6-main.py                  -> mode interactif (menu en boucle)
    python3 6-main.py --tous           -> traite toutes les tables des dossiers
                                          par défaut et génère les traces
    python3 6-main.py --tous DOSSIER   -> traite toutes les tables d'un dossier
    python3 6-main.py FICHIER.txt ...  -> traite seulement les fichiers donnés

Pour chaque table, tout l'affichage est aussi écrit dans
traces/6-trace-<nom de la table>.txt.
"""

import sys
import os
import importlib

# On évite la création du dossier __pycache__ (fichier généré à ne pas rendre).
sys.dont_write_bytecode = True

# Les noms de fichiers commencent par "6-" (préfixe d'équipe imposé). Un tel
# nom n'est pas un identifiant Python valide, donc on ne peut pas écrire
# "import 6-lecture" : on utilise importlib.import_module, qui fait la même
# chose à partir du nom du fichier sous forme de chaîne.
affichage = importlib.import_module("6-affichage")
lecture = importlib.import_module("6-lecture")
graphe = importlib.import_module("6-graphe")
verification = importlib.import_module("6-verification")
calendriers = importlib.import_module("6-calendriers")
afficher = affichage.afficher

# Dossiers utilisés (chemins calculés à partir de l'emplacement de ce fichier,
# pour que le programme marche quel que soit le dossier courant).
DOSSIER_PROGRAMME = os.path.dirname(os.path.abspath(__file__))
DOSSIERS_TABLES = [
    os.path.join(DOSSIER_PROGRAMME, "FICHIERS TEST-20261123"),
    os.path.join(DOSSIER_PROGRAMME, "tests_perso"),
]
DOSSIER_TRACES = os.path.join(DOSSIER_PROGRAMME, "traces")


# ----------------------------------------------------------------------
# Gestion des fichiers
# ----------------------------------------------------------------------

def cle_de_tri(nom_fichier):
    """
    Clé de tri "naturel" : 'table 2.txt' doit venir avant 'table 10.txt'.
    On sépare le texte (sans les chiffres) et le nombre formé par les chiffres.
    """
    texte = ""
    chiffres = ""
    for caractere in nom_fichier:
        if caractere.isdigit():
            chiffres = chiffres + caractere
        else:
            texte = texte + caractere
    if chiffres == "":
        nombre = 0
    else:
        nombre = int(chiffres)
    return (texte, nombre)


def lister_fichiers_tables(dossiers):
    """Renvoie la liste des chemins des fichiers .txt contenus dans les dossiers donnés."""
    chemins = []
    for dossier in dossiers:
        if not os.path.isdir(dossier):
            continue
        noms = []
        for nom in os.listdir(dossier):
            if nom.lower().endswith(".txt"):
                noms.append(nom)
        noms.sort(key=cle_de_tri)
        for nom in noms:
            chemins.append(os.path.join(dossier, nom))
    return chemins


def nom_fichier_trace(chemin_table):
    """
    Nom du fichier de trace associé à une table :
    'table 1.txt' -> 'traces/6-trace-table1.txt'
    '6-table-circuit.txt' -> 'traces/6-trace-table-circuit.txt'
    """
    nom = os.path.basename(chemin_table)
    if nom.lower().endswith(".txt"):
        nom = nom[:-4]
    if nom.startswith("6-"):
        nom = nom[2:]
    nom = nom.replace(" ", "")
    return os.path.join(DOSSIER_TRACES, "6-trace-" + nom + ".txt")


# ----------------------------------------------------------------------
# Traitement complet d'une table de contraintes
# ----------------------------------------------------------------------

def traiter_table(chemin_table):
    """
    Enchaîne toutes les étapes pour une table (pseudo-code de l'énoncé) :
    lecture, graphe, matrice, vérifications, puis, si le graphe est un
    graphe d'ordonnancement : rangs, calendriers, marges, chemins critiques.
    L'affichage est écrit en même temps dans le fichier de trace.
    """
    if not os.path.isdir(DOSSIER_TRACES):
        os.makedirs(DOSSIER_TRACES)
    chemin_trace = nom_fichier_trace(chemin_table)
    affichage.ouvrir_trace(chemin_trace)
    try:
        executer_etapes(chemin_table)
    finally:
        affichage.fermer_trace()
    print()
    print("(Trace enregistrée dans : " + os.path.relpath(chemin_trace, DOSSIER_PROGRAMME) + ")")


def executer_etapes(chemin_table):
    """Contenu du traitement d'une table (tout passe par afficher())."""
    afficher("#" * 70)
    afficher("TABLEAU DE CONTRAINTES : " + os.path.basename(chemin_table))
    afficher("#" * 70)

    # Étape 1 : lecture du fichier et mise en mémoire
    afficher_titre_etape("1. Lecture du tableau de contraintes")
    try:
        durees, predecesseurs = lecture.lire_tableau_contraintes(chemin_table)
    except ValueError as erreur:
        afficher("ERREUR dans le fichier : " + str(erreur))
        afficher("-> Ce tableau ne peut pas être traité. Veuillez choisir un autre tableau.")
        return
    lecture.afficher_tableau_contraintes(durees, predecesseurs)

    # Étape 2 : construction du graphe (en mémoire) et affichage
    afficher_titre_etape("2. Graphe d'ordonnancement")
    matrice = graphe.construire_matrice_valeurs(durees, predecesseurs)
    graphe.afficher_arcs(matrice)
    afficher()
    graphe.afficher_matrice(matrice)

    # Étape 3 : vérification des propriétés
    afficher_titre_etape("3. Vérification des propriétés du graphe")
    rangs = verification.verifier_graphe_ordonnancement(matrice)
    if rangs is None:
        afficher()
        afficher("Les calendriers ne peuvent pas être calculés pour ce tableau.")
        afficher("-> Veuillez choisir un autre tableau de contraintes.")
        return

    # Étape 4 : rangs
    afficher_titre_etape("4. Rangs des sommets")
    calendriers.afficher_rangs(rangs)

    # Étape 5 : calendrier au plus tôt et durée du projet
    afficher_titre_etape("5. Calendrier au plus tôt (rangs croissants)")
    dates_tot = calendriers.calculer_dates_au_plus_tot(matrice, rangs)
    omega = len(matrice) - 1
    duree_totale = dates_tot[omega]
    afficher()
    afficher("Durée totale du projet : " + str(duree_totale))

    # Étape 6 : calendrier au plus tard
    afficher_titre_etape("6. Calendrier au plus tard (rangs décroissants)")
    afficher("Convention : date au plus tard de " + str(omega)
             + " (omega) = date au plus tôt de " + str(omega) + " = " + str(duree_totale))
    afficher()
    dates_tard = calendriers.calculer_dates_au_plus_tard(matrice, rangs, dates_tot)

    # Étape 7 : marges
    afficher_titre_etape("7. Marges totales et marges libres")
    marges_totales, marges_libres = calendriers.calculer_marges(matrice, dates_tot, dates_tard)
    calendriers.afficher_marges(dates_tot, dates_tard, marges_totales, marges_libres)

    # Étape 8 : chemin(s) critique(s)
    afficher_titre_etape("8. Chemin(s) critique(s)")
    taches_critiques = []
    for sommet in range(len(matrice)):
        if marges_totales[sommet] == 0:
            taches_critiques.append(sommet)
    afficher("Sommets critiques (marge totale nulle) : "
             + affichage.liste_en_texte(taches_critiques))
    chemins = calendriers.trouver_chemins_critiques(matrice, dates_tot, marges_totales)
    calendriers.afficher_chemins_critiques(matrice, chemins, duree_totale)

    # Récapitulatif
    afficher_titre_etape("Récapitulatif")
    duree_sommet = graphe.durees_des_sommets(durees)
    calendriers.afficher_recapitulatif(duree_sommet, rangs, dates_tot, dates_tard,
                                       marges_totales, marges_libres)
    afficher()
    afficher("Durée totale du projet : " + str(duree_totale))


def afficher_titre_etape(titre):
    """Petit raccourci pour afficher le titre d'une étape."""
    affichage.afficher_titre(titre)


# ----------------------------------------------------------------------
# Menu interactif
# ----------------------------------------------------------------------

def choisir_table():
    """
    Affiche la liste des tables disponibles et demande un choix.
    L'utilisateur peut taper : un numéro de la liste, un nom de fichier
    de la liste (ex. 'table 3.txt' ou 'table 3'), un chemin vers un autre
    fichier .txt, ou 'q' pour quitter.
    Renvoie le chemin choisi, ou None pour quitter.
    """
    while True:
        chemins = lister_fichiers_tables(DOSSIERS_TABLES)
        print()
        print("=" * 70)
        print("MENU - Tableaux de contraintes disponibles")
        print("=" * 70)
        numero = 1
        for chemin in chemins:
            dossier = os.path.basename(os.path.dirname(chemin))
            print("  " + str(numero).rjust(3) + ") " + dossier + "/" + os.path.basename(chemin))
            numero = numero + 1
        print()
        print("Tapez un numéro, un nom de fichier ou un chemin vers un fichier .txt")
        try:
            reponse = input("Votre choix ('q' pour quitter) : ").strip()
        except EOFError:
            return None

        if reponse.lower() in ["q", "quitter"]:
            return None
        if reponse == "":
            continue

        # 1) Un numéro de la liste
        if reponse.isdigit():
            indice = int(reponse)
            if indice >= 1 and indice <= len(chemins):
                return chemins[indice - 1]
            print("Numéro invalide.")
            continue

        # 2) Un nom de fichier de la liste (avec ou sans .txt)
        for chemin in chemins:
            nom = os.path.basename(chemin)
            if reponse == nom or reponse + ".txt" == nom:
                return chemin

        # 3) Un chemin vers un fichier existant
        if os.path.isfile(reponse):
            return reponse

        print("Fichier introuvable : " + reponse)


def mode_interactif():
    """Boucle principale : tant que l'utilisateur veut tester une table, on la traite."""
    print("Projet SM501 - Ordonnancement (équipe 6)")
    while True:
        chemin = choisir_table()
        if chemin is None:
            print("Au revoir !")
            return
        traiter_table(chemin)


def mode_automatique(arguments):
    """
    Mode non interactif (pour générer toutes les traces d'un coup).
    arguments : liste des arguments de la ligne de commande après le nom du script.
    """
    if arguments[0] == "--tous":
        if len(arguments) > 1:
            dossiers = arguments[1:]
        else:
            dossiers = DOSSIERS_TABLES
        chemins = lister_fichiers_tables(dossiers)
    else:
        chemins = arguments

    for chemin in chemins:
        if not os.path.isfile(chemin):
            print("Fichier introuvable : " + chemin)
            continue
        traiter_table(chemin)
        print()


def main():
    # Sortie en UTF-8 pour les accents (utile sous Windows)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

    arguments = sys.argv[1:]
    if len(arguments) == 0:
        mode_interactif()
    else:
        mode_automatique(arguments)


if __name__ == "__main__":
    main()

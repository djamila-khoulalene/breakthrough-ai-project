"""
run_matchup.py — Lance un duel entre deux niveaux d'IA et sauvegarde les résultats.

Usage :
    python3 run_matchup.py <niveau_A> <niveau_B> [n_parties]

Niveaux disponibles : Facile, Moyen, Difficile

Exemples :
    python3 run_matchup.py Facile Moyen
    python3 run_matchup.py Moyen Difficile 1
    python3 run_matchup.py Facile Difficile 10

Le rapport complet (console + statistiques) est sauvegardé dans :
    resultats_tournoi/duel_<NiveauA>_vs_<NiveauB>_<YYYYMMDD_HHMMSS>.txt
"""

import sys
import os
import io
import datetime
import contextlib

from breakthrough import tournoi, print_stats, PUBLIC_LEVELS

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

DOSSIER_RESULTATS = "resultats_tournoi"
NIVEAUX_DISPONIBLES = {nom: diff for nom, diff in PUBLIC_LEVELS}
N_PARTIES_DEFAUT = 50


# ---------------------------------------------------------------------------
# Validation des arguments
# ---------------------------------------------------------------------------

def afficher_usage_et_quitter():
    """Affiche l'aide et termine le programme."""
    print(__doc__)
    sys.exit(1)


def lire_arguments_cli():
    """
    Lit et retourne les arguments de la ligne de commande.
    Retourne (nom_a, nom_b, n_parties) après capitalisation du nom.
    """
    args = sys.argv[1:]
    if len(args) < 2:
        afficher_usage_et_quitter()

    nom_a = args[0].capitalize()
    nom_b = args[1].capitalize()
    n_parties = int(args[2]) if len(args) >= 3 else N_PARTIES_DEFAUT

    return nom_a, nom_b, n_parties


def valider_niveaux(nom_a, nom_b):
    """
    Vérifie que les deux niveaux sont connus et différents.
    Affiche un message d'erreur et quitte en cas de problème.
    """
    niveaux_liste = list(NIVEAUX_DISPONIBLES.keys())

    if nom_a not in NIVEAUX_DISPONIBLES:
        print(f"Niveau inconnu : '{nom_a}'. Niveaux disponibles : {niveaux_liste}")
        sys.exit(1)

    if nom_b not in NIVEAUX_DISPONIBLES:
        print(f"Niveau inconnu : '{nom_b}'. Niveaux disponibles : {niveaux_liste}")
        sys.exit(1)



# ---------------------------------------------------------------------------
# Gestion du fichier de sortie
# ---------------------------------------------------------------------------

def creer_dossier_si_absent(chemin_dossier):
    """Crée le dossier de destination s'il n'existe pas encore."""
    os.makedirs(chemin_dossier, exist_ok=True)


def construire_nom_fichier(nom_a, nom_b, horodatage):
    """
    Construit le nom du fichier de résultat à partir des noms des IA
    et de l'horodatage du lancement.
    Format : duel_<NomA>_vs_<NomB>_<YYYYMMDD_HHMMSS>.txt
    """
    date_formatee = horodatage.strftime("%Y%m%d_%H%M%S")
    return f"duel_{nom_a}_vs_{nom_b}_{date_formatee}.txt"


def construire_chemin_complet(nom_a, nom_b, horodatage):
    """Retourne le chemin complet du fichier de résultat."""
    nom_fichier = construire_nom_fichier(nom_a, nom_b, horodatage)
    return os.path.join(DOSSIER_RESULTATS, nom_fichier)


# ---------------------------------------------------------------------------
# Exécution du tournoi avec capture de la sortie
# ---------------------------------------------------------------------------

def lancer_tournoi_avec_capture(nom_a, diff_a, nom_b, diff_b, n_parties):
    """
    Lance le tournoi et capture simultanément la sortie console (progression
    coup par coup, résumé de chaque partie) dans une chaîne de caractères.

    Retourne (statistiques, texte_capture).
    """
    tampon = io.StringIO()

    with contextlib.redirect_stdout(tampon):
        stats = tournoi(
            nom_a, diff_a,
            nom_b, diff_b,
            n=n_parties,
            seed_base=42,
            verbose=True,
        )

    texte_capture = tampon.getvalue()
    return stats, texte_capture


# ---------------------------------------------------------------------------
# Formatage du rapport
# ---------------------------------------------------------------------------

def formater_en_tete(nom_a, nom_b, n_parties, horodatage_debut):
    """Retourne l'en-tête du rapport avec les paramètres du duel."""
    separateur = "=" * 64
    lignes = [
        separateur,
        "DUEL BREAKTHROUGH — Rapport de résultats",
        separateur,
        f"Date de lancement : {horodatage_debut.strftime('%d/%m/%Y %H:%M:%S')}",
        f"IA A               : {nom_a}",
        f"IA B               : {nom_b}",
        f"Nombre de parties  : {n_parties}",
        separateur,
        "",
    ]
    return "\n".join(lignes)


def formater_pied_de_page(horodatage_fin):
    """Retourne le pied de page avec l'heure de fin."""
    separateur = "=" * 64
    return "\n".join([
        "",
        separateur,
        f"Fin : {horodatage_fin.strftime('%d/%m/%Y %H:%M:%S')}",
        separateur,
    ])


def formater_statistiques(stats):
    """
    Formate le bloc de statistiques finales sous forme de chaîne.
    Reproduit la mise en forme de print_stats sans écrire dans stdout.
    """
    nom_a = stats["name_a"]
    nom_b = stats["name_b"]
    sep_double = "═" * 56
    sep_simple = "─" * 56

    lignes = [
        f"\n{sep_double}",
        f"  {nom_a} ({stats['diff_a']})  vs  {nom_b} ({stats['diff_b']})",
        f"{sep_simple}",
        f"  Parties            : {stats['n_games']}",
        f"  Victoires {nom_a[:10]:<10}: {stats['A_wins']:>4}"
        f"  (blancs={stats['A_wins_as_white']} / noirs={stats['A_wins_as_black']})",
        f"  Victoires {nom_b[:10]:<10}: {stats['B_wins']:>4}"
        f"  (blancs={stats['B_wins_as_white']} / noirs={stats['B_wins_as_black']})",
        f"  Nuls               : {stats['draws']:>4}",
        f"{sep_simple}",
        f"  Coups moy.         : {stats['avg_moves']}",
        f"  Temps moy/partie   : {stats['avg_time_s']:.4f}s",
        f"  Noeuds moy.        : {stats['avg_nodes']:,}",
        f"  Temps moy/coup     : {stats['avg_ms_per_move']:.2f}ms",
        f"{sep_double}",
    ]
    return "\n".join(lignes)


def assembler_rapport(en_tete, sortie_tournoi, bloc_stats, pied_de_page):
    """Assemble toutes les sections en un rapport complet."""
    return en_tete + sortie_tournoi + bloc_stats + pied_de_page


# ---------------------------------------------------------------------------
# Sauvegarde et affichage
# ---------------------------------------------------------------------------

def sauvegarder_rapport(contenu_rapport, chemin_fichier):
    """Écrit le rapport dans le fichier texte de destination."""
    with open(chemin_fichier, "w", encoding="utf-8") as fichier:
        fichier.write(contenu_rapport)


def afficher_rapport_console(sortie_tournoi, bloc_stats, horodatage_debut, horodatage_fin, chemin_fichier):
    """
    Affiche dans la console la progression du tournoi, les statistiques
    et le chemin du fichier de résultat sauvegardé.
    """
    print(sortie_tournoi, end="")
    print(bloc_stats)
    print(f"\nRapport sauvegardé : {chemin_fichier}")
    print(f"Fin : {horodatage_fin.strftime('%d/%m/%Y %H:%M:%S')}", flush=True)


# ---------------------------------------------------------------------------
# Point d'entrée
# ---------------------------------------------------------------------------

def principal():
    """Orchestre la lecture des arguments, le duel, la sauvegarde et l'affichage."""

    # Lecture et validation des paramètres
    nom_a, nom_b, n_parties = lire_arguments_cli()
    valider_niveaux(nom_a, nom_b)

    diff_a = NIVEAUX_DISPONIBLES[nom_a]
    diff_b = NIVEAUX_DISPONIBLES[nom_b]

    # Horodatage de début
    horodatage_debut = datetime.datetime.now()

    print(f"\nDemarrage : {horodatage_debut.strftime('%d/%m/%Y %H:%M:%S')}", flush=True)
    print(f"Duel : {nom_a} vs {nom_b} — {n_parties} parties\n", flush=True)

    # Lancement du tournoi avec capture de la sortie
    stats, sortie_tournoi = lancer_tournoi_avec_capture(
        nom_a, diff_a, nom_b, diff_b, n_parties
    )

    horodatage_fin = datetime.datetime.now()

    # Construction du rapport
    en_tete     = formater_en_tete(nom_a, nom_b, n_parties, horodatage_debut)
    bloc_stats  = formater_statistiques(stats)
    pied        = formater_pied_de_page(horodatage_fin)
    rapport     = assembler_rapport(en_tete, sortie_tournoi, bloc_stats, pied)

    # Sauvegarde dans resultats_tournoi/
    creer_dossier_si_absent(DOSSIER_RESULTATS)
    chemin_fichier = construire_chemin_complet(nom_a, nom_b, horodatage_debut)
    sauvegarder_rapport(rapport, chemin_fichier)

    # Affichage console
    afficher_rapport_console(sortie_tournoi, bloc_stats, horodatage_debut, horodatage_fin, chemin_fichier)


if __name__ == "__main__":
    principal()

#!/bin/bash
# Breakthrough — Script de lancement
# Auteurs : Djamila Khoulalene & Massilva Djennadi
# Usage   : bash run.sh [option]

set -e

PYTHON=$(command -v python3 || command -v python)

if [ -z "$PYTHON" ]; then
    echo "Erreur : Python 3 est requis mais introuvable." >&2
    exit 1
fi

VERSION=$("$PYTHON" -c "import sys; print(sys.version_info.major)")
if [ "$VERSION" -lt 3 ]; then
    echo "Erreur : Python 3 requis (version trouvée : $("$PYTHON" --version))." >&2
    exit 1
fi

usage() {
    echo ""
    echo "Usage : bash run.sh [option]"
    echo ""
    echo "Options :"
    echo "  gui          Lancer l'interface graphique Tkinter  (defaut)"
    echo "  play         Mode Humain vs IA en ligne de commande"
    echo "  cli          Menu CLI complet"
    echo "  test         Lancer les tests unitaires (21 tests)"
    echo "  tournoi      Tournoi round-robin Facile / Moyen / Difficile"
    echo "  matchup      Duel entre deux niveaux  ex: bash run.sh matchup Moyen Difficile 20"
    echo "  benchmark    Benchmark des 4 algorithmes"
    echo "  figures      Generer les figures (necessite matplotlib et numpy)"
    echo "  install      Installer les dependances optionnelles (matplotlib, numpy)"
    echo "  help         Afficher ce message"
    echo ""
}

install_deps() {
    echo "Installation des dependances optionnelles..."
    "$PYTHON" -m pip install matplotlib numpy
}

generate_figures() {
    echo "Generation des figures dans figures/..."
    "$PYTHON" plots/plot_pst.py
    "$PYTHON" plots/plot_nodes_vs_depth.py
    "$PYTHON" plots/plot_winrate_matrix.py
    echo "Figures generees dans figures/."
}

OPTION="${1:-gui}"

case "$OPTION" in
    gui)
        echo "Lancement de l'interface graphique..."
        "$PYTHON" -m breakthrough
        ;;
    play)
        echo "Lancement du mode Humain vs IA (CLI)..."
        "$PYTHON" -m breakthrough --play
        ;;
    cli)
        echo "Lancement du menu CLI complet..."
        "$PYTHON" -m breakthrough --cli
        ;;
    test)
        echo "Lancement des tests unitaires..."
        "$PYTHON" test_breakthrough.py
        ;;
    tournoi)
        echo "Lancement du tournoi round-robin..."
        "$PYTHON" run_tournoi.py
        ;;
    matchup)
        NIVEAU_A="${2:-Facile}"
        NIVEAU_B="${3:-Moyen}"
        N_PARTIES="${4:-10}"
        echo "Duel : $NIVEAU_A vs $NIVEAU_B ($N_PARTIES parties)..."
        "$PYTHON" run_matchup.py "$NIVEAU_A" "$NIVEAU_B" "$N_PARTIES"
        ;;
    benchmark)
        echo "Lancement du benchmark des algorithmes..."
        "$PYTHON" benchmark_agents.py
        ;;
    figures)
        generate_figures
        ;;
    install)
        install_deps
        ;;
    help|--help|-h)
        usage
        ;;
    *)
        echo "Option inconnue : '$OPTION'"
        usage
        exit 1
        ;;
esac

#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
#  Lance TOUT en même temps : tests unitaires (en arrière-plan) + démonstration.
#
#  Usage :
#     ./run.sh                 tests + démo en parallèle (défaut)
#     ./run.sh demo            démonstration seule
#     ./run.sh tests           tests seuls
#     DIFFICULTE=5 ./run.sh    difficulté de minage personnalisée
# ─────────────────────────────────────────────────────────────────────────────
set -uo pipefail

RACINE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$RACINE"
MODE="${1:-tout}"
DIFFICULTE="${DIFFICULTE:-4}"
LOGS="$RACINE/logs"
mkdir -p "$LOGS"

export PYTHONIOENCODING=utf-8
export PYTHONUTF8=1
export PYTHONDONTWRITEBYTECODE=1

# ── Recherche d'un interpréteur Python ≥ 3.8 réellement fonctionnel ──
PYTHON=""
for candidat in python3 python py; do
    if command -v "$candidat" >/dev/null 2>&1 \
       && "$candidat" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
        PYTHON="$candidat"
        break
    fi
done
if [ -z "$PYTHON" ]; then
    echo "✗ Python 3.8 ou plus récent est introuvable." >&2
    exit 1
fi
echo "▶ Interpréteur : $("$PYTHON" --version 2>&1)"

lancer_tests() {
    "$PYTHON" -m unittest discover -s tests -t . -v
}

lancer_demo() {
    "$PYTHON" src/main.py --difficulte "$DIFFICULTE"
}

case "$MODE" in
    demo)
        lancer_demo
        ;;
    tests)
        lancer_tests
        ;;
    tout)
        echo "▶ Tests unitaires lancés en arrière-plan → logs/tests.log"
        lancer_tests > "$LOGS/tests.log" 2>&1 &
        PID_TESTS=$!

        echo "▶ Démonstration (difficulté $DIFFICULTE) → écran + logs/demo.log"
        lancer_demo 2>&1 | tee "$LOGS/demo.log"
        CODE_DEMO=${PIPESTATUS[0]}

        wait "$PID_TESTS"
        CODE_TESTS=$?

        echo
        echo "════════════════════════════ RÉSUMÉ ════════════════════════════"
        tail -n 3 "$LOGS/tests.log"
        [ "$CODE_DEMO"  -eq 0 ] && echo "  ✓ démonstration terminée" || echo "  ✗ démonstration en échec (code $CODE_DEMO)"
        [ "$CODE_TESTS" -eq 0 ] && echo "  ✓ tests réussis"          || echo "  ✗ tests en échec : voir logs/tests.log"
        [ "$CODE_DEMO" -eq 0 ] && [ "$CODE_TESTS" -eq 0 ]
        exit $?
        ;;
    *)
        echo "Usage : $0 [tout|demo|tests]" >&2
        exit 2
        ;;
esac

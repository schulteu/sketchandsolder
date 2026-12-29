#!/bin/sh
# ============================================================================
#  SketchAndSolder starten / start SketchAndSolder (Linux)
#  1. sucht Python (ab 3.15, 64 Bit); fehlt es, Hinweis mit Installationsbefehl und Downloadlink
#  2. fehlen die Module aus requirements.txt, werden sie nach Hinweis installiert, und zwar in eine eigene
#     Python-Umgebung (venv) unter ~/.local/share/SketchAndSolder. Das Python des Systems bleibt unverändert;
#     viele Distributionen verbieten dort pip (PEP 668).
#  3. prüft, ob die Oberfläche starten kann (Systembibliotheken von Qt)
#  4. startet SketchAndSolder.py losgelöst vom Terminal; Meldungen stehen in ~/.local/share/SketchAndSolder/start.log
#  5. legt beim ersten Start eine Verknüpfung auf den Desktop und einen Eintrag ins Anwendungsmenü
#  Aufruf: ./SketchAndSolder.sh [Projekt.lrp]     (oder: sh SketchAndSolder.sh)
#  Zeilenende muss LF sein (nicht CRLF).
# ============================================================================

SELF=$(readlink -f -- "$0")
DIR=$(dirname -- "$SELF")
APP="$DIR/SketchAndSolder.py"
REQ="$DIR/requirements.txt"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}/SketchAndSolder"
VENV="$DATA/venv"
# Frühere Namen des Programms (SolderBench bis 27.12.2026, SolderCraft bis 28.12.2026): deren Python-Umgebung übernehmen, statt alles neu zu laden
OLD_NAMES="SolderCraft SolderBench"
for n in $OLD_NAMES; do
    o="${XDG_DATA_HOME:-$HOME/.local/share}/$n"
    if [ -d "$o/venv" ] && [ ! -e "$VENV" ]; then mkdir -p "$DATA" && mv "$o/venv" "$VENV"; fi 2>/dev/null
done
URL="https://www.python.org/downloads/"

# Python-Prüfungen: Version, Module vorhanden (ohne sie zu laden), Oberfläche startet
T_VER='import sys; sys.exit(not (sys.version_info >= (3, 15) and sys.maxsize > 2**32))'
T_MOD='import sys, PySide6
from importlib.util import find_spec
mods = ("QtWidgets", "QtNetwork", "QtPrintSupport", "QtSvg")
sys.exit(PySide6.__version_info__[:2] < (6, 12) or not all(find_spec("PySide6." + m) for m in mods))'
T_GUI='import PySide6.QtNetwork, PySide6.QtPrintSupport, PySide6.QtSvg
from PySide6.QtWidgets import QApplication
QApplication([])'

# Hinweise brauchen ein Terminal. Beim Doppelklick im Dateimanager gibt es keines: Skript in einem neu starten.
need_terminal() {
    [ -t 0 ] && [ -t 1 ] && return 0
    if [ -z "$SB_IN_TERMINAL" ]; then
        SB_IN_TERMINAL=1; export SB_IN_TERMINAL
        for t in x-terminal-emulator gnome-terminal ptyxis konsole xfce4-terminal mate-terminal kitty xterm; do
            command -v "$t" >/dev/null 2>&1 || continue
            case $t in
                gnome-terminal|ptyxis) exec "$t" -- /bin/sh "$SELF" "$@" ;;
                xfce4-terminal|mate-terminal) exec "$t" -x /bin/sh "$SELF" "$@" ;;
                kitty) exec "$t" /bin/sh "$SELF" "$@" ;;
                *) exec "$t" -e /bin/sh "$SELF" "$@" ;;
            esac
        done
        text="Bitte im Terminal starten / Please start in a terminal:
sh \"$SELF\""
        if command -v zenity >/dev/null 2>&1; then zenity --info --no-markup --title=SketchAndSolder --text="$text"
        elif command -v kdialog >/dev/null 2>&1; then kdialog --title SketchAndSolder --msgbox "$text"
        elif command -v xmessage >/dev/null 2>&1; then xmessage "$text"
        fi
        echo "$text" >&2
        exit 1
    fi
}

# Eingabetaste abwarten; $1 = Text. Ohne Eingabe (Strg+D) wird abgebrochen.
wait_enter() {
    printf '\n %s ' "$1"
    read -r _ || { echo; exit 1; }
}

fail() {
    wait_enter "Eingabetaste schließt / Press Enter to close."
    exit 1
}

# Installationsbefehl der Distribution ausgeben; $1 = python | venv | qt. Ausgeführt wird er bewusst nicht (sudo).
show_command() {
    if command -v apt-get >/dev/null 2>&1; then
        case $1 in
            python) c="sudo apt install python3 python3-venv" ;;
            venv) c="sudo apt install python3-venv" ;;
            qt) c="sudo apt install libegl1 libgl1 libfontconfig1 libdbus-1-3 libxkbcommon-x11-0 libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-render-util0 libxcb-shape0 libxcb-xinerama0 libxcb-xkb1" ;;
        esac
    elif command -v dnf >/dev/null 2>&1; then
        case $1 in
            python|venv) c="sudo dnf install python3 python3-pip" ;;
            qt) c="sudo dnf install mesa-libEGL mesa-libGL fontconfig libxkbcommon-x11 xcb-util-cursor xcb-util-wm xcb-util-image xcb-util-keysyms" ;;
        esac
    elif command -v pacman >/dev/null 2>&1; then
        case $1 in
            python|venv) c="sudo pacman -S python" ;;
            qt) c="sudo pacman -S libglvnd mesa fontconfig libxkbcommon-x11 xcb-util-cursor" ;;
        esac
    elif command -v zypper >/dev/null 2>&1; then
        case $1 in
            python|venv) c="sudo zypper install python3" ;;
            qt) c="sudo zypper install libEGL1 libGL1 fontconfig libxkbcommon-x11-0 libxcb-cursor0" ;;
        esac
    else
        c=""
    fi
    if [ -n "$c" ]; then printf '\n      %s\n\n' "$c"
    else printf '\n      (Paketverwaltung unbekannt / unknown package manager)\n\n'; fi
}

# Verknüpfung und Menüeintrag "SketchAndSolder" mit Programmsymbol anlegen, jeweils einmal je Programmordner.
# Leere Merkordner unter $DATA/shortcut (Desktop) und $DATA/menu (Anwendungsmenü) verhindern, dass Gelöschtes
# wiederkommt. Ihr Name ist der Programmordner: nach einem Umzug wird neu angelegt. Eine fremde Datei gleichen
# Namens bleibt unverändert. Fehler sind unkritisch, SketchAndSolder läuft dann ohne Verknüpfung.
make_shortcuts() {
    [ -f "$DIR/SketchAndSolder.png" ] || return 0
    # Der Ordner heißt je nach Sprache anders (Desktop, Schreibtisch …); ist er abgeschaltet, kommt $HOME zurück
    desk=$(xdg-user-dir DESKTOP 2>/dev/null) || desk="$HOME/Desktop"
    if [ -d "$desk" ] && [ "${desk%/}" != "${HOME%/}" ]; then write_entry "$desk" shortcut; fi
    write_entry "${XDG_DATA_HOME:-$HOME/.local/share}/applications" menu
}

# SketchAndSolder.desktop schreiben; $1 = Zielordner, $2 = Name des Merkordners (shortcut | menu)
write_entry() {
    mark="$DATA/$2/$(printf '%s' "$DIR" | tr / _)"
    [ -d "$mark" ] && return 0
    mkdir -p "$mark" "$1" 2>/dev/null || return 0
    link="$1/SketchAndSolder.desktop"
    if [ -e "$link" ] || [ -L "$link" ]; then grep -q '^Exec=.*/SketchAndSolder\.sh"' "$link" 2>/dev/null || return 0; fi
    # Sonderzeichen im Pfad nach den Regeln für .desktop-Dateien schützen (Exec strenger als Icon)
    # shellcheck disable=SC2016
    x=$(printf '%s' "$SELF" | sed -e 's/[\\"`$]/\\&/g' -e 's/\\/\\\\/g' -e 's/%/%%/g')
    i=$(printf '%s' "$DIR/SketchAndSolder.png" | sed 's/\\/\\\\/g')
    { cat >"$link" <<X
[Desktop Entry]
Type=Application
Version=1.0
Name=SketchAndSolder
Comment=Stripboard and perfboard editor
Comment[de]=Lochraster- und Streifenraster-Editor
Exec=/bin/sh "$x" %f
Icon=$i
Terminal=false
Categories=Development;Electronics;
X
    } 2>/dev/null || return 0
    chmod u+x "$link"
    # Verknüpfungen mit früheren Namen ersetzen, wenn sie auf diesen Programmordner zeigen
    for n in $OLD_NAMES; do
        o="$1/$n.desktop"
        # shellcheck disable=SC2016
        x=$(printf '%s' "$DIR/$n.sh" | sed -e 's/[\\"`$]/\\&/g' -e 's/\\/\\\\/g' -e 's/%/%%/g')
        if [ -f "$o" ] && grep -qxF "Exec=/bin/sh \"$x\" %f" "$o" 2>/dev/null; then rm -f "$o"; fi
    done
    [ "$2" = shortcut ] || return 0
    # GNOME (Ubuntu) und Xfce starten nur Verknüpfungen, die als vertrauenswürdig markiert sind
    if command -v gio >/dev/null 2>&1; then
        gio set "$link" metadata::trusted true
        gio set -t string "$link" metadata::xfce-exe-checksum "$(sha256sum "$link" | cut -d ' ' -f 1)"
    fi >/dev/null 2>&1
    return 0
}

if [ ! -f "$APP" ]; then
    need_terminal "$@"
    cat <<X

 SketchAndSolder.py liegt nicht neben SketchAndSolder.sh.
 Bitte das ZIP zuerst vollständig entpacken und dann von dort starten.

 SketchAndSolder.py was not found next to SketchAndSolder.sh.
 Please extract the whole ZIP first and start it from there.
X
    fail
fi

# Zuerst ein Python nehmen, das die Module schon hat (eigene Umgebung zuerst), sonst das erste passende.
PY=""
BASE=""
for p in "$VENV/bin/python" python3 python python3.15; do
    command -v "$p" >/dev/null 2>&1 || continue
    "$p" -c "$T_VER" >/dev/null 2>&1 || continue
    if "$p" -c "$T_MOD" >/dev/null 2>&1; then PY=$p; break; fi
    [ -z "$BASE" ] && [ "$p" != "$VENV/bin/python" ] && BASE=$p
done

if [ -z "$PY" ] && [ -z "$BASE" ]; then
    need_terminal "$@"
    cat <<X

 SketchAndSolder benötigt Python 3.15 oder neuer (64 Bit).
 Auf diesem Rechner wurde keine passende Version gefunden.

 SketchAndSolder needs Python 3.15 or newer (64-bit).
 No suitable version was found on this computer.

   1. Python installieren / install Python:
X
    show_command python
    cat <<X
      Bietet die Distribution nur eine ältere Version an, gibt es Python hier:
      If your distribution only offers an older version, get Python here:
      $URL

   2. Danach SketchAndSolder.sh erneut starten. Die fehlenden Module werden
      dann automatisch installiert.
      Then start SketchAndSolder.sh again. Missing modules are installed
      automatically.
X
    fail
fi

if [ -z "$PY" ]; then
    need_terminal "$@"
    if [ ! -f "$REQ" ]; then
        echo
        echo " requirements.txt fehlt neben SketchAndSolder.sh. Bitte das ZIP neu entpacken."
        echo " requirements.txt is missing next to SketchAndSolder.sh. Please extract the ZIP again."
        fail
    fi
    cat <<X

 SketchAndSolder: Python-Module fehlen oder sind zu alt (PySide6, die Programmoberfläche).
 Sie werden jetzt einmalig aus dem Internet geladen (etwa 90 MB) und nur für
 SketchAndSolder installiert. Das kann einige Minuten dauern. Danach startet SketchAndSolder.

 SketchAndSolder: Python modules are missing or too old (PySide6, the user interface).
 They will now be downloaded once (about 90 MB) and installed for SketchAndSolder
 only. This can take a few minutes. SketchAndSolder starts afterwards.

 Ordner / folder: $VENV
X
    wait_enter "Weiter mit der Eingabetaste, Abbrechen mit Strg+C / Enter to continue, Ctrl+C to cancel."
    echo
    mkdir -p "$DATA"
    if ! "$BASE" -m venv --clear "$VENV"; then
        cat <<X

 Die Python-Umgebung konnte nicht angelegt werden (Meldung siehe oben).
 Meist fehlt nur ein Paket. Bitte installieren und SketchAndSolder.sh neu starten:

 The Python environment could not be created (see the message above).
 Usually one package is missing. Please install it and start SketchAndSolder.sh again:
X
        show_command venv
        fail
    fi
    PY="$VENV/bin/python"
    if ! "$PY" -m pip install --disable-pip-version-check -r "$REQ" || ! "$PY" -c "$T_MOD"; then
        cat <<X

 Die Module konnten nicht installiert werden (Meldung siehe oben).
 Mögliche Ursachen: keine Internetverbindung, die Linux-Version ist zu alt,
 oder die Python-Version ist so neu, dass es PySide6 dafür noch nicht gibt.

 The modules could not be installed (see the message above).
 Possible reasons: no internet connection, this Linux version is too old, or
 this Python version is so new that PySide6 is not available for it yet.
X
        fail
    fi
fi

mkdir -p "$DATA"
LOG="$DATA/start.log"
if ! { "$PY" -c "$T_GUI"; } >"$LOG" 2>&1; then
    need_terminal "$@"
    echo
    sed 's/^/   /' "$LOG" | tail -n 12
    cat <<X

 Die Programmoberfläche kann nicht starten (Meldung siehe oben).
 Auf einem Rechner mit grafischer Oberfläche fehlen meist Systembibliotheken.
 Bitte installieren und SketchAndSolder.sh neu starten:

 The user interface cannot start (see the message above).
 On a computer with a graphical desktop, system libraries are usually missing.
 Please install them and start SketchAndSolder.sh again:
X
    show_command qt
    fail
fi

make_shortcuts

# Losgelöst starten: Das Terminal kann danach geschlossen werden.
# HUP schon hier ignorieren (vererbt sich), sonst beendet ein sofort schließendes Terminal das Programm beim Start.
trap '' HUP
"$PY" "$APP" "$@" >"$LOG" 2>&1 </dev/null &
exit 0

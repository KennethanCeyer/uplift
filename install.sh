#!/bin/sh
# Build and install uplift onto PATH using the up compiler.
set -eu

INSTALL_DIR="${UPLIFT_INSTALL_DIR:-$HOME/.local/bin}"
BIN_PATH="$INSTALL_DIR/uplift"
REPO_URL="${UPLIFT_REPO_URL:-https://github.com/KennethanCeyer/uplift.git}"
REPO_REF="${UPLIFT_REF:-main}"

if ! command -v up >/dev/null 2>&1; then
    printf 'err  up compiler not found on PATH (install from https://github.com/KennethanCeyer/up)\n' >&2
    exit 1
fi

mkdir -p "$INSTALL_DIR"

BUILD_LOG=$(mktemp "${TMPDIR:-/tmp}/uplift-build.XXXXXX")
cleanup() {
    rm -f "$BUILD_LOG"
    if [ -n "${TMP_DIR:-}" ]; then rm -rf "$TMP_DIR"; fi
}
trap cleanup EXIT

if [ -f "src/main.up" ] && [ -f "upkg.toml" ] && grep -q 'name = "uplift"' upkg.toml 2>/dev/null; then
    if ! up build -O3 -o "$BIN_PATH" src/main.up >"$BUILD_LOG" 2>&1; then
        cat "$BUILD_LOG" >&2
        exit 1
    fi
else
    if ! command -v git >/dev/null 2>&1; then
        printf 'err  git is required to fetch %s\n' "$REPO_URL" >&2
        exit 1
    fi
    TMP_DIR=$(mktemp -d "${TMPDIR:-/tmp}/uplift-install.XXXXXX")
    git clone -q --depth 1 --branch "$REPO_REF" "$REPO_URL" "$TMP_DIR/uplift"
    if ! (cd "$TMP_DIR/uplift" && up build -O3 -o "$BIN_PATH" src/main.up >"$BUILD_LOG" 2>&1); then
        cat "$BUILD_LOG" >&2
        exit 1
    fi
fi

chmod +x "$BIN_PATH"
DISPLAY_PATH="$BIN_PATH"
case "$DISPLAY_PATH" in
    "$HOME"/*) DISPLAY_PATH="~/${DISPLAY_PATH#"$HOME"/}" ;;
esac
printf 'ok   installed uplift -> %s\n' "$DISPLAY_PATH"

case ":$PATH:" in
    *":$INSTALL_DIR:"*) ;;
    *)
        DIR_DISPLAY="$INSTALL_DIR"
        case "$DIR_DISPLAY" in
            "$HOME"/*) DIR_DISPLAY="~/${DIR_DISPLAY#"$HOME"/}" ;;
        esac
        printf 'info add %s to PATH to run uplift from any directory\n' "$DIR_DISPLAY"
        ;;
esac

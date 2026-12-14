#!/bin/sh
# Install the uplift CLI binary onto PATH from GitHub Releases (with optional source fallback).
set -eu

REPO="KennethanCeyer/uplift"
VERSION="${UPLIFT_VERSION:-v0.1.0}"
INSTALL_DIR="${UPLIFT_INSTALL_DIR:-$HOME/.local/bin}"
BIN_PATH="$INSTALL_DIR/uplift"
FROM_SOURCE=0

for arg in "$@"; do
    case "$arg" in
        --from-source) FROM_SOURCE=1 ;;
    esac
done

mkdir -p "$INSTALL_DIR"

detect_asset() {
    os=$(uname -s | tr '[:upper:]' '[:lower:]')
    arch=$(uname -m)
    case "$arch" in
        x86_64|amd64) arch="x86_64" ;;
        aarch64|arm64) arch="arm64" ;;
    esac
    if [ "$os" = "linux" ] && [ "$arch" = "x86_64" ]; then
        printf 'uplift-linux-x86_64'
    else
        printf ''
    fi
}

download_file() {
    url="$1"
    dest="$2"
    if command -v curl >/dev/null 2>&1; then
        curl -fsSL "$url" -o "$dest"
    elif command -v wget >/dev/null 2>&1; then
        wget -qO "$dest" "$url"
    else
        printf 'err  curl or wget is required to download %s\n' "$url" >&2
        return 1
    fi
}

TMP_DIR=$(mktemp -d "${TMPDIR:-/tmp}/uplift-install.XXXXXX")
cleanup() {
    rm -rf "$TMP_DIR"
}
trap cleanup EXIT

ASSET=""
if [ "$FROM_SOURCE" -eq 0 ]; then
    ASSET=$(detect_asset)
fi

INSTALLED=0
if [ -n "$ASSET" ]; then
    if [ "$VERSION" = "latest" ]; then
        URL="https://github.com/$REPO/releases/latest/download/$ASSET"
    else
        URL="https://github.com/$REPO/releases/download/$VERSION/$ASSET"
    fi
    if download_file "$URL" "$TMP_DIR/uplift" 2>/dev/null; then
        chmod +x "$TMP_DIR/uplift"
        mv -f "$TMP_DIR/uplift" "$BIN_PATH"
        INSTALLED=1
    fi
fi

if [ "$INSTALLED" -eq 0 ]; then
    if ! command -v up >/dev/null 2>&1; then
        printf 'err  no prebuilt binary found for this platform and up compiler is not on PATH\n' >&2
        printf 'info install up from https://github.com/KennethanCeyer/up or pick a release at https://github.com/%s/releases\n' "$REPO" >&2
        exit 1
    fi
    REPO_URL="${UPLIFT_REPO_URL:-https://github.com/$REPO.git}"
    REPO_REF="${UPLIFT_REF:-main}"
    if [ -f "src/main.up" ] && [ -f "upkg.toml" ] && grep -q 'name = "uplift"' upkg.toml 2>/dev/null; then
        up build -O3 -o "$BIN_PATH" src/main.up
    else
        git clone -q --depth 1 --branch "$REPO_REF" "$REPO_URL" "$TMP_DIR/src"
        (cd "$TMP_DIR/src" && up build -O3 -o "$BIN_PATH" src/main.up)
    fi
    chmod +x "$BIN_PATH"
fi

DISPLAY_PATH="$BIN_PATH"
case "$DISPLAY_PATH" in
    "$HOME"/*) DISPLAY_PATH="~/${DISPLAY_PATH#"$HOME"/}" ;;
esac
printf 'ok   installed uplift (%s) -> %s\n' "$VERSION" "$DISPLAY_PATH"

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

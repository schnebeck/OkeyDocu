#!/bin/sh
# OkeyDocu - tools/flatpak-build.sh
# Builds the Flatpak from packaging/flatpak and packs it into one file,
# dist/OkeyDocu-<version>-<architecture>.flatpak.
# Runtime, SDK and base application come from Flathub into the user's own Flatpak folder;
# --install puts the built program there as well.
#
# Producer: thorsten.schnebeck@gmx.net
# Generator: Claude Fable 5.2
# SPDX-FileCopyrightText: (C) 2026 Thorsten Schnebeck <thorsten.schnebeck@gmx.net>
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
cd "$(dirname "$0")/.."

id=io.github.schnebeck.OkeyDocu
flathub=https://dl.flathub.org/repo/flathub.flatpakrepo
work=build/flatpak
version=$(sed -n 's/^__version__ = "\(.*\)"$/\1/p' okeydocu/__init__.py)
bundle="dist/OkeyDocu-$version-$(timeout 20 flatpak --default-arch).flatpak"

if command -v flatpak-builder >/dev/null 2>&1; then
    builder=flatpak-builder
elif flatpak info org.flatpak.Builder >/dev/null 2>&1; then
    builder="flatpak run org.flatpak.Builder"
else
    echo "flatpak-builder is missing: install it from the distribution or as" >&2
    echo "    flatpak install --user flathub org.flatpak.Builder" >&2
    exit 1
fi

install=""
if [ "${1:-}" = "--install" ]; then
    install="--install"
fi

mkdir -p "$work" dist
timeout 60 flatpak remote-add --user --if-not-exists flathub "$flathub"
# shellcheck disable=SC2086  # the builder may be two words
timeout 3600 $builder --user --force-clean --install-deps-from=flathub $install \
    --state-dir="$work/state" --repo="$work/repo" "$work/app" "packaging/flatpak/$id.yaml"
timeout 1800 flatpak build-bundle --runtime-repo="$flathub" "$work/repo" "$bundle" "$id"
echo "built: $bundle"

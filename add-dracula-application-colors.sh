#!/bin/sh

# Kept as a compatibility entry point for older installation instructions.
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
echo "The legacy registry editor has been replaced by a safe LibreOffice extension."
exec "$script_dir/install.sh" "$@"

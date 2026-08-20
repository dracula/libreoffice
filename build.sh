#!/bin/sh

set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
output_dir=${1:-"$script_dir/dist"}

mkdir -p "$output_dir"
output_dir=$(CDPATH= cd -- "$output_dir" && pwd)
output_file="$output_dir/Dracula-LibreOffice.oxt"
stage_dir=$(mktemp -d "${TMPDIR:-/tmp}/dracula-libreoffice.XXXXXX")
archive_dir=$(mktemp -d "$output_dir/.dracula-libreoffice.XXXXXX")
archive_file="$archive_dir/Dracula-LibreOffice.oxt"

cleanup() {
	rm -rf -- "$stage_dir"
	rm -rf -- "$archive_dir"
}
trap cleanup EXIT HUP INT TERM

mkdir -p "$stage_dir/META-INF" "$stage_dir/palettes"
cp "$script_dir/extension/META-INF/manifest.xml" "$stage_dir/META-INF/manifest.xml"
cp "$script_dir/extension/Paths.xcu" "$stage_dir/Paths.xcu"
cp "$script_dir/extension/description.xml" "$stage_dir/description.xml"
cp "$script_dir/extension/description.txt" "$stage_dir/description.txt"
cp "$script_dir/dracula.xcu" "$stage_dir/dracula.xcu"
cp "$script_dir/dracula.soc" "$stage_dir/palettes/dracula.soc"
cp "$script_dir/LICENSE" "$stage_dir/LICENSE"

if ! command -v zip >/dev/null 2>&1; then
	echo "zip is required to build the LibreOffice extension." >&2
	exit 1
fi

(cd "$stage_dir" && zip -q -r "$archive_file" META-INF Paths.xcu description.xml description.txt dracula.xcu palettes LICENSE)
mv -f "$archive_file" "$output_file"

echo "Built $output_file"

#!/bin/sh

set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

if ! command -v pgrep >/dev/null 2>&1; then
	echo "Could not check whether LibreOffice is running because pgrep is unavailable." >&2
	echo "Close LibreOffice, then run this build command:" >&2
	printf '  "%s/build.sh"\n' "$script_dir" >&2
	echo "Install the generated .oxt manually afterward." >&2
	exit 1
fi

if pgrep -x soffice.bin >/dev/null 2>&1 || pgrep -x soffice >/dev/null 2>&1; then
	echo "Close every LibreOffice window before installing Dracula." >&2
	exit 1
fi

find_unopkg() {
	if command -v unopkg >/dev/null 2>&1; then
		command -v unopkg
		return
	fi

	for candidate in \
		"/Applications/LibreOffice.app/Contents/MacOS/unopkg" \
		"$HOME/AppData/Local/Programs/LibreOffice/program/unopkg.com" \
		"/c/Program Files/LibreOffice/program/unopkg.com"
	do
		if [ -x "$candidate" ]; then
			printf '%s\n' "$candidate"
			return
		fi
	done

	return 1
}

"$script_dir/build.sh"
extension_file="$script_dir/dist/Dracula-LibreOffice.oxt"

unopkg_bin=$(find_unopkg) || {
	echo "Could not find LibreOffice's unopkg command." >&2
	echo "Install $extension_file with Tools > Extensions instead." >&2
	exit 1
}

echo "Installing Dracula as a LibreOffice extension ..."
"$unopkg_bin" add --force --suppress-license "$extension_file"

activated=false
if command -v python3 >/dev/null 2>&1 && python3 -c 'import uno' >/dev/null 2>&1; then
	if python3 "$script_dir/tools/activate.py"; then
		activated=true
	fi
fi

echo
echo "Dracula is installed, including its Calc colors and palette."
if [ "$activated" = true ]; then
	echo "Restart LibreOffice and open Calc."
else
	echo "Restart LibreOffice, then select Dracula in:"
	echo "Tools > Options > LibreOffice > Appearance"
fi

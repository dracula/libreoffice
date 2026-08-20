#!/bin/sh

set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

"$script_dir/build.sh"
(
	cd "$script_dir"
	python3 tests/validate_extension.py
	python3 -m unittest discover -s tests -p 'test_*.py'
)

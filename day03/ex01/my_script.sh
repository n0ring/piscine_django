#!/usr/bin/env bash

cd "$(dirname "$0")" || exit 1
python3 -m pip --version || exit 1

if ! python3 -m pip install --upgrade --force-reinstall --target local_lib \
    git+https://github.com/jaraco/path.git@main > install.log 2>&1
then
    echo "Installation failed. See $PWD/install.log" >&2
    exit 1
fi

PYTHONPATH="$PWD/local_lib" python3 my_program.py

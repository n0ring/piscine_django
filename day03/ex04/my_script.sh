#!/usr/bin/env bash

setup_django() {
    local here
    here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)" || return 1
    python3 -m venv "$here/django_venv" || return 1
    "$here/django_venv/bin/python" -m pip install -r "$here/requirement.txt" || return 1
    source "$here/django_venv/bin/activate"
}

if setup_django; then
    unset -f setup_django
    if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
        echo "To activate in your current shell, run: source \"$(dirname "$0")/django_venv/bin/activate\""
    fi
else
    unset -f setup_django
    return 1 2>/dev/null || exit 1
fi

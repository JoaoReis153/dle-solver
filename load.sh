#!/usr/bin/env bash

set -e

source ./setup.sh

echo "Select URLs to load database by ID (space-separated):"
$PYTHON -c "from url_registry import format_url_list; print(format_url_list())"
echo

if [ -t 0 ]; then
    read -r -p "IDs (example: 1 2 4): " raw_ids
elif [ -r /dev/tty ]; then
    read -r -p "IDs (example: 1 2 4): " raw_ids < /dev/tty
else
    raw_ids=""
fi

if [ -z "$raw_ids" ]; then
    echo "No IDs provided, loading all URLs."
    $PYTHON ./load.py
else
    read -r -a selected_ids <<< "$raw_ids"
    echo "Selected IDs: ${selected_ids[*]}"
    $PYTHON ./load.py "${selected_ids[@]}"
fi

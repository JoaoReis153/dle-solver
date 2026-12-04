#!/usr/bin/env bash

set -e

cd "$(dirname "$0")"
source ./setup.sh

source ./run.sh load.py "Select URLs to load database by ID (space-separated):"
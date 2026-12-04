#!/usr/bin/env bash

set -e

cd "$(dirname "$0")"
source ./setup.sh

source ./run.sh main.py "Select URLs by ID (space-separated):"
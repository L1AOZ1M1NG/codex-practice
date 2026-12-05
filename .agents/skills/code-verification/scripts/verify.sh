#!/bin/bash
set -e

git status --short
git diff --check
python3 -B -m unittest -v
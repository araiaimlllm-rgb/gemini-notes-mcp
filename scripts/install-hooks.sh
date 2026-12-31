#!/bin/sh
# Installs scripts/pre-commit as this clone's git hook.
set -e
cp scripts/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
echo "Installed the pre-commit hook."

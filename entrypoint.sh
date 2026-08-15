#!/bin/sh
[ -f .env ] && . ./.env
export PYTHONPATH="${FAMILIAR_PLUGINS}:${STUDIO_PLUGINS}:${PYTHONPATH}"

uv run --env-file=.env familiar
# exec familiar

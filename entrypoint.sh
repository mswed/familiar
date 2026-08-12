#!/bin/sh
[ -f .env ] && . ./.env
export PYTHONPATH="${FAMILIAR_PLUGINS}:${STUDIO_PLUGINS}:${PYTHONPATH}"
exec familiar

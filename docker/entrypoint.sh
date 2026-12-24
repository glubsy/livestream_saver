#!/bin/bash
set -e

cd /app
exec python ./livestream_saver.py "$@"

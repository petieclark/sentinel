#!/bin/bash
# Quick start script for Sentinel Web UI

cd "$(dirname "$0")"
source .venv/bin/activate
python -m sentinel --serve

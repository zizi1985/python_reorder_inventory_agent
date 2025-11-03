#!/bin/bash
# Simple helper to load .env (if present) and run the Flask app
if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
fi
python app.py

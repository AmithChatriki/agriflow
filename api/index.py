# Vercel entry point: serves the Flask backend as a serverless function.
# vercel.json sends every /api/* request here; Flask still sees the original path.
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app import app  # noqa: E402,F401

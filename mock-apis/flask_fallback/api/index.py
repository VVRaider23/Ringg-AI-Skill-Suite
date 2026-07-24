"""Vercel serverless entrypoint.

Serves the SAME Flask app defined in ../app.py — one source of truth, no duplicated
mock to drift. Vercel's Python runtime detects the module-level `app` WSGI callable
and serves it; `vercel.json` rewrites every route to this function.

Deploy: from `mock-apis/flask_fallback/`, run `vercel deploy` (see ../../DEPLOY.md).
"""
import os
import sys

# Make ../app.py importable (project root is the parent of this api/ dir).
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402  — the Flask WSGI app object Vercel serves

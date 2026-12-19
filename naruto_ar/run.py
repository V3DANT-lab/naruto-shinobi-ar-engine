#!/usr/bin/env python3
"""Entry point for the Naruto — Shinobi AR Engine.

Usage:
    python naruto_ar/run.py [--demo] [--camera N] [--style NAME]

Styles: rasengan, chidori, shadow_clone, rasenshuriken
"""

from naruto_ar.app import main

if __name__ == "__main__":
    raise SystemExit(main())

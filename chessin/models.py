# chessin/models.py
"""
Django model discovery bridge.

Django only auto-scans `app/models.py`.
All actual models live in `db_models/`.
This file imports them so Django can register them.
"""

from chessin.db_models.db_account import Account

__all__ = ['Account']
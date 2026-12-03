"""
database.py - Conexão com o SQLite.
(Equivale ao database.py da locadora, mas usando o módulo sqlite3 do próprio Python.)
"""
import os
import sqlite3
from flask import g

BASEDIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASEDIR, "estudos.db"))


def get_db():
    """Abre (uma vez por requisição) a conexão com o banco."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row      # permite acessar colunas por nome
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Cria as tabelas se ainda não existirem (como o db.create_all() da locadora)."""
    from models import SCHEMA
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()

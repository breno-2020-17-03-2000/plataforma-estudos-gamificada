"""
auth.py - Autenticação por token (RF01 / RNF02 Segurança).
O login devolve um token; o cliente manda esse token no cabeçalho Authorization.
"""
from functools import wraps
from flask import request, jsonify, g
from database import get_db


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "").strip()
        if not token:
            return jsonify({"erro": "Faça login para continuar."}), 401
        usuario = get_db().execute(
            "SELECT * FROM usuarios WHERE token = ?", (token,)
        ).fetchone()
        if usuario is None:
            return jsonify({"erro": "Sessão inválida. Faça login novamente."}), 401
        g.usuario = usuario          # fica disponível para as rotas
        return f(*args, **kwargs)
    return wrapper

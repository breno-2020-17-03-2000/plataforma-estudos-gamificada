"""
routes/usuarios.py - Módulo de Usuários: cadastro, login, perfil e rotina (RF01, RF10).
"""
import re
import secrets
import sqlite3
from flask import Blueprint, jsonify, request, g
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db
from auth import login_required
from models import nivel_por_pontos

usuarios_bp = Blueprint("usuarios_bp", __name__)


@usuarios_bp.route("/usuarios", methods=["POST"])
def cadastrar_usuario():
    dados = request.get_json(silent=True) or {}
    nickname = (dados.get("nickname") or "").strip()
    email = (dados.get("email") or "").strip().lower()
    senha = dados.get("senha") or ""

    if not nickname or not email or not senha:
        return jsonify({"erro": "Informe nickname, e-mail e senha."}), 400
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return jsonify({"erro": "E-mail inválido."}), 400
    if len(senha) < 4:
        return jsonify({"erro": "A senha deve ter pelo menos 4 caracteres."}), 400

    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO usuarios (nickname, email, senha_hash) VALUES (?,?,?)",
            (nickname, email, generate_password_hash(senha)))   # senha NUNCA é salva pura
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"erro": "Nickname ou e-mail já cadastrado."}), 409
    return jsonify({"mensagem": "Usuário cadastrado com sucesso", "id": cur.lastrowid}), 201


@usuarios_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True) or {}
    email = (dados.get("email") or "").strip().lower()
    senha = dados.get("senha") or ""

    db = get_db()
    u = db.execute("SELECT * FROM usuarios WHERE email=?", (email,)).fetchone()
    if u is None or not check_password_hash(u["senha_hash"], senha):
        return jsonify({"erro": "E-mail ou senha incorretos."}), 401

    token = secrets.token_hex(16)
    db.execute("UPDATE usuarios SET token=? WHERE id=?", (token, u["id"]))
    db.commit()
    return jsonify({"token": token, "nickname": u["nickname"]})


@usuarios_bp.route("/perfil", methods=["GET"])
@login_required
def perfil():
    u = g.usuario
    return jsonify({
        "id": u["id"], "nickname": u["nickname"], "email": u["email"],
        "pontos": u["pontos"], "nivel": nivel_por_pontos(u["pontos"]),
        "pontos_proximo_nivel": 100 - (u["pontos"] % 100),
        "periodo_estudo": u["periodo_estudo"],
    })


@usuarios_bp.route("/rotina", methods=["PUT"])
@login_required
def definir_rotina():
    """RF10: o usuário informa o período que pretende dedicar aos estudos (HH:MM-HH:MM)."""
    dados = request.get_json(silent=True) or {}
    periodo = (dados.get("periodo_estudo") or "").strip()
    m = re.match(r"^([01]\d|2[0-3]):([0-5]\d)-([01]\d|2[0-3]):([0-5]\d)$", periodo)
    if not m or periodo.split("-")[0] >= periodo.split("-")[1]:
        return jsonify({"erro": "Use o formato HH:MM-HH:MM com início antes do fim (ex.: 19:00-21:00)."}), 400

    db = get_db()
    db.execute("UPDATE usuarios SET periodo_estudo=? WHERE id=?", (periodo, g.usuario["id"]))
    db.commit()
    return jsonify({"mensagem": "Rotina de estudos atualizada", "periodo_estudo": periodo})

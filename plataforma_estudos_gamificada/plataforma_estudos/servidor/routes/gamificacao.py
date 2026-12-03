"""
routes/gamificacao.py - Ranking global (RF07) e insígnias (RF06).
"""
from flask import Blueprint, jsonify, g
from database import get_db
from auth import login_required
from models import nivel_por_pontos
from services.gamificacao import INSIGNIAS

gamificacao_bp = Blueprint("gamificacao_bp", __name__)


@gamificacao_bp.route("/ranking", methods=["GET"])
@login_required
def ranking():
    linhas = get_db().execute(
        "SELECT id, nickname, pontos FROM usuarios ORDER BY pontos DESC, nickname LIMIT 10").fetchall()
    return jsonify([{
        "posicao": i + 1, "nickname": l["nickname"], "pontos": l["pontos"],
        "nivel": nivel_por_pontos(l["pontos"]), "voce": l["id"] == g.usuario["id"],
    } for i, l in enumerate(linhas)])


@gamificacao_bp.route("/insignias", methods=["GET"])
@login_required
def listar_insignias():
    """Todas as insígnias do catálogo, marcando quais o usuário já conquistou."""
    ganhas = {r["codigo"]: r["conquistada_em"] for r in get_db().execute(
        "SELECT codigo, conquistada_em FROM insignias_usuario WHERE id_usuario=?",
        (g.usuario["id"],))}
    return jsonify([{
        "codigo": c, "nome": nome, "descricao": desc,
        "conquistada": c in ganhas, "conquistada_em": ganhas.get(c),
    } for c, (nome, desc, _) in INSIGNIAS.items()])

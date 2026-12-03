"""
routes/notificacoes.py - Módulo de Notificações (RF08).
"""
from flask import Blueprint, jsonify, g
from database import get_db
from auth import login_required
from services import notificacoes

notificacoes_bp = Blueprint("notificacoes_bp", __name__)


@notificacoes_bp.route("/notificacoes", methods=["GET"])
@login_required
def listar_notificacoes():
    db = get_db()
    notificacoes.gerar_alertas(db, g.usuario["id"])      # cria alertas de prazo/check-in
    linhas = db.execute(
        "SELECT id, mensagem, lida, criada_em FROM notificacoes WHERE id_usuario=? ORDER BY id DESC",
        (g.usuario["id"],)).fetchall()
    return jsonify([dict(l) for l in linhas])


@notificacoes_bp.route("/notificacoes/ler", methods=["PUT"])
@login_required
def marcar_lidas():
    db = get_db()
    db.execute("UPDATE notificacoes SET lida=1 WHERE id_usuario=?", (g.usuario["id"],))
    db.commit()
    return jsonify({"mensagem": "Notificações marcadas como lidas."})

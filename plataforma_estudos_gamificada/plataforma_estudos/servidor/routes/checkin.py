"""
routes/checkin.py - Módulo de Check-in (RF04).
Um check-in por dia; informa quantas horas a pessoa pretende estudar (janelaTempoHoras).
"""
from datetime import datetime, date
from flask import Blueprint, jsonify, request, g
from database import get_db
from auth import login_required
from models import PONTOS_CHECKIN
from services import gamificacao

checkin_bp = Blueprint("checkin_bp", __name__)


@checkin_bp.route("/checkins", methods=["POST"])
@login_required
def registrar_checkin():
    dados = request.get_json(silent=True) or {}
    try:
        horas = float(dados.get("janela_horas"))
    except (TypeError, ValueError):
        return jsonify({"erro": "Informe um número de horas válido."}), 400
    if not 0 < horas <= 16:
        return jsonify({"erro": "As horas devem estar entre 0 e 16."}), 400

    db = get_db()
    ja_fez = db.execute("SELECT 1 FROM checkins WHERE id_usuario=? AND date(data_hora)=?",
                        (g.usuario["id"], str(date.today()))).fetchone()
    if ja_fez:
        return jsonify({"erro": "Você já fez o check-in de hoje."}), 409

    db.execute("INSERT INTO checkins (id_usuario, data_hora, janela_horas) VALUES (?,?,?)",
               (g.usuario["id"], datetime.now().strftime("%Y-%m-%d %H:%M:%S"), horas))
    gamificacao.dar_pontos(db, g.usuario["id"], PONTOS_CHECKIN)
    novas = gamificacao.checar_insignias(db, g.usuario["id"])
    db.commit()
    resumo = gamificacao.resumo_usuario(db, g.usuario["id"])
    return jsonify({"mensagem": "Check-in registrado!", "pontos_ganhos": PONTOS_CHECKIN,
                    "pontos_total": resumo["pontos"], "novas_insignias": novas}), 201


@checkin_bp.route("/checkins", methods=["GET"])
@login_required
def listar_checkins():
    linhas = get_db().execute(
        "SELECT id, data_hora, janela_horas FROM checkins WHERE id_usuario=? ORDER BY id DESC",
        (g.usuario["id"],)).fetchall()
    return jsonify([dict(l) for l in linhas])

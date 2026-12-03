"""
routes/tarefas.py - Módulo de Tarefas (RF02 e RF03).
A rota PUT /tarefas/<id>/concluir segue o diagrama de sequência:
  404 não existe | 409 já concluída | 422 dependência pendente | 200 ok (+pontos +insígnias)
"""
from datetime import date, datetime
from flask import Blueprint, jsonify, request, g
from database import get_db
from auth import login_required
from models import PRIORIDADES
from services import gamificacao, notificacoes

tarefas_bp = Blueprint("tarefas_bp", __name__)


def _buscar_tarefa(db, id_tarefa):
    """Busca uma tarefa que pertença ao usuário logado."""
    return db.execute("SELECT * FROM tarefas WHERE id=? AND id_usuario=?",
                      (id_tarefa, g.usuario["id"])).fetchone()


@tarefas_bp.route("/tarefas", methods=["GET"])
@login_required
def listar_tarefas():
    linhas = get_db().execute(
        """SELECT t.*, d.titulo AS dependencia_titulo
           FROM tarefas t LEFT JOIN tarefas d ON d.id = t.id_dependencia
           WHERE t.id_usuario=? ORDER BY t.prazo, t.id""", (g.usuario["id"],)).fetchall()
    return jsonify([dict(l) for l in linhas])


@tarefas_bp.route("/tarefas", methods=["POST"])
@login_required
def cadastrar_tarefa():
    dados = request.get_json(silent=True) or {}
    titulo = (dados.get("titulo") or "").strip()
    prioridade = (dados.get("prioridade") or "").strip().lower()
    prazo = (dados.get("prazo") or "").strip()
    id_dep = dados.get("id_dependencia")

    if not titulo:
        return jsonify({"erro": "Informe o título da tarefa."}), 400
    if prioridade not in PRIORIDADES:
        return jsonify({"erro": "Prioridade deve ser: baixa, media ou alta."}), 400
    try:
        prazo_data = date.fromisoformat(prazo)
    except ValueError:
        return jsonify({"erro": "Prazo inválido. Use AAAA-MM-DD."}), 400

    db = get_db()
    if id_dep is not None:
        if _buscar_tarefa(db, id_dep) is None:
            return jsonify({"erro": "Tarefa de dependência não encontrada."}), 404

    cur = db.execute(
        """INSERT INTO tarefas (id_usuario, titulo, texto, prioridade, prazo, id_dependencia)
           VALUES (?,?,?,?,?,?)""",
        (g.usuario["id"], titulo, (dados.get("texto") or "").strip(), prioridade,
         str(prazo_data), id_dep))
    db.commit()
    return jsonify({"mensagem": "Tarefa cadastrada com sucesso", "id": cur.lastrowid}), 201


@tarefas_bp.route("/tarefas/<int:id>", methods=["DELETE"])
@login_required
def excluir_tarefa(id):
    db = get_db()
    if _buscar_tarefa(db, id) is None:
        return jsonify({"erro": "Tarefa não encontrada."}), 404

    # Não deixa excluir se outra tarefa depende dela (manteria a árvore consistente)
    filha = db.execute("SELECT 1 FROM tarefas WHERE id_dependencia=?", (id,)).fetchone()
    if filha:
        return jsonify({"erro": "Outras tarefas dependem desta. Exclua-as primeiro."}), 400

    db.execute("DELETE FROM tarefas WHERE id=?", (id,))
    db.commit()
    return jsonify({"mensagem": "Tarefa excluída com sucesso."})


@tarefas_bp.route("/tarefas/<int:id>/concluir", methods=["PUT"])
@login_required
def concluir_tarefa(id):
    db = get_db()
    tarefa = _buscar_tarefa(db, id)
    if tarefa is None:
        return jsonify({"erro": "Tarefa não encontrada."}), 404

    if tarefa["status"] == "concluida":                                   # 409
        return jsonify({"erro": "Essa tarefa já foi concluída."}), 409

    if tarefa["id_dependencia"] is not None:                              # 422
        dep = db.execute("SELECT titulo, status FROM tarefas WHERE id=?",
                         (tarefa["id_dependencia"],)).fetchone()
        if dep["status"] != "concluida":
            return jsonify({"erro": f"Bloqueada: conclua antes a tarefa '{dep['titulo']}'."}), 422

    no_prazo = date.today() <= date.fromisoformat(tarefa["prazo"])
    ganhos = gamificacao.calcular_pontos_tarefa(tarefa["prioridade"], no_prazo)

    db.execute("UPDATE tarefas SET status='concluida', concluida_em=? WHERE id=?",
               (datetime.now().strftime("%Y-%m-%d %H:%M"), id))
    gamificacao.dar_pontos(db, g.usuario["id"], ganhos)
    novas = gamificacao.checar_insignias(db, g.usuario["id"])
    db.commit()

    resumo = gamificacao.resumo_usuario(db, g.usuario["id"])
    return jsonify({
        "mensagem": "Tarefa concluída!",
        "pontos_ganhos": ganhos, "no_prazo": no_prazo,
        "pontos_total": resumo["pontos"], "nivel": resumo["nivel"],
        "novas_insignias": novas,
    })


@tarefas_bp.route("/tarefas/arvore", methods=["GET"])
@login_required
def arvore_tarefas():
    """RF03: devolve as tarefas organizadas em árvore (cada tarefa com suas 'filhas')."""
    linhas = get_db().execute(
        "SELECT id, titulo, prioridade, prazo, status, id_dependencia FROM tarefas "
        "WHERE id_usuario=? ORDER BY prazo, id", (g.usuario["id"],)).fetchall()
    nos = {l["id"]: {**dict(l), "filhas": []} for l in linhas}
    raizes = []
    for no in nos.values():
        pai = nos.get(no["id_dependencia"])
        (pai["filhas"] if pai else raizes).append(no)
    return jsonify(raizes)

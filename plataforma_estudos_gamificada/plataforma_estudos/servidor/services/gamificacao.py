"""
services/gamificacao.py - Módulo de Gamificação: pontos (RF05) e insígnias (RF06).
Toda a regra de negócio fica aqui, e não nas rotas (boa separação de responsabilidades).
"""
from datetime import datetime
from models import PONTOS_POR_PRIORIDADE, BONUS_NO_PRAZO, nivel_por_pontos
from services import notificacoes

# Catálogo de insígnias: codigo -> (nome, descrição, função que diz se o usuário merece)
# Cada função recebe um dicionário de estatísticas do usuário.
INSIGNIAS = {
    "primeiros_passos": ("Primeiros Passos", "Concluir 1 tarefa",
                         lambda s: s["tarefas"] >= 1),
    "focado":           ("Focado", "Concluir 5 tarefas",
                         lambda s: s["tarefas"] >= 5),
    "mestre_das_tarefas": ("Mestre das Tarefas", "Concluir 10 tarefas",
                           lambda s: s["tarefas"] >= 10),
    "constante":        ("Constante", "Fazer 3 check-ins",
                         lambda s: s["checkins"] >= 3),
    "centenario":       ("Centenário", "Alcançar 100 pontos",
                         lambda s: s["pontos"] >= 100),
    "veterano":         ("Veterano", "Alcançar 500 pontos",
                         lambda s: s["pontos"] >= 500),
}


def dar_pontos(db, id_usuario, quantidade):
    """Soma pontos ao usuário e devolve o novo total."""
    db.execute("UPDATE usuarios SET pontos = pontos + ? WHERE id = ?", (quantidade, id_usuario))
    return db.execute("SELECT pontos FROM usuarios WHERE id = ?", (id_usuario,)).fetchone()["pontos"]


def calcular_pontos_tarefa(prioridade, concluida_no_prazo):
    pontos = PONTOS_POR_PRIORIDADE[prioridade]
    if concluida_no_prazo:
        pontos += BONUS_NO_PRAZO
    return pontos


def checar_insignias(db, id_usuario):
    """Verifica todas as insígnias e concede as novas. Devolve a lista das recém-conquistadas."""
    stats = {
        "tarefas": db.execute(
            "SELECT COUNT(*) c FROM tarefas WHERE id_usuario=? AND status='concluida'",
            (id_usuario,)).fetchone()["c"],
        "checkins": db.execute(
            "SELECT COUNT(*) c FROM checkins WHERE id_usuario=?", (id_usuario,)).fetchone()["c"],
        "pontos": db.execute(
            "SELECT pontos FROM usuarios WHERE id=?", (id_usuario,)).fetchone()["pontos"],
    }
    ja_tem = {r["codigo"] for r in db.execute(
        "SELECT codigo FROM insignias_usuario WHERE id_usuario=?", (id_usuario,))}

    novas = []
    for codigo, (nome, descricao, criterio) in INSIGNIAS.items():
        if codigo not in ja_tem and criterio(stats):
            db.execute(
                "INSERT INTO insignias_usuario (id_usuario, codigo, conquistada_em) VALUES (?,?,?)",
                (id_usuario, codigo, datetime.now().strftime("%Y-%m-%d %H:%M")))
            notificacoes.criar(db, id_usuario, f"Nova insígnia conquistada: {nome}!",
                               f"insignia-{codigo}")
            novas.append({"codigo": codigo, "nome": nome, "descricao": descricao})
    return novas


def resumo_usuario(db, id_usuario):
    u = db.execute("SELECT * FROM usuarios WHERE id=?", (id_usuario,)).fetchone()
    return {"pontos": u["pontos"], "nivel": nivel_por_pontos(u["pontos"])}

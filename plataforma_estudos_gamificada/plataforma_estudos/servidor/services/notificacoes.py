"""
services/notificacoes.py - Módulo de Notificações (RF08).
Em vez de push de celular, as notificações ficam salvas no banco e o
cliente de terminal as mostra.
"""
from datetime import datetime, date, timedelta


def criar(db, id_usuario, mensagem, chave=None):
    """Cria uma notificação. Se 'chave' já existir para o usuário, ignora (sem repetir)."""
    db.execute(
        "INSERT OR IGNORE INTO notificacoes (id_usuario, mensagem, criada_em, chave) VALUES (?,?,?,?)",
        (id_usuario, mensagem, datetime.now().strftime("%Y-%m-%d %H:%M"), chave),
    )


def gerar_alertas(db, id_usuario):
    """Gera alertas de prazo e de check-in (chamado ao listar notificações)."""
    hoje = date.today()
    amanha = hoje + timedelta(days=1)

    pendentes = db.execute(
        "SELECT id, titulo, prazo FROM tarefas WHERE id_usuario=? AND status='pendente'",
        (id_usuario,),
    ).fetchall()

    for t in pendentes:
        prazo = date.fromisoformat(t["prazo"])
        if prazo < hoje:
            criar(db, id_usuario, f"ATRASADA: a tarefa '{t['titulo']}' venceu em {t['prazo']}.",
                  f"atraso-{t['id']}")
        elif prazo == hoje:
            criar(db, id_usuario, f"HOJE é o prazo da tarefa '{t['titulo']}'.",
                  f"hoje-{t['id']}-{hoje}")
        elif prazo == amanha:
            criar(db, id_usuario, f"Amanhã vence a tarefa '{t['titulo']}'.",
                  f"amanha-{t['id']}")

    fez_checkin = db.execute(
        "SELECT 1 FROM checkins WHERE id_usuario=? AND date(data_hora)=?",
        (id_usuario, str(hoje)),
    ).fetchone()
    if not fez_checkin:
        criar(db, id_usuario, "Você ainda não fez o check-in de hoje!", f"checkin-{hoje}")

    db.commit()

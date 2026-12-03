"""
models.py - Estrutura das tabelas (inspirado no diagrama de classes).

Classe do diagrama   -> Tabela
Usuario              -> usuarios
Tarefa / ArvTarefas  -> tarefas  (coluna id_dependencia forma a ÁRVORE de tarefas)
Insignia             -> insignias_usuario (quais insígnias cada usuário já ganhou)
CheckIn              -> checkins
(notificações)       -> notificacoes
RankingGlobal        -> não precisa de tabela: é uma consulta ordenada por pontos
"""

SCHEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nickname      TEXT NOT NULL UNIQUE,
    email         TEXT NOT NULL UNIQUE,
    senha_hash    TEXT NOT NULL,
    token         TEXT,
    pontos        INTEGER NOT NULL DEFAULT 0,
    periodo_estudo TEXT                      -- RF10: ex. "19:00-21:00"
);

CREATE TABLE IF NOT EXISTS tarefas (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario     INTEGER NOT NULL REFERENCES usuarios(id),
    titulo         TEXT NOT NULL,
    texto          TEXT,
    prioridade     TEXT NOT NULL,            -- baixa | media | alta
    prazo          TEXT NOT NULL,            -- AAAA-MM-DD
    status         TEXT NOT NULL DEFAULT 'pendente',   -- pendente | concluida
    id_dependencia INTEGER REFERENCES tarefas(id),     -- tarefa que precisa ser feita ANTES
    concluida_em   TEXT
);

CREATE TABLE IF NOT EXISTS insignias_usuario (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario  INTEGER NOT NULL REFERENCES usuarios(id),
    codigo      TEXT NOT NULL,
    conquistada_em TEXT NOT NULL,
    UNIQUE (id_usuario, codigo)
);

CREATE TABLE IF NOT EXISTS checkins (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario  INTEGER NOT NULL REFERENCES usuarios(id),
    data_hora   TEXT NOT NULL,
    janela_horas REAL NOT NULL               -- quantas horas pretende estudar
);

CREATE TABLE IF NOT EXISTS notificacoes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario  INTEGER NOT NULL REFERENCES usuarios(id),
    mensagem    TEXT NOT NULL,
    lida        INTEGER NOT NULL DEFAULT 0,
    criada_em   TEXT NOT NULL,
    chave       TEXT,                        -- evita alerta repetido no mesmo dia
    UNIQUE (id_usuario, chave)
);
"""

PRIORIDADES = ("baixa", "media", "alta")

# Pontos ganhos ao concluir uma tarefa, de acordo com a prioridade (RF05)
PONTOS_POR_PRIORIDADE = {"baixa": 10, "media": 20, "alta": 30}
BONUS_NO_PRAZO = 5
PONTOS_CHECKIN = 5


def nivel_por_pontos(pontos):
    """A cada 100 pontos o usuário sobe 1 nível."""
    return pontos // 100 + 1


def linha_para_dict(linha):
    return dict(linha) if linha is not None else None

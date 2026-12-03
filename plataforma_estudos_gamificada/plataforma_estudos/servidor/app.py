"""
app.py - Ponto de entrada do SERVIDOR (API Flask + SQLite).
Rode com:  python app.py
"""
import sqlite3
from flask import Flask, jsonify
from database import close_db, init_db
from routes.usuarios import usuarios_bp
from routes.tarefas import tarefas_bp
from routes.checkin import checkin_bp
from routes.gamificacao import gamificacao_bp
from routes.notificacoes import notificacoes_bp

app = Flask(__name__)
app.teardown_appcontext(close_db)

# Registro dos Blueprints (um por módulo, como na locadora)
app.register_blueprint(usuarios_bp)
app.register_blueprint(tarefas_bp)
app.register_blueprint(checkin_bp)
app.register_blueprint(gamificacao_bp)
app.register_blueprint(notificacoes_bp)


@app.route("/")
def index():
    return {"status": "API da Plataforma de Estudos Gamificada rodando com SQLite!"}


@app.errorhandler(sqlite3.OperationalError)
def banco_indisponivel(e):
    """Do diagrama de sequência: se o banco cair, responde 503."""
    return jsonify({"erro": "Banco de dados indisponível. Tente novamente."}), 503


# Cria as tabelas automaticamente ao iniciar
init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

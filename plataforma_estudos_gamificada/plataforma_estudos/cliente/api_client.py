"""
api_client.py - Única camada do CLIENTE que fala com o servidor (igual ao da locadora).
As telas nunca usam 'requests' diretamente: chamam as funções daqui.

Toda função devolve uma tupla (ok, dados):
ok=True  -> dados é a resposta do servidor
ok=False -> dados é a mensagem de erro (texto) para mostrar ao usuário
"""
import os
import requests

BASE_URL = os.environ.get("API_URL", "http://127.0.0.1:5000")

_token = None   # guarda o token do usuário logado


def _chamar(metodo, caminho, json=None):
    headers = {"Authorization": f"Bearer {_token}"} if _token else {}
    try:
        res = requests.request(metodo, BASE_URL + caminho, json=json, headers=headers, timeout=5)
    except requests.exceptions.RequestException:
        return False, "Não foi possível conectar ao servidor. Ele está rodando?"
    try:
        corpo = res.json()
    except ValueError:
        corpo = {}
    if res.ok:
        return True, corpo
    return False, corpo.get("erro", f"Erro {res.status_code}")


def logado():
    return _token is not None


def sair():
    global _token
    _token = None


# ---------- Usuários ----------
def cadastrar_usuario(nickname, email, senha):
    return _chamar("POST", "/usuarios", {"nickname": nickname, "email": email, "senha": senha})


def login(email, senha):
    global _token
    ok, dados = _chamar("POST", "/login", {"email": email, "senha": senha})
    if ok:
        _token = dados["token"]
    return ok, dados


def get_perfil():
    return _chamar("GET", "/perfil")


def put_rotina(periodo):
    return _chamar("PUT", "/rotina", {"periodo_estudo": periodo})


# ---------- Tarefas ----------
def get_tarefas():
    return _chamar("GET", "/tarefas")


def get_arvore():
    return _chamar("GET", "/tarefas/arvore")


def post_tarefa(dados):
    return _chamar("POST", "/tarefas", dados)


def delete_tarefa(id_tarefa):
    return _chamar("DELETE", f"/tarefas/{id_tarefa}")


def put_concluir(id_tarefa):
    return _chamar("PUT", f"/tarefas/{id_tarefa}/concluir")


# ---------- Check-in ----------
def post_checkin(horas):
    return _chamar("POST", "/checkins", {"janela_horas": horas})


def get_checkins():
    return _chamar("GET", "/checkins")


# ---------- Gamificação ----------
def get_ranking():
    return _chamar("GET", "/ranking")


def get_insignias():
    return _chamar("GET", "/insignias")


# ---------- Notificações ----------
def get_notificacoes():
    return _chamar("GET", "/notificacoes")


def put_notificacoes_lidas():
    return _chamar("PUT", "/notificacoes/ler")

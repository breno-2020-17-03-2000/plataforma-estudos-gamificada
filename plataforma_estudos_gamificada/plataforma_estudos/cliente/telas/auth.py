"""telas/auth.py - Cadastro e login (RF01)."""
import api_client as api
from telas.util import titulo, ler, erro, sucesso, pausar


def tela_cadastro():
    titulo("CADASTRO")
    nickname = ler("Nickname: ")
    email = ler("E-mail: ")
    senha = ler("Senha: ")
    ok, dados = api.cadastrar_usuario(nickname, email, senha)
    if ok:
        sucesso("Cadastro realizado! Agora faça login.")
    else:
        erro(dados)
    pausar()


def tela_login():
    titulo("LOGIN")
    email = ler("E-mail: ")
    senha = ler("Senha: ")
    ok, dados = api.login(email, senha)
    if ok:
        sucesso(f"Bem-vindo(a), {dados['nickname']}!")
    else:
        erro(dados)
    pausar()
    return ok

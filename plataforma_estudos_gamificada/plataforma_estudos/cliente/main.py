"""
main.py - Ponto de entrada do CLIENTE (aplicação de terminal).
Rode com:  python main.py   (o servidor precisa estar rodando)
"""
import api_client as api
from telas import auth, tarefas, gamificacao, rotina
from telas.util import titulo, ler, erro, pausar


def pagina(funcao):
    """Executa uma tela simples e espera o Enter."""
    funcao()
    pausar()


def menu_principal():
    while True:
        ok, notifs = api.get_notificacoes()
        nao_lidas = sum(1 for n in notifs if not n["lida"]) if ok else 0
        titulo("PLATAFORMA DE ESTUDOS GAMIFICADA")
        print("  1 - Minhas tarefas")
        print("  2 - Check-in diário")
        print("  3 - Meu perfil (pontos e nível)")
        print("  4 - Insígnias")
        print("  5 - Ranking global")
        print(f"  6 - Notificações ({nao_lidas} novas)")
        print("  7 - Definir rotina de estudos")
        print("  8 - Histórico de check-ins")
        print("  0 - Sair da conta")
        escolha = ler("Escolha: ")

        if escolha == "1":
            tarefas.menu()
        elif escolha == "2":
            pagina(rotina.checkin)
        elif escolha == "3":
            pagina(gamificacao.perfil)
        elif escolha == "4":
            pagina(gamificacao.insignias)
        elif escolha == "5":
            pagina(gamificacao.ranking)
        elif escolha == "6":
            pagina(rotina.notificacoes)
        elif escolha == "7":
            pagina(rotina.definir_rotina)
        elif escolha == "8":
            pagina(rotina.historico_checkins)
        elif escolha == "0":
            api.sair()
            return
        else:
            erro("Opção inválida.")


def main():
    while True:
        titulo("BEM-VINDO À PLATAFORMA DE ESTUDOS")
        print("  1 - Fazer login")
        print("  2 - Cadastrar-se")
        print("  0 - Encerrar programa")
        escolha = ler("Escolha: ")
        if escolha == "1":
            if auth.tela_login():
                menu_principal()
        elif escolha == "2":
            auth.tela_cadastro()
        elif escolha == "0":
            print("Até logo e bons estudos!")
            return
        else:
            erro("Opção inválida.")


if __name__ == "__main__":
    main()

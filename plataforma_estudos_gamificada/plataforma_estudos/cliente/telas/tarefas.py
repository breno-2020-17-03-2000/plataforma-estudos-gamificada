"""telas/tarefas.py - Gerenciamento de tarefas e árvore de dependências (RF02, RF03)."""
import api_client as api
from telas.util import titulo, ler, erro, sucesso, pausar, ler_data, formatar_data

SIMBOLO = {"pendente": "[ ]", "concluida": "[x]"}


def _mostrar_novas_insignias(dados):
    for ins in dados.get("novas_insignias", []):
        print(f"   *** NOVA INSÍGNIA: {ins['nome']} ({ins['descricao']}) ***")


def listar():
    titulo("MINHAS TAREFAS")
    ok, tarefas = api.get_tarefas()
    if not ok:
        erro(tarefas)
        return
    if not tarefas:
        print("Nenhuma tarefa cadastrada.")
        return
    print(f"{'ID':<4}{'St':<5}{'Prioridade':<11}{'Prazo':<12}{'Título':<28}Depende de")
    print("-" * 75)
    for t in tarefas:
        dep = t["dependencia_titulo"] or "-"
        print(f"{t['id']:<4}{SIMBOLO[t['status']]:<5}{t['prioridade']:<11}"
            f"{formatar_data(t['prazo']):<12}{t['titulo'][:26]:<28}{dep}")


def cadastrar():
    titulo("NOVA TAREFA")
    dados = {"titulo": ler("Título: "), "texto": ler("Descrição (opcional): ")}
    dados["prioridade"] = ler("Prioridade (baixa/media/alta): ").lower()
    prazo = ler_data("Prazo (DD/MM/AAAA): ")
    if prazo is None:
        erro("Data inválida.")
        return
    dados["prazo"] = prazo

    dep = ler("ID da tarefa que precisa ser feita ANTES (Enter se nenhuma): ")
    if dep:
        if not dep.isdigit():
            erro("ID inválido.")
            return
        dados["id_dependencia"] = int(dep)

    ok, resp = api.post_tarefa(dados)
    sucesso(resp["mensagem"]) if ok else erro(resp)


def concluir():
    listar()
    id_t = ler("\nID da tarefa a concluir: ")
    if not id_t.isdigit():
        erro("ID inválido.")
        return
    ok, resp = api.put_concluir(int(id_t))
    if not ok:
        erro(resp)
        return
    sucesso(resp["mensagem"])
    bonus = " (bônus por entregar no prazo!)" if resp["no_prazo"] else " (fora do prazo, sem bônus)"
    print(f"   +{resp['pontos_ganhos']} pontos{bonus}")
    print(f"   Total: {resp['pontos_total']} pontos | Nível {resp['nivel']}")
    _mostrar_novas_insignias(resp)


def excluir():
    listar()
    id_t = ler("\nID da tarefa a excluir: ")
    if not id_t.isdigit():
        erro("ID inválido.")
        return
    ok, resp = api.delete_tarefa(int(id_t))
    sucesso(resp["mensagem"]) if ok else erro(resp)


def _imprimir_no(no, prefixo="", ultimo=True):
    conector = "└── " if ultimo else "├── "
    print(f"{prefixo}{conector}{SIMBOLO[no['status']]} #{no['id']} {no['titulo']} "
        f"({no['prioridade']}, {formatar_data(no['prazo'])})")
    novo_prefixo = prefixo + ("    " if ultimo else "│   ")
    for i, filha in enumerate(no["filhas"]):
        _imprimir_no(filha, novo_prefixo, i == len(no["filhas"]) - 1)


def arvore():
    titulo("ÁRVORE DE TAREFAS (pai deve ser concluído antes das filhas)")
    ok, raizes = api.get_arvore()
    if not ok:
        erro(raizes)
        return
    if not raizes:
        print("Nenhuma tarefa cadastrada.")
        return
    for i, raiz in enumerate(raizes):
        _imprimir_no(raiz, "", i == len(raizes) - 1)


def menu():
    opcoes = {"1": ("Listar tarefas", listar), "2": ("Cadastrar tarefa", cadastrar),
            "3": ("Concluir tarefa", concluir), "4": ("Ver árvore de tarefas", arvore),
            "5": ("Excluir tarefa", excluir)}
    while True:
        titulo("TAREFAS")
        for k, (nome, _) in opcoes.items():
            print(f"  {k} - {nome}")
        print("  0 - Voltar")
        escolha = ler("Escolha: ")
        if escolha == "0":
            return
        if escolha in opcoes:
            opcoes[escolha][1]()
            pausar()
        else:
            erro("Opção inválida.")

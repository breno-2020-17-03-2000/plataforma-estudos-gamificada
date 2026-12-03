"""telas/rotina.py - Check-in (RF04), rotina de estudos (RF10) e notificações (RF08)."""
import api_client as api
from telas.util import titulo, ler, erro, sucesso, formatar_data


def checkin():
    titulo("CHECK-IN DIÁRIO")
    horas = ler("Quantas horas pretende estudar hoje? ").replace(",", ".")
    try:
        horas = float(horas)
    except ValueError:
        erro("Digite um número.")
        return
    ok, resp = api.post_checkin(horas)
    if not ok:
        erro(resp)
        return
    sucesso(resp["mensagem"])
    print(f"   +{resp['pontos_ganhos']} pontos | Total: {resp['pontos_total']}")
    for ins in resp["novas_insignias"]:
        print(f"   *** NOVA INSÍGNIA: {ins['nome']} ***")


def historico_checkins():
    titulo("HISTÓRICO DE CHECK-INS")
    ok, lista = api.get_checkins()
    if not ok:
        erro(lista)
        return
    if not lista:
        print("Nenhum check-in ainda.")
    for c in lista:
        print(f"{formatar_data(c['data_hora'])} {c['data_hora'][11:16]} - meta de {c['janela_horas']}h")


def definir_rotina():
    titulo("ROTINA DE ESTUDOS")
    periodo = ler("Período de estudo (HH:MM-HH:MM, ex.: 19:00-21:00): ")
    ok, resp = api.put_rotina(periodo)
    sucesso(f"{resp['mensagem']}: {resp['periodo_estudo']}") if ok else erro(resp)


def notificacoes():
    titulo("NOTIFICAÇÕES")
    ok, lista = api.get_notificacoes()
    if not ok:
        erro(lista)
        return
    if not lista:
        print("Sem notificações.")
        return
    for n in lista:
        marca = " " if n["lida"] else "*"
        print(f"{marca} [{n['criada_em']}] {n['mensagem']}")
    print("\n(* = não lida)")
    api.put_notificacoes_lidas()

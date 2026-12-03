"""telas/gamificacao.py - Perfil, ranking e insígnias (RF05, RF06, RF07)."""
import api_client as api
from telas.util import titulo, erro, formatar_data


def perfil():
    titulo("MEU PERFIL")
    ok, p = api.get_perfil()
    if not ok:
        erro(p)
        return
    barra_cheia = (100 - p["pontos_proximo_nivel"]) // 10
    barra = "#" * barra_cheia + "." * (10 - barra_cheia)
    print(f"Nickname : {p['nickname']}")
    print(f"E-mail   : {p['email']}")
    print(f"Pontos   : {p['pontos']}")
    print(f"Nível    : {p['nivel']}  [{barra}]  faltam {p['pontos_proximo_nivel']} pts p/ o próximo")
    print(f"Rotina   : {p['periodo_estudo'] or 'não definida'}")


def ranking():
    titulo("RANKING GLOBAL (Top 10)")
    ok, linhas = api.get_ranking()
    if not ok:
        erro(linhas)
        return
    print(f"{'Pos':<5}{'Nickname':<20}{'Pontos':<9}Nível")
    print("-" * 42)
    for r in linhas:
        marca = "  <- você" if r["voce"] else ""
        print(f"{r['posicao']:<5}{r['nickname']:<20}{r['pontos']:<9}{r['nivel']}{marca}")


def insignias():
    titulo("INSÍGNIAS")
    ok, lista = api.get_insignias()
    if not ok:
        erro(lista)
        return
    for i in lista:
        if i["conquistada"]:
            print(f"[x] {i['nome']:<20} {i['descricao']}  (em {formatar_data(i['conquistada_em'])})")
        else:
            print(f"[ ] {i['nome']:<20} {i['descricao']}")

"""telas/util.py - Funções auxiliares de entrada/saída no terminal."""
from datetime import datetime


def titulo(texto):
    print("\n" + "=" * 50)
    print(f"  {texto}")
    print("=" * 50)


def ler(msg):
    return input(msg).strip()


def pausar():
    input("\n(Enter para continuar)")


def erro(msg):
    print(f"[ERRO] {msg}")


def sucesso(msg):
    print(f"[OK] {msg}")


def ler_data(msg):
    """Aceita DD/MM/AAAA ou AAAA-MM-DD e devolve AAAA-MM-DD (ou None se inválida)."""
    texto = ler(msg)
    for formato in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(texto, formato).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return None


def formatar_data(iso):
    """AAAA-MM-DD -> DD/MM/AAAA"""
    return datetime.strptime(iso[:10], "%Y-%m-%d").strftime("%d/%m/%Y")

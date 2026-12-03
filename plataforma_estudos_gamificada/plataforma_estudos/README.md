# Plataforma de Estudos Gamificada (Back-end + cliente de terminal)

Sistema **cliente-servidor** em Python, sem interface gráfica: o servidor é uma **API Flask com SQLite**
e o cliente é um **menu de terminal** que conversa com a API (mesma ideia do projeto da locadora).

## Como rodar

Precisa de Python 3.10+.

```bash
pip install flask requests
```

**Terminal 1 - servidor**
```bash
cd servidor
python app.py          # sobe em http://127.0.0.1:5000 e cria o estudos.db sozinho
```

**Terminal 2 - cliente**
```bash
cd cliente
python main.py
```
Se o servidor estiver em outra máquina: `API_URL=http://IP:5000 python main.py`
(no Windows PowerShell: `$env:API_URL="http://IP:5000"; python main.py`).

Também dá para rodar o servidor com Docker: `cd servidor && docker build -t estudos . && docker run -p 5000:5000 estudos`.

## O que foi implementado (e de qual requisito vem)

| Requisito | Implementação |
|---|---|
| RF01 Cadastro e autenticação | Cadastro com senha criptografada (hash) e login que devolve um token |
| RF02 Gerenciamento de tarefas | Criar, listar, concluir e excluir tarefas com prazo e prioridade (baixa/média/alta) |
| RF03 Árvore de tarefas | Cada tarefa pode depender de outra; só conclui depois da "pai". Tela mostra a árvore |
| RF04 Check-in | 1 por dia, informando quantas horas vai estudar (+5 pontos) |
| RF05 Pontos | Baixa=10, média=20, alta=30; +5 de bônus se concluir no prazo. Nível sobe a cada 100 pontos |
| RF06 Insígnias | 6 insígnias automáticas (1/5/10 tarefas, 3 check-ins, 100 e 500 pontos) |
| RF07 Ranking global | Top 10 por pontos |
| RF08 Notificações | Alertas de prazo (amanhã, hoje, atrasada), aviso de check-in e de nova insígnia |
| RF10 Rotina de estudos | Usuário define o período, ex.: `19:00-21:00` |

**Ficou de fora de propósito:** RF09 Loja de cosméticos (e RNF de interface mobile/responsividade, já que não há interface).

## Como usar o menu

1. **Cadastrar-se** (opção 2) e depois **Fazer login** (opção 1).
2. No menu principal:
   - `1` Minhas tarefas -> listar, cadastrar, concluir, ver árvore, excluir
   - `2` Check-in diário
   - `3` Perfil (pontos, nível, barra de progresso)
   - `4` Insígnias (marcadas com `[x]` as conquistadas)
   - `5` Ranking global
   - `6` Notificações
   - `7` Definir rotina de estudos
   - `8` Histórico de check-ins
3. Datas são digitadas como `DD/MM/AAAA`.

**Roteiro de demonstração para o professor:** cadastre 2 usuários -> no primeiro crie a tarefa "Ler capítulo"
-> crie "Fazer exercícios" dependendo da tarefa 1 -> tente concluir a 2 (será **bloqueada**) -> conclua a 1
(ganha pontos + insígnia "Primeiros Passos") -> conclua a 2 -> veja árvore, perfil, ranking e notificações.

## Arquitetura (comparada à locadora)

```
servidor/                         (lado do servidor = "back-end")
  app.py                ← igual ao app.py da locadora: cria o Flask e registra os blueprints
  database.py           ← conexão com o SQLite
  models.py             ← tabelas (as "classes" do diagrama) e constantes de pontos
  auth.py               ← proteção das rotas por token
  routes/               ← uma rota (Blueprint) por módulo, como clientes_1.py/filmes_1.py/locadora.py
      usuarios.py  tarefas.py  checkin.py  gamificacao.py  notificacoes.py
  services/             ← REGRAS DE NEGÓCIO separadas das rotas
      gamificacao.py (pontos e insígnias)   notificacoes.py

cliente/                          (lado do cliente = terminal)
  main.py               ← menus
  api_client.py         ← igual ao api_client.py da locadora: ÚNICO arquivo que usa requests
  telas/                ← equivalente a clientes.py/filmes.py/locacoes.py, mas com print/input
```

Os módulos do servidor correspondem ao **Monólito Modular** descrito no relatório de arquitetura
(Usuários, Tarefas, Gamificação, Notificações) e o cliente/servidor ao estilo **Cliente-Servidor**.

### Diferença para a locadora
A locadora usa Flask-SQLAlchemy (ORM). Aqui foi usado o `sqlite3` que já vem no Python, com SQL escrito
à mão, para não depender de bibliotecas extras. A estrutura de pastas e a divisão em camadas é a mesma.

### Rotas da API
| Método | Rota | O que faz |
|---|---|---|
| POST | /usuarios | cadastra usuário |
| POST | /login | autentica e devolve token |
| GET | /perfil | pontos, nível, rotina |
| PUT | /rotina | define período de estudo |
| GET/POST | /tarefas | lista / cria tarefa |
| DELETE | /tarefas/<id> | exclui tarefa |
| PUT | /tarefas/<id>/concluir | conclui (404/409/422/200 conforme diagrama de sequência) |
| GET | /tarefas/arvore | tarefas em árvore |
| GET/POST | /checkins | histórico / novo check-in |
| GET | /ranking | top 10 |
| GET | /insignias | catálogo + conquistadas |
| GET | /notificacoes | lista (e gera alertas) |
| PUT | /notificacoes/ler | marca como lidas |

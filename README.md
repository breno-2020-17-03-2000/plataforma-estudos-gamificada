# Sistema Plataforma de Estudos Gamificada (`plataforma-estudos-gamificada`)

Segue em anexo o projeto em BackEnd `plataforma-estudos-gamificada` que eu e os meus colegas de turma **Omenrário Costa** e **Gabriel Levi da Silva** 
desenvolvemos para a disciplina de **Engenharia de Software 2** (período **2026-2**), na **Universidade Federal do Piauí (UFPI) — Campus Senador Helvídio 
Nunes de Barros (CSHNB)**, sob orientação do docente **Raí Araújo de Miranda**.

## Sobre o Projeto

Aplicação cliente-servidor em Python com API REST em **Flask** e persistência em **SQLite** voltada para apoiar a organização de estudos e o engajamento de 
estudantes por meio de gamificação. O sistema reúne:

- Cadastro, autenticação via token *Bearer* e consulta de perfil/progresso do usuário;
- Gerenciamento de tarefas com prioridade, prazo e árvore de dependências (`id_dependencia`);
- Registro diário de *check-in* de estudos;
- Pontuação (XP), evolução de nível, *ranking* e desbloqueio automático de insígnias;
- Notificações e alertas inteligentes sem duplicidade;
- Definição de rotina de estudo e comunicação com o cliente via `api_client.py`.

## Tecnologias Utilizadas

- **Python 3**
- **Flask** (API REST e *Blueprints*)
- **SQLite 3** (`sqlite3` nativo com chaves estrangeiras ativas)
- **Werkzeug** (`generate_password_hash` e `check_password_hash`) e **secrets**
- **Requests** (camada cliente em `api_client.py`)

## Como Executar Localmente

1. **Clone o repositório e acesse a pasta do projeto:**
   ```bash
   git clone <url-do-repositorio>
   cd plataforma-estudos-gamificada

2. Crie e ative um ambiente virtual:

   python -m venv .venv
   # Windows (CMD):
   .venv\Scripts\activate.bat
   # Linux / macOS:
   source .venv/bin/activate

3. Instale as dependências:

   pip install flask requests

4. Inicie o servidor Back-End:

   python servidor/app.py

5. Em outro terminal, execute o cliente:

   python cliente/main.py

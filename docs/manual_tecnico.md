# Manual Técnico

## Visão geral

O Gabarita IF é uma plataforma educacional para apoiar estudantes na preparação
para o Exame de Seleção do Instituto Federal do Rio Grande do Norte (IFRN).
Disponibiliza questões de processos seletivos anteriores, simulados e provas,
cadernos de questões e acompanhamento de desempenho.

Inicialmente, o sistema foi desenvolvido tanto como projeto de pesquisa como trabalho
final na disciplina Desenvolvimento de Projeto Integrador do curso Técnico Integrado
em Informática para Internet do IFRN — Campus São Paulo do Potengi. Depois, a iniciativa
passou a ser desenvolvida como projeto de extensão.

**Tecnologias:** Python, Django 5.2.8, SQLite para desenvolvimento (PostgreSQL
também pode ser configurado), HTML, CSS, JavaScript e Bootstrap 5.

## Requisitos

- Python 3.10 ou superior (o projeto usa Django 5.2).
- pip e Git.
- SQLite, incluído no Python, para executar localmente. PostgreSQL é usado na
  configuração de produção com Docker Compose.
- Windows bash, macOS ou Linux. Os comandos abaixo são para Windows
  bash.

As dependências Python estão fixadas em [`requirements.txt`](requirements.txt).

## Instalação local

Siga os passos na ordem para clonar o repositório e configurar o ambiente.

### 1. Clonando o repositório

```bash
git clone https://github.com/gabrielafmaia/gabarita-if.git
cd gabarita-if
```

### 2. Criando e ativando o ambiente virtual

```bash
python -m venv venv
venv\Scripts\Activate.ps1
```

### 3. Instalando as dependências

```bash
pip install -r requirements.txt
```

### 4. Aplicando as migrações

```bash
python manage.py migrate
```

### 5. Criando um superusuário

```bash
python manage.py createsuperuser
```

Siga as instruções e defina um nome de usuário, e-mail e senha.

### 6. Executando o servidor

```bash
python manage.py runserver
```

### 7. Acessando o Django Admin

Abra o navegador e acesse:

```text
http://127.0.0.1:8000/admin/
```

Faça login com o superusuário criado anteriormente.

## Configuração

O Django carrega as variáveis de um arquivo `.env` na raiz usando
`python-dotenv`. Comece copiando `.env.exemplo` para `.env`; nunca coloque
valores reais ou senhas no arquivo de exemplo ou no repositório. Embora exista
uma chave local padrão no código para desenvolvimento, sempre defina uma
`SECRET_KEY` própria no `.env`, especialmente fora do ambiente local.

| Variável | Uso |
| --- | --- |
| `SECRET_KEY` | Chave privada do Django. Gere uma chave exclusiva; não reutilize a do exemplo. |
| `DEBUG` | `True` habilita detalhes de depuração localmente. Use `False` em produção. |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por vírgula; por padrão, `localhost,127.0.0.1`. |
| `DB_ENGINE` | `sqlite` para desenvolvimento; `postgresql` para PostgreSQL. |
| `DB_NAME` | Nome do banco PostgreSQL. O SQLite local usa `db.sqlite3`. |
| `DB_USER`, `DB_PASSWORD` | Usuário e senha do PostgreSQL. Não são necessários com SQLite. |

O `.env.exemplo` vem preparado para SQLite. Para usar PostgreSQL, instale os
requisitos de produção e defina `DB_ENGINE=postgresql`, `DB_NAME`, `DB_USER` e
`DB_PASSWORD` no `.env`. Na configuração atual do Docker Compose, o endereço e
a porta do banco são `db:5432`.

## Arquitetura Django

- `website`: página inicial e apresentação institucional.
- `usuarios`: usuário personalizado autenticado por e-mail, cadastro, login e
  perfil.
- `gabarita_if`: domínio educacional — questões, assuntos, disciplinas, fontes,
  provas e simulados, cadernos, respostas, comentários e desempenho.
- `dashboard`: interface administrativa da aplicação para gerenciar questões,
  avaliações, textos de apoio e usuários.
- `config`: configurações do projeto, URLs raiz, middleware e integração WSGI.

As páginas públicas e as áreas autenticadas são montadas em `config/urls.py`.
As rotas do estudante ficam em `/gabarita-if/`; as rotas de gestão em
`/dashboard/`; login e perfil em `/usuarios/`; e o Django Admin em `/admin/`.

## Modelo de dados

Diagrama resumido dos principais relacionamentos (as tabelas de autenticação
internas do Django foram omitidas):

```mermaid
erDiagram
    USUARIO ||--o{ CADERNO : cria
    USUARIO ||--o{ COMENTARIO : escreve
    USUARIO ||--o{ RESPOSTA_QUESTAO : registra
    USUARIO ||--o{ RESPOSTA_AVALIACAO : realiza
    DISCIPLINA ||--o{ ASSUNTO : possui
    DISCIPLINA ||--o{ QUESTAO : classifica
    FONTE ||--o{ QUESTAO : origina
    FONTE ||--o{ AVALIACAO : origina
    QUESTAO ||--o{ QUESTAO_ASSUNTO : classifica
    ASSUNTO ||--o{ QUESTAO_ASSUNTO : relaciona
    QUESTAO ||--o{ COMENTARIO : recebe
    QUESTAO }o--o{ AVALIACAO : compoe
    QUESTAO }o--o{ CADERNO : organiza
    QUESTAO }o--o{ TEXTO_APOIO : contextualiza
    AVALIACAO ||--o{ RESPOSTA_AVALIACAO : recebe
    RESPOSTA_AVALIACAO ||--o{ RESPOSTA_QUESTAO : agrupa
```

<script type="module">
  import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";

  const diagrams = [];
  for (const codeBlock of document.querySelectorAll("code.language-mermaid")) {
    const diagram = document.createElement("pre");
    diagram.className = "mermaid";
    diagram.textContent = codeBlock.textContent;
    codeBlock.closest("pre").replaceWith(diagram);
    diagrams.push(diagram);
  }

  mermaid.initialize({ startOnLoad: false, securityLevel: "strict" });
  await mermaid.run({ nodes: diagrams });
</script>

`QuestaoAssunto` implementa a relação entre questões e assuntos. `Caderno` e
`Avaliacao` associam várias questões; respostas guardam as tentativas dos
usuários. `TextoApoio` reúne material de apoio associado a questões.

## Perfis e permissões

O projeto não cria grupos de permissões predefinidos. Usa autenticação e
permissões de modelo padrão do Django:

- **Visitante:** acessa as páginas e conteúdos públicos.
- **Usuário autenticado:** acessa recursos que exigem login, como cadernos,
  respostas, comentários e desempenho.
- **Equipe de gestão:** acessa as operações do dashboard somente quando recebe
  as permissões Django correspondentes (por exemplo, adicionar, visualizar,
  alterar ou excluir questões e avaliações). O administrador pode concedê-las
  pelo Django Admin.
- **Superusuário:** possui acesso administrativo completo, conforme o Django.

Não há grupo chamado “estudante” ou “gestor” criado automaticamente. A conta
criada com `createsuperuser` tem privilégios de superusuário; para outros
gestores, crie usuários e atribua apenas as permissões necessárias em
`/admin/`.

## Problemas comuns

- **`python` não foi encontrado:** instale Python 3.10+ e habilite a opção de
  adicionar o Python ao `PATH`. Reabra o bash e confira com
  `python --version`.
- **Erro ao ativar o ambiente virtual no bash:** os passos acima chamam
  diretamente o Python de `.venv`, então não exigem ativação. Se preferir
  ativar, use `.\.venv\Scripts\Activate.ps1`; restrições de execução do sistema
  podem impedir scripts bash.
- **Falha ao instalar dependências:** confira a conexão e a versão do Python;
  atualize o pip usando o comando do passo 3 e repita a instalação. Algumas
  dependências de renderização de PDF podem exigir bibliotecas nativas no
  sistema operacional.
- **Chave secreta não configurada:** confirme que criou `.env` na raiz e
  substituiu o valor de exemplo por uma chave gerada. Não use a chave local
  padrão em produção.
- **Erro de host não permitido:** inclua `localhost` e `127.0.0.1` em
  `ALLOWED_HOSTS` no `.env` para desenvolvimento local.
- **Tabelas ou banco inexistentes:** execute
  `.\.venv\Scripts\python.exe manage.py migrate` antes do `runserver`.
- **Login recusado no Admin:** crie a conta com `createsuperuser` e use o
  e-mail cadastrado como login.

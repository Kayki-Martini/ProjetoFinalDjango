# Acessibilidade e Apoio Acadêmico

Produto mínimo executável para cadastrar recursos de acessibilidade e apoiar o
registro e o acompanhamento de solicitações acadêmicas.

## Objetivo e escopo

O sistema atende ao recorte **solicitação de recursos de acessibilidade e apoio
acadêmico** do Projeto Final — G2 e implementa:

1. cadastro e listagem de recursos ou serviços;
2. cadastro de solicitações com situação inicial aberta;
3. consulta por solicitante/contato, recurso e situação;
4. acompanhamento nas situações aberta, em atendimento e concluída;
5. validação de campos obrigatórios, recursos inexistentes e transições inválidas;
6. mensagens visíveis de sucesso e erro.
7. login individual e separação entre solicitantes e equipe de apoio.

## Perfis e permissões

- **Solicitante:** cria a própria conta na página inicial, cadastra solicitações
  e visualiza apenas as solicitações vinculadas ao seu login.
- **Equipe de apoio:** visualiza todas as solicitações, altera a situação e
  cadastra novos recursos. O perfil é escolhido no formulário **Criar conta**.

O painel administrativo continua disponível em
<http://127.0.0.1:8000/admin/> para um superusuário criado com
`py manage.py createsuperuser`.

## Tecnologia

- Python 3.12
- Django 5.2
- SQLite, por meio do ORM do Django
- HTML e CSS, sem dependências de interface

## Instalação no Windows

Requer Python 3.12 ou compatível. A partir da pasta
`PP_Grupo10_ConectaCampus`, execute no PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r src\requirements.txt
cd src
py manage.py migrate
```

Se a política do PowerShell impedir a ativação, use diretamente:

```powershell
.\.venv\Scripts\python.exe -m pip install -r src\requirements.txt
.\.venv\Scripts\python.exe src\manage.py migrate
```

## Execução

Dentro da pasta `src`, execute:

```powershell
py manage.py runserver
```

Depois abra <http://127.0.0.1:8000/>.

Para validar o projeto:

```powershell
py manage.py check
py manage.py test acessibilidade
py manage.py makemigrations --check --dry-run
```

## Dados de exemplo

Ao executar `migrate`, são cadastrados:

- Leitor de tela;
- Material em formato acessível;
- Orientação de apoio acadêmico.

Esses recursos aparecem imediatamente em **Recursos** e podem ser escolhidos ao
cadastrar uma solicitação.

## Demonstração sugerida

1. Crie uma conta de **Equipe de apoio** e faça login;
2. cadastre um novo recurso;
3. saia e crie uma conta de **Solicitante**;
4. crie uma solicitação vinculada ao recurso;
5. confirme que o solicitante vê apenas os próprios registros;
6. entre como equipe, consulte por solicitante, recurso e situação e altere de
   **Aberta** para **Em atendimento** e depois para **Concluída**;
7. tente enviar uma solicitação sem os campos obrigatórios ou alterar uma
   situação de forma não permitida para demonstrar o tratamento de erro.

## Persistência

Os dados são armazenados no arquivo local `src\db.sqlite3`. Esse arquivo não é
incluído no ZIP: o professor cria o banco vazio com dados de exemplo por meio de
`migrate`.

## Organização

```text
README.md
src/
  manage.py
  requirements.txt
  config/           # Configuração do Django
  acessibilidade/   # Modelos, formulários, regras, páginas e testes
docs/
  modelagem.pdf
  contribuicoes.pdf
```

## Limitações conhecidas

- Não há recuperação de senha por e-mail.
- O cadastro no perfil de equipe é aberto para facilitar a apresentação acadêmica;
  em produção, essa permissão deveria ser aprovada por um administrador.
- Não há integração com e-mail, agenda ou sistemas institucionais.
- Não é possível reabrir uma solicitação concluída.
- O sistema foi pensado para execução local.

Grupo oficial: **10**. Trabalho desenvolvido individualmente por
**Kayki Martini da Silva**, responsável por todas as atividades descritas em
`docs\contribuicoes.pdf`.

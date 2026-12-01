# Sup Gas

Sistema web desenvolvido com Streamlit para administrar as operações de um posto
de serviços chamado **Sup Gas**: pessoas, clientes, funcionários, serviços,
lavação, pet shop, conveniência, vendas, abastecimento e oficina mecânica.

O sistema oferece páginas CRUD para todas as entidades do modelo descrito em
`20261201154337_schema_inicial.sql`.

## Tecnologias

- Python 3.11 ou superior
- Streamlit
- SQLAlchemy
- SQLite para desenvolvimento e testes locais
- MySQL para produção
- gerenciador de pacotes `uv`

## Instalação e execução

Instale o `uv` e execute:

```powershell
uv sync
uv run streamlit run src/app.py
```

O sistema usa SQLite por padrão e cria o arquivo `sup_gas.sqlite3`
automaticamente. Dados iniciais dos tipos de contato, tipos de serviço e locais
de venda também são carregados automaticamente.

## Configuração do MySQL

Em produção, defina a variável de ambiente `APP_ENV=mysql` e configure
`MYSQL_DATABASE_URL` com uma URL SQLAlchemy.

Exemplo no PowerShell:

```powershell
$env:APP_ENV="mysql"
$env:MYSQL_DATABASE_URL="mysql+pymysql://usuario:senha@host:3306/sup_gas"
uv run streamlit run src/app.py
```

No Streamlit Community Cloud, crie o segredo ou variável de ambiente
`MYSQL_DATABASE_URL` e configure `APP_ENV=mysql`.

Também é possível alterar o local do SQLite:

```powershell
$env:SQLITE_DATABASE_PATH="dados/sup_gas.sqlite3"
```

## Implantação no Streamlit Community Cloud

1. Envie o projeto para um repositório Git.
2. Acesse https://share.streamlit.io/
3. Informe o repositório e o arquivo principal `src/app.py`.
4. Configure as variáveis `APP_ENV` e `MYSQL_DATABASE_URL`.
5. Garanta que o MySQL esteja acessível pela nuvem.
# mini_posto

# EnglishConnect

Plataforma de ensino de inglês construída com Django e SQLite.

## Requisitos

- Python 3.13 ou superior
- Ambiente virtual local em `.venv`

## Executar localmente

No PowerShell, a partir da pasta do projeto:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Abra `http://127.0.0.1:8000/`. Para criar um administrador:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

O Django Admin estará em `/admin/`. O cadastro público em `/conta/cadastro/` cria contas comuns, sem acesso ao Admin.

Para produção, copie `.env.example`, defina as variáveis de ambiente correspondentes e nunca use a chave de desenvolvimento.

## Estado atual

A etapa inicial inclui configuração Django, SQLite, usuário personalizado, login, logout, cadastro público e templates básicos. Os grupos `Students` e `Sisters` são criados pelas migrações: cadastros públicos entram em `Students`; atribuir `Sisters` no Admin concede acesso de staff, mas não concede acesso à gestão de usuários, grupos ou permissões.

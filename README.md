# EnglishConnect

Plataforma de ensino de inglês desenvolvida com **Python 3.13, Django 5.2 e SQLite**.

Este guia foi escrito para quem está começando e nunca executou o projeto antes. Siga os passos na ordem. Os comandos abaixo consideram **Windows e PowerShell**.

## 1. O que você precisa instalar

Antes de começar, instale:

1. **Python 3.13**: https://www.python.org/downloads/
   - Durante a instalação no Windows, marque a opção **Add Python to PATH**.
2. **Git**: https://git-scm.com/downloads
3. **Visual Studio Code** (recomendado): https://code.visualstudio.com/

Depois de instalar o Python, abra o PowerShell e confira:

```powershell
py --version
```

O resultado deve indicar Python 3.13.x. Se o comando `py` não funcionar, tente `python --version`.

## 2. Baixar o projeto

Abra o PowerShell e escolha uma pasta para guardar o projeto. Por exemplo:

```powershell
cd $HOME\Documents
```

Clone o repositório:

```powershell
git clone https://github.com/gabhrielribeiro/Plataforma_ingles_conect.git
```

Entre na pasta:

```powershell
cd Plataforma_ingles_conect
```

Essa é a pasta principal do projeto. É nela que está o arquivo `manage.py`.

## 3. Criar o ambiente virtual

O ambiente virtual mantém as bibliotecas deste projeto separadas de outros projetos Python instalados no seu computador.

Crie o ambiente:

```powershell
py -3.13 -m venv .venv
```

Ative-o:

```powershell
.\.venv\Scripts\Activate.ps1
```

Quando estiver ativado, normalmente aparecerá `(.venv)` no começo da linha do terminal.

**Se o PowerShell bloquear a ativação**, execute este comando apenas na janela atual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Depois tente ativar novamente:

```powershell
.\.venv\Scripts\Activate.ps1
```

> Você também pode executar os comandos usando diretamente `.\.venv\Scripts\python.exe`, sem ativar o ambiente virtual.

## 4. Instalar as dependências

Com o terminal dentro da pasta do projeto e o ambiente virtual ativado, execute:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Aguarde a instalação terminar. O arquivo `requirements.txt` contém o Django e as bibliotecas usadas pela configuração do projeto.

## 5. Preparar o banco de dados

Na configuração padrão, o projeto usa SQLite. Não é necessário instalar um servidor de banco de dados para executar localmente.

Execute as migrações:

```powershell
python manage.py migrate
```

Esse comando cria/atualiza as tabelas necessárias no banco de dados local.

## 6. Criar seu usuário administrador

Para acessar o painel administrativo, crie um superusuário:

```powershell
python manage.py createsuperuser
```

O Django solicitará nome de usuário, e-mail (quando aplicável) e senha. Ao digitar a senha, os caracteres não aparecem no terminal; isso é normal.

Guarde os dados de acesso em local seguro.

## 7. Iniciar a plataforma

Execute:

```powershell
python manage.py runserver
```

Quando aparecer uma mensagem informando que o servidor está em execução, abra o navegador:

- **Plataforma:** http://127.0.0.1:8000/
- **Painel administrativo:** http://127.0.0.1:8000/admin/

Para parar o servidor, volte ao terminal e pressione `Ctrl + C`.

## 8. Executar o projeto nas próximas vezes

Depois que o projeto já estiver instalado, você não precisa repetir o clone nem instalar tudo novamente.

Sempre que quiser iniciar:

1. Abra o PowerShell.
2. Entre na pasta do projeto. Exemplo:

   ```powershell
   cd $HOME\Documents\Plataforma_ingles_conect
   ```

3. Ative o ambiente virtual:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

4. Inicie o servidor:

   ```powershell
   python manage.py runserver
   ```

5. Acesse http://127.0.0.1:8000/.

## 9. Problemas comuns

### O comando `py` ou `python` não é reconhecido

O Python pode não estar instalado ou não foi adicionado ao PATH. Reinstale pelo site oficial e marque **Add Python to PATH**. Feche e abra o PowerShell novamente.

### Não consigo ativar o ambiente virtual

No PowerShell, execute:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Aparece erro dizendo que não encontra `manage.py`

Você provavelmente está na pasta errada. Entre na pasta `Plataforma_ingles_conect`:

```powershell
cd $HOME\Documents\Plataforma_ingles_conect
```

Ajuste o caminho caso tenha clonado o projeto em outro local.

### A porta 8000 já está em uso

Inicie o servidor em outra porta:

```powershell
python manage.py runserver 8001
```

Acesse http://127.0.0.1:8001/.

### Alterei o código e quero atualizar o banco

Quando uma alteração incluir mudanças nos modelos, gere e aplique as migrações:

```powershell
python manage.py makemigrations
python manage.py migrate
```

## 10. Acesso e permissões

- O cadastro público, disponível em `/conta/cadastro/`, cria uma conta comum.
- Contas cadastradas publicamente não recebem acesso ao Django Admin.
- O projeto cria os grupos `Students` e `Sisters` pelas migrações.
- Atribuir o grupo `Sisters` pelo Admin concede permissão de staff conforme as permissões configuradas no projeto. Isso não concede automaticamente permissão para administrar usuários, grupos ou permissões.
- O superusuário criado com `createsuperuser` tem acesso administrativo completo.

## 11. Configuração de produção

A execução local acima usa SQLite e arquivos locais. Para produção, o projeto também possui dependências e configurações para serviços externos, como banco de dados via variável `DATABASE_URL` e armazenamento compatível com S3/R2.

O arquivo `.env.example` mostra as variáveis básicas de ambiente. Configure os valores reais no serviço de hospedagem. **Nunca publique senhas, chaves secretas, tokens ou credenciais no GitHub.** Não use a chave de desenvolvimento em produção.

A configuração de produção depende dos serviços e das variáveis definidos no ambiente de hospedagem; não é necessária para seguir os passos de execução local deste README.

---

## Tecnologias

- Python 3.13
- Django 5.2
- SQLite (banco de dados local padrão)
- Django Templates
- HTML, CSS e JavaScript

## Repositório

https://github.com/gabhrielribeiro/Plataforma_ingles_conect

# Inovit
Dashboard interativo conectado a uma base GLPI

## Primeiros passos: 🔍

Estes passos consideram que seu ambiente Git está configurado!

### Clone o repositório remoto:

git clone https://github.com/andreborges22/inovit.git

### Inicie um ambiente virtual:

python -m venv .venv (criando ambiente virtual para isolar as dependências)

#### Ative o ambiente virtual:
 
##### Pelo terminal Windows (cmd.exe):

.venv\Scripts\activate.bat

##### Pelo terminal Windows (PowerShell):

.venv\Scripts\Activate.ps1

#### Pelo Linux/macOS (bash/zsh):

source .venv/bin/activate

### Instale as dependências:

pip install -r requirements.txt

### Configure o arquivo .env:

Renomeie o arquivo .env.example para .env (assim, ele será ignorado pelo gitignore e não vazará as api/user keys que você associar)

### Em seguida:

Encontre a pasta que reproduza a estrutura de diretório igual a que esta abaixo:

De forma que você garanta estar no diretório do arquivo manage.py, com a finalidade de rodar:

python manage.py runserver no terminal

```
├─ inovit
│  ├─ dashboard
│  │  ├─ admin.py
│  │  ├─ apps.py
│  │  ├─ glpi.py
│  │  ├─ migrations
│  │  │  └─ __init__.py
│  │  ├─ models.py
│  │  ├─ templates
│  │  │  └─ dashboard
│  │  │     ├─ home.html
│  │  │  ...  
│  │  ├─ tests.py
│  │  ├─ urls.py
│  │  ├─ views.py
│  │  └─ __init__.py
│  ├─ manage.py
│  ├─ .env
```

Após rodar o runserver, será possível abrir o servidor django localmente para iniciar a realizar, testes, chamadas de API, etc. *And then it's all set. Let's code!!* 

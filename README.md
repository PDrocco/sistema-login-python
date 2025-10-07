Sistema de Login Seguro com Python e Streamlit
1. Visão Geral
Este projeto implementa um sistema de login seguro, modular e genérico, com controle de acesso baseado em perfis (RBAC - Role-Based Access Control). Desenvolvido em Python, o sistema utiliza o framework Streamlit para a interface web e SQLite para a persistência de dados.

O objetivo foi criar uma base de autenticação robusta que pudesse ser facilmente adaptada para diferentes projetos, seguindo princípios de segurança como o armazenamento de senhas com hashing e o Princípio do Menor Privilégio.

2. Funcionalidades
Autenticação Segura: Login e logout de usuários com validação de credenciais.

Segurança de Senhas: As senhas são protegidas com o algoritmo de hashing Argon2 através da biblioteca passlib, garantindo que senhas em texto plano nunca sejam armazenadas.

Controle de Acesso Baseado em Perfis (RBAC): O sistema suporta dois perfis:

ADMIN: Acesso total, incluindo a capacidade de gerenciar outros usuários.

ANALYST: Acesso restrito apenas à visualização.

Gerenciamento de Usuários via CLI: Uma ferramenta de linha de comando (04_user_management.py) permite que administradores criem, listem e apaguem usuários de forma segura.

Interface Web: A tela de login e o dashboard principal são construídos com Streamlit.

3. Tecnologias Utilizadas
Linguagem: Python 3.11+

Interface: Streamlit

Banco de Dados: SQLite

Segurança: Passlib, Argon2

Gerenciamento de Ambiente: venv

4. Instruções de Configuração e Execução
Pré-requisitos
Python 3.11 ou superior instalado.

Git instalado.

Instalação
Clone o repositório:

git clone [https://github.com/PDrocco/sistema-login-python-streamlit.git](https://github.com/PDrocco/sistema-login-python-streamlit.git)
cd sistema-login-python-streamlit

Crie e ative um ambiente virtual:

# Criar o ambiente
python -m venv .venv

# Ativar no Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# Ativar no macOS/Linux
source .venv/bin/activate

Instale as dependências:

pip install -r requirements.txt

Execução
O sistema é composto por duas partes principais: a ferramenta de gerenciamento de usuários e a aplicação principal.

1. Gerenciando Usuários (Via Terminal)

O script 04_user_management.py é utilizado para administrar a base de dados de usuários.

Para criar o primeiro usuário Administrador:

python 04_user_management.py add admin ADMIN

(O script solicitará a senha de forma interativa e segura).

Para listar todos os usuários:

python 04_user_management.py list

Para apagar um usuário:

python 04_user_management.py delete nome_do_usuario

2. Executando a Aplicação Principal

Inicie a aplicação com o Streamlit:

streamlit run app.py

A aplicação será aberta automaticamente no seu navegador. Utilize as credenciais criadas no passo anterior para fazer o login.
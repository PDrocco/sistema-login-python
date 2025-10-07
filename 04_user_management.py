"""
Script 04: Ferramenta de Gestão de Usuários para o Projeto TOWER.

Este script é uma ferramenta de linha de comando para gerenciar a base de dados
de usuários (criar, apagar, listar), que será usada pela aplicação principal.
"""
import sqlite3
from passlib.context import CryptContext
import argparse
import getpass

DATABASE_FILE = 'tower.db'
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# ---  Funções da Base de Dados ---

def init_db():
    """Cria a tabela de usuários na base de dados se ela não existir."""
    with sqlite3.connect(DATABASE_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
            )
        ''')
        conn.commit()

def add_user(username, password, role):
    # Adiciona um novo usuário à base de dados com uma senha hasheada.
    print(f"\nAdicionando o usuário '{username}' com o perfil '{role}'...")
    password_hash = pwd_context.hash(password)
    try:
        with sqlite3.connect(DATABASE_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, password_hash, role)
            )
            conn.commit()
            print(f"Usuário '{username}' adicionado com sucesso!")
    except sqlite3.IntegrityError:
        print(f"ERRO: O usuário '{username}' já existe na base de dados.")

def list_users():
    #Lista todos os usuários existentes na base de dados.
    print("\n--- Lista de Usuários ---")
    with sqlite3.connect(DATABASE_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, role FROM users")
        users = cursor.fetchall()
        if not users:
            print("Nenhum usuário encontrado na base de dados.")
        else:
            # Imprime um cabeçalho formatado
            print(f"{'ID':<5}{'Username':<20}{'Role':<10}")
            print("-" * 35)
            # Imprime cada usuário
            for user in users:
                print(f"{user[0]:<5}{user[1]:<20}{user[2]:<10}")
    print("-" * 35)


def delete_user(username):
    # Apaga um usuário da base de dados pelo nome de usuário.
    print(f"\nTentando apagar o usuário '{username}'...")
    with sqlite3.connect(DATABASE_FILE) as conn:
        cursor = conn.cursor()
        # Primeiro, verificamos se o usuário existe
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        
        if user:
            # Apagamos o usuário
            cursor.execute("DELETE FROM users WHERE username = ?", (username,))
            conn.commit()
            print(f"Usuário '{username}' apagado com sucesso!")
        else:
            print(f"ERRO: Usuário '{username}' não encontrado.")


# --- Ponto de entrada do script ---

if __name__ == "__main__":
    init_db()

    # --- Configuração da Interface de Linha de Comando (CLI) ---
    parser = argparse.ArgumentParser(description="Ferramenta de gestão de usuários do TOWER.")
    subparsers = parser.add_subparsers(dest='command', help='Comandos disponíveis')

    # --- Comando 'add' ---
    parser_add = subparsers.add_parser('add', help='Adicionar um novo usuário')
    parser_add.add_argument('username', type=str, help='O nome de usuário')
    parser_add.add_argument('role', type=str, choices=['ADMIN', 'ANALYST'], help="O perfil do usuário ('ADMIN' ou 'ANALYST')")
    parser_add.add_argument('--password', type=str, help='(Opcional) A senha do usuário. Se não for fornecida, será solicitada.')

    # --- Comando 'list' ---
    parser_list = subparsers.add_parser('list', help='Listar todos os usuários')

    # --- Comando 'delete' ---
    parser_delete = subparsers.add_parser('delete', help='Apagar um usuário')
    parser_delete.add_argument('username', type=str, help='O nome do usuário a ser apagado')

    args = parser.parse_args()

    # --- 4. Execução dos Comandos ---
    if args.command == 'add':
        if args.password:
            password = args.password
        else:
            password = getpass.getpass(f"Digite a senha para o usuário '{args.username}': ")
            password_confirm = getpass.getpass("Confirme a senha: ")
            if password != password_confirm:
                print("\nERRO: As senhas não coincidem. Operação cancelada.")
                exit() 
        add_user(args.username, password, args.role)

    elif args.command == 'list':
        list_users()

    elif args.command == 'delete':
        # Adicionamos uma confirmação para uma operação destrutiva
        confirm = input(f"Tem a certeza de que deseja apagar o usuário '{args.username}'? Esta ação não pode ser desfeita. (s/n): ")
        if confirm.lower() == 's':
            delete_user(args.username)
        else:
            print("Operação cancelada.")
    
    else:
        parser.print_help()

"""
Script 03: Aplicação Principal do TOWER (Dashboard Interativo).

Este script cria a interface do utilizador com Streamlit e serve como
a aplicação principal do sistema de deteção de intrusão, protegida por um login.
"""

# Ferramentas para a interface web, manipulação de dados e caminhos
import streamlit as st
import pandas as pd
import joblib
from pathlib import Path
import sqlite3
from passlib.context import CryptContext
import plotly.express as px

# --- Configurações e Funções de Autenticação ---

DATABASE_FILE = 'tower.db'
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

def check_login(username, password):
    """
    Verifica se um username e uma senha correspondem a um registro na base de dados.
    Retorna (bool, str): (True se login bem-sucedido, perfil do usuário) ou (False, None).
    """
    try:
        with sqlite3.connect(DATABASE_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT password_hash, role FROM users WHERE username = ?", (username,))
            user_data = cursor.fetchone()
            if user_data and pwd_context.verify(password, user_data[0]):
                return True, user_data[1]
    except Exception as e:
        st.error(f"Erro na base de dados: {e}")
    return False, None

def show_dashboard(username, role):
    """
    Exibe o painel principal do TOWER após o login, adaptando a interface ao perfil do usuário.
    """
    # Barra lateral comum a todos os usuários
    st.sidebar.success(f"Login como: {username}")
    st.sidebar.write(f"Perfil: {role}")
    if st.sidebar.button("Logout"):
        st.session_state['logged_in'] = False
        st.session_state['username'] = ''
        st.session_state['role'] = ''
        st.rerun()

    # --- NOVO: Lógica de Controlo de Acesso (RBAC) ---
    # Verificamos se o perfil do usuário é 'ADMIN'
    if role == 'ADMIN':
        st.sidebar.title("Painel Administrativo")
        # Podemos adicionar aqui links ou botões para as ferramentas de gestão
        if st.sidebar.button("Gerenciar Usuários"):
            st.info("Funcionalidade de gestão de usuários a ser implementada aqui.")
        if st.sidebar.button("Configurações do Sistema"):
            st.info("Página de configurações a ser implementada aqui.")

    # --- Painel Principal (visível para todos) ---
    st.title(" TOWER: Painel de Deteção de Intrusão")
    st.write("Bem-vindo ao painel de controle. Selecione uma ação abaixo.")


    # --- Carregamento dos Dados e Modelo (Apenas dentro do Dashboard) ---
    # Isto é uma otimização: só carregamos os arquivos pesados se o login for bem-sucedido.
    @st.cache_data
    def load_data():
        SCRIPT_DIR = Path(__file__).parent
        DATA_DIR = SCRIPT_DIR / 'processed_data'
        DATA_PATH = DATA_DIR / 'cleaned_dataset.csv'
        df_sample = pd.read_csv(DATA_PATH, nrows=400000)
        return df_sample

    @st.cache_resource
    def load_model():
        SCRIPT_DIR = Path(__file__).parent
        MODELS_DIR = SCRIPT_DIR / 'models'
        MODEL_PATH = MODELS_DIR / 'decision_tree_model_v1.joblib'
        model = joblib.load(MODEL_PATH)
        return model

    df_sample = load_data()
    model = load_model()

    if st.button("Analisar Amostra de Tráfego"):
        with st.spinner('Analisando tráfego... O nosso modelo de IA está a trabalhar.'):
            X_sample = df_sample.drop('Label', axis=1)
            y_pred = model.predict(X_sample)
            
            results_df = df_sample.copy()
            results_df['Previsão do Modelo'] = y_pred
            
            detections = results_df[results_df['Previsão do Modelo'] != 'BENIGN']

        st.success("Análise concluída!")

        if not detections.empty:
            st.warning(f"Atenção! Foram detetadas {len(detections)} ameaças na amostra analisada.")
            
            st.subheader("Distribuição dos Ataques Detetados")
            attack_counts = detections['Previsão do Modelo'].value_counts()
            fig = px.pie(attack_counts, values=attack_counts.values, names=attack_counts.index, title='Tipos de Ameaças Identificadas')
            st.plotly_chart(fig, use_container_width=True)

            with st.expander("Ver detalhes das deteções..."):
                st.dataframe(detections[['Flow Duration', 'Total Fwd Packets', 'Total Backward Packets', 'Label', 'Previsão do Modelo']])
        else:
            st.info("Nenhuma ameaça foi detetada nesta amostra de tráfego.")


def main():
    """
    Função principal que controla a exibição da tela de login ou do painel principal.
    """
    if 'logged_in' not in st.session_state:
        st.session_state['logged_in'] = False
        st.session_state['username'] = ''
        st.session_state['role'] = ''

    if not st.session_state['logged_in']:
        st.title(" TOWER - Acesso ao Sistema")
        
        # CORREÇÃO: Adicionamos um 'key' único para cada campo de input
        username = st.text_input("Usuário", key="login_username")
        password = st.text_input("Senha", type="password", key="login_password")

        if st.button("Entrar", key="login_button"):
            is_logged_in, user_role = check_login(username, password)
            if is_logged_in:
                st.session_state['logged_in'] = True
                st.session_state['username'] = username
                st.session_state['role'] = user_role
                st.rerun()
            else:
                st.error("Usuário ou senha inválidos.")
    else:
        show_dashboard(st.session_state['username'], st.session_state['role'])

if __name__ == "__main__":
    main()

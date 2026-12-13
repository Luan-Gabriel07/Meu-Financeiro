import pyrebase
import streamlit as st

config = {
    "apiKey": st.secrets["auth"]["api_key"],
    "authDomain": st.secrets["auth"]["auth_domain"],
    "databaseURL": "https://meu-financeiro-939be-default-rtdb.firebaseio.com/",
    "storageBucket": st.secrets["auth"]["storage_bucket"]
}

firebase = pyrebase.initialize_app(config)

auth = firebase.auth()

def login(email, senha):
    try:
        usuario = auth.sign_in_with_email_and_password(email, senha)

        return usuario
    
    except:
        st.info ("Login incorreto!")
        return None

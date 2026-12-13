import firebase_admin
from firebase_admin import credentials, db
import streamlit as st

credencial = credentials.Certificate(
    dict(st.secrets["firebase"])
)

firebase_admin.initialize_app(credencial, {
    "databaseURL": "https://meu-financeiro-939be-default-rtdb.firebaseio.com/"
})
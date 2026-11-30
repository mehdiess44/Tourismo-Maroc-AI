"""Point d’entrée de la promenade Streamlit pour le membre B."""

import streamlit as st


def render_trip(api, departure_id, revision):
    st.header("Créer une promenade")
    if departure_id:
        st.write("Départ sélectionné", departure_id)
    st.info("Le formulaire de promenade Streamlit est en cours d’intégration.")

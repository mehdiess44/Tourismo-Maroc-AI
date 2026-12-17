"""Formulaire de promenade Streamlit, indépendant du solveur."""

from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st

from tourismo.streamlit_client import ApiError


INTERESTS = {
    "Architecture": "architecture", "Histoire": "histoire",
    "Musées": "musees", "Artisanat": "artisanat",
}
ACCESS_RESERVES = {"agdal", "qara", "heri-es-souani"}
MEKNES_TIMEZONE = ZoneInfo("Africa/Casablanca")


def build_payload(departure, arrival, day, start, hours, speed, interests, required):
    """Use exactly the fields accepted by POST /itineraries."""
    return {
        "departure": departure, "arrival": arrival, "day": day.isoformat(),
        "start": start.strftime("%H:%M"), "hours": hours, "speed": speed,
        "interests": [INTERESTS[label] for label in interests], "required": required,
    }


def trip_totals(route):
    steps = route.get("steps", [])
    return {key: sum(step[key] for step in steps) for key in ("walk", "wait", "visit")}


def render_trip(api, departure_id, revision):
    st.header("Créer une promenade")
    state = st.session_state
    if state.get("trip_seen_revision") != revision:
        state.trip_seen_revision = revision
        state.trip_result = None
        state.trip_error = None
        state.trip_selected_departure = departure_id
        state.trip_selected_arrival = departure_id

    try:
        places = api.get("/places")
    except ApiError as error:
        state.trip_result = None
        st.error(f"Lieux de promenade indisponibles. {error}")
        st.button("Réessayer de charger les lieux")
        return
    if not places:
        state.trip_result = None
        st.warning("Le réseau piéton est indisponible.")
        return

    ids = list(places)
    if state.get("trip_selected_departure") not in places:
        state.trip_selected_departure = ids[0]
    if state.get("trip_selected_arrival") not in places:
        state.trip_selected_arrival = state.trip_selected_departure
    label = lambda identifier: places[identifier]["name"]

    with st.form("lot7_trip_form"):
        departure = st.selectbox("Départ", ids, format_func=label, key="trip_selected_departure")
        arrival = st.selectbox("Arrivée", ids, format_func=label, key="trip_selected_arrival")
        day = st.date_input("Date locale à Meknès", value=datetime.now(MEKNES_TIMEZONE).date())
        start = st.time_input("Heure locale à Meknès", value=datetime.strptime("10:00", "%H:%M").time(), step=60)
        hours = st.selectbox("Budget maximal (heures)", [1, 2, 3, 4, 5, 6], index=2)
        speed = st.selectbox("Vitesse de marche (km/h)", [3, 4, 5], index=1)
        interests = st.multiselect("Centres d’intérêt", list(INTERESTS))
        required = st.multiselect("Visites obligatoires", ids, format_func=label)
        submitted = st.form_submit_button("Calculer la promenade")

    if submitted:
        state.trip_result = None
        state.trip_error = None
        payload = build_payload(departure, arrival, day, start, hours, speed, interests, required)
        try:
            with st.spinner("Calcul de la promenade…"):
                state.trip_result = api.post("/itineraries", json=payload)
        except ApiError as error:
            state.trip_error = str(error)

    if state.get("trip_error"):
        st.error(state.trip_error)
        return
    route = state.get("trip_result")
    if not route:
        st.info("Choisissez les lieux et calculez votre promenade.")
        return
    if route.get("status") != "ok":
        st.warning(route.get("reason") or "Aucun parcours disponible pour cette demande.")
        return

    totals = trip_totals(route)
    st.subheader("Parcours proposé")
    st.write(f"Marche : {totals['walk']} min · Attente : {totals['wait']} min · Visites : {totals['visit']} min · Total : {route['minutes']} min")
    for step in route["steps"]:
        st.markdown(
            f"{step['name']} — début {step['start'][11:16]}, fin {step['end'][11:16]}"
            f" · marche {step['walk']} min, attente {step['wait']} min, visite {step['visit']} min"
        )
    for warning in route.get("warnings", []):
        st.warning(warning)
    affected = {departure, *(step["id"] for step in route["steps"])} & ACCESS_RESERVES
    if affected:
        st.warning("Accès piéton à vérifier : " + ", ".join(label(identifier) for identifier in ids if identifier in affected) + ".")
    st.caption("Durées estimées sur le réseau pilote. La praticabilité des accès et passages reste à confirmer.")

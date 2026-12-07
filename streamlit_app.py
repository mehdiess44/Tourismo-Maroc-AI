import streamlit as st

from tourismo.streamlit_client import Api, ApiError
from tourismo.streamlit_trip import render_trip


PHOTO_LIMIT = 5 * 1024**2
VIEWS = ("Catalogue", "Identifier une photo", "Promenade")
KINDS = {"Monument": "monument", "Artisanat": "artisanat"}


def show_view(view):
    st.session_state.lot7_view = view


def clear_photo_result():
    st.session_state.photo_revision += 1
    st.session_state.photo_result = None
    st.session_state.photo_error = None


def open_entity(identifier):
    st.session_state.entity_id = identifier
    show_view("Catalogue")


def start_trip(identifier):
    st.session_state.trip_departure_id = identifier
    st.session_state.trip_revision += 1
    show_view("Promenade")


def show_catalog(api):
    st.header("Monuments et artisanat")
    query = st.text_input("Rechercher par nom ou alias", key="catalog_query")
    try:
        entries = api.get("/catalog", q=query)
    except ApiError as error:
        st.error(str(error))
        st.button("Réessayer le catalogue", key="retry_catalog")
        entries = []
    else:
        if not entries:
            st.info("Aucune fiche trouvée. Essayez un autre nom.")
    with st.container(horizontal=True):
        for entry in entries:
            st.button(entry["name"], key=f'catalog_{entry["id"]}',
                      on_click=open_entity, args=(entry["id"],))

    identifier = st.session_state.entity_id
    if not identifier:
        return
    try:
        entity = api.get(f"/entities/{identifier}")
    except ApiError as error:
        st.error(str(error))
        st.button("Réessayer la fiche", key="retry_entity")
        return

    st.subheader(entity["name"])
    if entity["kind"] == "artisanat":
        st.caption("Une photo seule ne permet pas de vérifier l’origine ou l’authenticité de l’objet.")
    if not entity["facts"]:
        st.info("Les faits de cette fiche sont en cours de documentation.")
    for fact in entity["facts"]:
        with st.container(border=True):
            st.write(fact["text"])
            st.link_button(fact["passage"], fact["url"])
    hours = entity.get("published_hours")
    if hours:
        st.write(f'Horaires affichés par la source · {hours["text"]}')
        st.link_button(f'Source consultée le {hours["checked_on"]}', hours["url"])
    related = {entry["id"]: entry["name"] for entry in entries}
    if entity["related"] and query:
        try:
            related.update({entry["id"]: entry["name"] for entry in api.get("/catalog")})
        except ApiError:
            pass
    for place_id in entity["related"]:
        st.button(related.get(place_id, place_id), key=f"related_{place_id}",
                  on_click=open_entity, args=(place_id,))
    try:
        places = api.get("/places")
    except ApiError as error:
        st.warning(f"Départs de promenade indisponibles. {error}")
        st.button("Réessayer les départs", key="retry_places")
    else:
        if identifier in places:
            st.button("Partir de ce lieu", key="trip_from_entity",
                      on_click=start_trip, args=(identifier,))


def show_photo(api):
    st.header("Identifier une photo")
    subject = st.selectbox("Type de sujet", KINDS, key="photo_kind", on_change=clear_photo_result)
    st.caption("Le modèle pilote couvre Bab Mansour et Héri es-Souani. Le catalogue donne accès aux 12 fiches, y compris à l’artisanat.")
    photo = st.file_uploader("Photo · JPEG, PNG ou WebP · 5 Mio maximum",
                            type=["jpg", "jpeg", "png", "webp"], key="photo_file",
                            on_change=clear_photo_result, max_upload_size=5)
    if photo is None and (st.session_state.photo_result or st.session_state.photo_error):
        clear_photo_result()
    action = st.empty()
    if action.button("Analyser la photo", type="primary", disabled=photo is None, key="photo_analyze"):
        clear_photo_result()
        revision = st.session_state.photo_revision
        action.button("Analyse en cours…", disabled=True, key="photo_pending")
        try:
            if photo.size > PHOTO_LIMIT:
                raise ApiError("La photo dépasse 5 Mio.")
            with st.spinner("Analyse de la photo…"):
                result = api.post("/recognitions", data={"kind": KINDS[subject]},
                                  files={"photo": (photo.name, photo.getvalue(), photo.type)})
            if revision == st.session_state.photo_revision:
                st.session_state.photo_result = result
        except ApiError as error:
            if revision == st.session_state.photo_revision:
                st.session_state.photo_error = str(error)
        st.rerun()

    if st.session_state.photo_error:
        st.error(st.session_state.photo_error)
    result = st.session_state.photo_result
    if result:
        if result["status"] == "unavailable":
            st.warning("Le modèle visuel est indisponible. Choisissez une fiche dans le catalogue.")
        elif result["status"] == "uncertain" or not result["candidates"]:
            st.warning("Identification incertaine. Vérifiez les propositions ou choisissez une autre fiche.")
        else:
            st.info("Vérifiez le sujet avant de confirmer une fiche.")
        if result["candidates"]:
            try:
                names = {entry["id"]: entry["name"] for entry in api.get("/catalog")}
            except ApiError as error:
                st.warning(str(error))
                names = {}
            for candidate in result["candidates"]:
                identifier = candidate["id"]
                st.button(f"Confirmer {names.get(identifier, identifier)}",
                          key=f"candidate_{identifier}", on_click=open_entity,
                          args=(identifier,))
    st.button("Choisir une fiche manuellement", key="manual_catalog",
              on_click=show_view, args=("Catalogue",))


st.set_page_config(page_title="Tourismo AI · Meknès", layout="wide")
for key, default in (
    ("lot7_view", "Catalogue"), ("entity_id", None), ("photo_revision", 0),
    ("photo_result", None), ("photo_error", None), ("trip_departure_id", None),
    ("trip_revision", 0),
):
    st.session_state.setdefault(key, default)

api = Api()
st.title("Tourismo AI · Meknès")
view = st.segmented_control("Fonctions du guide", VIEWS, key="lot7_view", required=True)
if view == "Catalogue":
    show_catalog(api)
elif view == "Identifier une photo":
    show_photo(api)
else:
    render_trip(api, st.session_state.trip_departure_id, st.session_state.trip_revision)

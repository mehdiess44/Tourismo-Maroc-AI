"""Real browser recipe against the isolated Lot 7 HTTP services (no solver mocks)."""

import argparse
import hashlib
import json
import platform
import re
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import requests
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
API = "http://127.0.0.1:18770"
ST = "http://127.0.0.1:18571"
PHOTO = ROOT / "workspace-data/lot-4/images/commons-152724069.jpg"


def fault(mode):
    response = requests.post(API + "/__recipe/state", json={"mode": mode}, timeout=30)
    response.raise_for_status()


def react_photo(page):
    page.goto(API)
    page.get_by_role("button", name="Identifier une photo", exact=True).click()
    page.locator('input[type="file"]').set_input_files(str(PHOTO))


def st_view(page, name):
    page.get_by_text(name, exact=True).click()


def st_select(page, name, value):
    combo = page.get_by_role("combobox", name=name, exact=True)
    combo.fill(value)
    page.get_by_role("option", name=value, exact=True).click()
    page.keyboard.press("Escape")


def run(output, only=None):
    output.mkdir(parents=True, exist_ok=True)
    if (output / "browser.json").exists():
        raise FileExistsError("Choose a new evidence directory.")
    results = []
    routes = []
    started = datetime.now(timezone.utc).isoformat()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe", headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 1000}, locale="fr-FR")
        context.tracing.start(screenshots=True, snapshots=True, sources=False)

        def check(name, action):
            if only and name not in only:
                return
            fault("normal")
            page = context.new_page()
            page.set_default_timeout(15000)
            record = {"id": name, "started_at_utc": datetime.now(timezone.utc).isoformat()}
            documents = []
            def document_response(response):
                if response.request.resource_type == "document" and not response.url.startswith((API, ST)):
                    documents.append({"url": response.url, "status": response.status})
            context.on("response", document_response)
            try:
                action(page, record)
                record["status"] = "passed"
            except Exception as exc:
                record.update(status="failed", error=str(exc), traceback=traceback.format_exc())
            finally:
                context.remove_listener("response", document_response)
                record["external_documents"] = documents
                try:
                    page.screenshot(path=str(output / (name + ".png")), full_page=True)
                    record["text"] = page.locator("body").inner_text(timeout=3000)
                except Exception as exc:
                    record["capture_error"] = str(exc)
                results.append(record)
                print(name, record["status"], record.get("error", "")[:180], flush=True)
                page.close()
                fault("normal")

        def react_photo_flow(page, record):
            page.goto(API)
            page.get_by_role("button", name="Identifier une photo", exact=True).click()
            upload = page.locator('input[type="file"]')
            upload.set_input_files({"name": "invalide.jpg", "mimeType": "image/jpeg", "buffer": b"invalid photo"})
            page.get_by_role("button", name="Analyser la photo", exact=True).click()
            expect(page.get_by_role("alert")).to_contain_text("Impossible de lire")
            record["invalid_then_valid"] = True
            upload.set_input_files(str(PHOTO))
            with page.expect_response(lambda r: r.url.endswith("/recognitions")) as response:
                page.get_by_role("button", name="Analyser la photo", exact=True).click()
            record["recognition"] = response.value.json()
            assert record["recognition"]["status"] == "candidate"
            assert record["recognition"]["candidates"][0]["id"] == "bab-mansour"
            page.get_by_role("button", name="Confirmer Bab Mansour", exact=True).click()
            expect(page.get_by_role("heading", name="Bab Mansour", exact=True)).to_be_visible()
            expect(page.get_by_text("La porte de Bab Mansour se trouve devant la place El Hédim.", exact=True)).to_be_visible()
            link = page.locator('a[href="https://visit-meknes.com/fr/portfolio/bab-mansour-laalej-2/"]').first
            expect(link).to_be_visible()
            record["source"] = link.get_attribute("href")

        check("react-photo-confirmation", react_photo_flow)

        def react_correction(page, record):
            react_photo(page)
            page.get_by_role("button", name="Analyser la photo", exact=True).click()
            page.get_by_role("button", name="Confirmer Bab Mansour", exact=True).wait_for()
            page.get_by_role("textbox", name="Corriger ou rechercher une fiche").fill("medersa")
            page.get_by_role("button", name="Médersa Bou Inania de Meknès", exact=True).click()
            expect(page.get_by_role("heading", name="Médersa Bou Inania de Meknès", exact=True)).to_be_visible()
            record["corrected_id"] = "bou-inania"

        check("react-correction", react_correction)

        def react_zellige(page, record):
            page.goto(API)
            page.get_by_role("textbox", name="Rechercher dans le catalogue").fill("zellij")
            page.get_by_role("button", name="artisanat Zellige", exact=False).click()
            expect(page.get_by_role("heading", name="Zellige", exact=True)).to_be_visible()
            expect(page.get_by_text("Une photo seule ne permet pas de vérifier l’origine ou l’authenticité de l’objet.", exact=True)).to_be_visible()
            expect(page.locator('a[href="https://fnm.ma/museums/37"]')).to_be_visible()
            page.get_by_role("button", name="Dar Jamaï", exact=True).click()
            expect(page.get_by_role("heading", name="Dar Jamaï", exact=True)).to_be_visible()
            page.get_by_role("button", name="Partir de ce lieu", exact=True).click()
            expect(page.locator('select[name="departure"]')).to_have_value("dar-jamai")
            record["related_id"] = "dar-jamai"

        check("react-zellige-dar-jamai", react_zellige)

        def react_trips(page, record):
            page.goto(API)
            page.get_by_role("button", name="Créer une promenade", exact=True).click()
            page.locator('select[name="departure"]').select_option("heri-es-souani")
            page.locator('select[name="arrival"]').select_option("bou-inania")
            page.locator('input[name="day"]').fill("2026-11-22")
            page.locator('select[name="hours"]').select_option("1")
            page.locator('select[name="speed"]').select_option("3")

            def calculate(expected_minutes=None):
                with page.expect_response(lambda r: r.url.endswith("/itineraries")) as response:
                    page.get_by_role("button", name="Calculer la promenade", exact=True).click()
                value = response.value.json()
                routes.append({"client": "react", "request": response.value.request.post_data_json, "response": value})
                if expected_minutes is not None:
                    assert value["status"] == "ok" and value["minutes"] == expected_minutes
                    expect(page.get_by_role("heading", name=f"{expected_minutes} min estimées", exact=True)).to_be_visible()
                return value

            direct = calculate(48)
            expect(page.get_by_text("Fin du parcours à 10:48", exact=True)).to_be_visible()
            expect(page.locator('path[stroke="#aa492a"]')).to_have_count(1)
            page.screenshot(path=str(output / "react-direct-48.png"), full_page=True)
            page.locator('select[name="departure"]').select_option("bab-mansour")
            page.locator('select[name="arrival"]').select_option("dar-jamai")
            page.locator('select[name="speed"]').select_option("4")
            page.get_by_label("Architecture", exact=True).check()
            page.get_by_text("Étapes obligatoires", exact=True).click()
            page.locator('input[name="required"][value="dar-jamai"]').check()
            page.locator('input[name="required"][value="heri-es-souani"]').check()
            refused = calculate()
            assert refused["status"] == "infeasible"
            expect(page.get_by_text(refused["reason"], exact=True)).to_be_visible()
            expect(page.locator('path[stroke="#aa492a"]')).to_have_count(0)
            expect(page.locator("ol li")).to_have_count(0)
            expect(page.get_by_role("heading", name="48 min estimées", exact=True)).to_have_count(0)
            page.screenshot(path=str(output / "react-refus-effacement.png"), full_page=True)
            page.locator('select[name="hours"]').select_option("3")
            page.locator('input[name="required"][value="heri-es-souani"]').uncheck()
            route = calculate(160)
            assert [s["id"] for s in route["steps"]].count("dar-jamai") == 1
            assert route["steps"][-1]["id"] == "dar-jamai" and route["steps"][-1]["visit"] == 40
            assert route["geometry"][-1] == route["steps"][-1]["position"]
            expect(page.get_by_text("Fin du parcours à 12:40", exact=True)).to_be_visible()
            expect(page.locator("ol li")).to_have_count(len(route["steps"]))
            for index, step in enumerate(route["steps"]):
                expect(page.locator("ol li").nth(index)).to_contain_text(step["name"])
            expect(page.locator("ol li").last).to_contain_text("Visite 40 min")
            expect(page.get_by_text("Ouverture inconnue pour Dar Jamaï.", exact=True)).to_be_visible()
            expect(page.locator('path[stroke="#aa492a"]')).to_have_count(1)
            expect(page.locator('path[stroke="#a9b6a5"]').first).to_be_attached(timeout=30000)
            expect(page.locator('.leaflet-pan-anim')).to_have_count(0)
            record["minutes"] = [direct["minutes"], None, route["minutes"]]
            record["map_checks"] = "Route SVG present for accepted cases, absent on refusal; ordered list and returned endpoints checked. No geographic access validation."

        check("react-promenades", react_trips)

        def react_model(page, record):
            fault("no-model")
            react_photo(page)
            page.get_by_role("button", name="Analyser la photo", exact=True).click()
            expect(page.get_by_text("Le modèle visuel est indisponible. Choisissez une fiche manuellement.", exact=True)).to_be_visible()
            page.get_by_role("textbox", name="Corriger ou rechercher une fiche").fill("zellij")
            page.get_by_role("button", name="Zellige", exact=True).click()
            expect(page.get_by_role("heading", name="Zellige", exact=True)).to_be_visible()
            record["injection"] = "Isolated server uses empty artifact directory, real recognition endpoint returns unavailable."

        check("react-modele-indisponible", react_model)

        def react_api_error(page, record):
            react_photo(page)
            fault("no-api")
            page.get_by_role("button", name="Analyser la photo", exact=True).click()
            expect(page.get_by_role("alert")).to_contain_text("indisponible")
            expect(page.get_by_role("button", name="Analyser la photo", exact=True)).to_be_enabled()
            fault("normal")
            page.get_by_role("button", name="Analyser la photo", exact=True).click()
            expect(page.get_by_role("button", name="Confirmer Bab Mansour", exact=True)).to_be_visible()
            record["injection"] = "HTTP 503 on shared API, restored and retried successfully."

        check("react-panne-reprise", react_api_error)

        def react_missing(page, record):
            fault("no-places")
            page.goto(API)
            page.get_by_role("button", name="Créer une promenade", exact=True).click()
            expect(page.get_by_role("alert")).to_contain_text("réseau piéton")
            expect(page.get_by_role("button", name="Calculer la promenade", exact=True)).to_be_disabled()
            fault("normal")
            page.get_by_role("button", name="Recharger les lieux", exact=True).click()
            expect(page.get_by_role("button", name="Calculer la promenade", exact=True)).to_be_enabled()

        check("react-lieux-manquants", react_missing)

        def react_keyboard(page, record):
            page.goto(API)
            page.keyboard.press("Tab")
            expect(page.get_by_role("button", name="Catalogue", exact=True)).to_be_focused()
            page.keyboard.press("Tab")
            page.keyboard.press("Enter")
            expect(page.get_by_role("textbox", name="Corriger ou rechercher une fiche")).to_be_visible()
            record["focus_outline"] = page.evaluate("getComputedStyle(document.activeElement).outlineWidth")
            assert record["focus_outline"] == "3px"

        check("react-clavier", react_keyboard)

        def react_mobile(page, record):
            page.set_viewport_size({"width": 390, "height": 844})
            page.goto(API)
            page.get_by_role("textbox", name="Rechercher dans le catalogue").fill("zellij")
            page.get_by_role("button", name="artisanat Zellige", exact=False).click()
            expect(page.get_by_role("heading", name="Zellige", exact=True)).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            record["viewport"] = {"width": 390, "height": 844}

        check("react-ecran-etroit", react_mobile)

        def streamlit_photo(page, record):
            page.goto(ST)
            page.get_by_role("button", name="Zellige", exact=True).wait_for()
            st_view(page, "Identifier une photo")
            upload = page.locator('input[type="file"]')
            upload.set_input_files({"name": "invalide.jpg", "mimeType": "image/jpeg", "buffer": b"invalid photo"})
            page.get_by_role("button", name="Analyser la photo", exact=True).click()
            expect(page.get_by_text("Impossible de lire cette photo.", exact=True)).to_be_visible()
            upload.set_input_files(str(PHOTO))
            expect(page.get_by_text("Impossible de lire cette photo.", exact=True)).to_have_count(0)
            expect(page.get_by_role("button", name="Analyser la photo", exact=True)).to_be_enabled()
            page.get_by_role("button", name="Analyser la photo", exact=True).click()
            page.get_by_role("button", name="Confirmer Bab Mansour", exact=True).click()
            expect(page.get_by_role("heading", name="Bab Mansour", exact=True)).to_be_visible()
            expect(page.get_by_text("La porte de Bab Mansour se trouve devant la place El Hédim.", exact=True)).to_be_visible()
            record["source"] = page.locator('a[href="https://visit-meknes.com/fr/portfolio/bab-mansour-laalej-2/"]').first.get_attribute("href")

        check("streamlit-photo-confirmation", streamlit_photo)

        def streamlit_zellige(page, record):
            page.goto(ST)
            page.get_by_role("button", name="Zellige", exact=True).wait_for()
            query = page.get_by_role("textbox", name="Rechercher par nom ou alias", exact=True)
            query.fill("zellij")
            query.press("Enter")
            expect(page.get_by_role("button", name="Bab Mansour", exact=True)).to_have_count(0)
            page.get_by_role("button", name="Zellige", exact=True).click()
            expect(page.get_by_role("heading", name="Zellige", exact=True)).to_be_visible()
            expect(page.get_by_text("Une photo seule ne permet pas de vérifier l’origine ou l’authenticité de l’objet.", exact=True)).to_be_visible()
            expect(page.locator('a[href="https://fnm.ma/museums/37"]')).to_be_visible()
            page.get_by_role("button", name="Dar Jamaï", exact=True).click()
            expect(page.get_by_role("heading", name="Dar Jamaï", exact=True)).to_be_visible()
            page.get_by_role("button", name="Partir de ce lieu", exact=True).click()
            expect(page.get_by_role("combobox", name="Départ", exact=True)).to_have_value("Dar Jamaï")

        check("streamlit-zellige-dar-jamai", streamlit_zellige)

        def streamlit_trips(page, record):
            page.goto(ST)
            page.get_by_role("button", name="Zellige", exact=True).wait_for()
            st_view(page, "Promenade")
            st_select(page, "Départ", "Héri es-Souani")
            st_select(page, "Arrivée", "Médersa Bou Inania de Meknès")
            page.locator('input[type="date"]').fill("2026-11-22")
            st_select(page, "Budget maximal (heures)", "1")
            st_select(page, "Vitesse de marche (km/h)", "3")
            page.get_by_role("button", name="Calculer la promenade", exact=True).click()
            expect(page.get_by_text("Marche : 48 min · Attente : 0 min · Visites : 0 min · Total : 48 min", exact=True)).to_be_visible()
            page.screenshot(path=str(output / "streamlit-direct-48.png"), full_page=True)
            st_select(page, "Départ", "Bab Mansour")
            st_select(page, "Arrivée", "Dar Jamaï")
            st_select(page, "Vitesse de marche (km/h)", "4")
            st_select(page, "Centres d’intérêt", "Architecture")
            st_select(page, "Visites obligatoires", "Dar Jamaï")
            st_select(page, "Visites obligatoires", "Héri es-Souani")
            page.get_by_role("button", name="Calculer la promenade", exact=True).click()
            expect(page.get_by_text("La marche et les visites obligatoires dépassent le budget.", exact=True)).to_be_visible()
            expect(page.get_by_text("Marche : 48 min · Attente : 0 min · Visites : 0 min · Total : 48 min", exact=True)).to_have_count(0)
            page.screenshot(path=str(output / "streamlit-refus-effacement.png"), full_page=True)
            st_select(page, "Budget maximal (heures)", "3")
            page.get_by_role("combobox", name="Visites obligatoires", exact=True).press("Backspace")
            page.get_by_role("button", name="Calculer la promenade", exact=True).click()
            expect(page.get_by_text("Ouverture inconnue pour Dar Jamaï.", exact=True)).to_be_visible()
            expect(page.get_by_text("Total : 160 min", exact=False)).to_be_visible()
            rows = page.get_by_test_id("stMarkdownContainer").filter(has_text="— début")
            expect(rows).to_have_count(5)
            assert "Dar Jamaï" in rows.last.inner_text() and "12:40" in rows.last.inner_text() and "visite 40 min" in rows.last.inner_text()
            record["minutes"] = [48, None, 160]

        check("streamlit-promenades", streamlit_trips)

        def streamlit_model(page, record):
            fault("no-model")
            page.goto(ST)
            page.get_by_role("button", name="Zellige", exact=True).wait_for()
            st_view(page, "Identifier une photo")
            page.locator('input[type="file"]').set_input_files(str(PHOTO))
            page.get_by_role("button", name="Analyser la photo", exact=True).click()
            expect(page.get_by_text("Le modèle visuel est indisponible. Choisissez une fiche dans le catalogue.", exact=True)).to_be_visible()
            page.get_by_role("button", name="Choisir une fiche manuellement", exact=True).click()
            page.get_by_role("button", name="Zellige", exact=True).click()
            expect(page.get_by_role("heading", name="Zellige", exact=True)).to_be_visible()

        check("streamlit-modele-indisponible", streamlit_model)

        def streamlit_api(page, record):
            fault("no-api")
            page.goto(ST)
            expect(page.get_by_text("Service de recette temporairement indisponible. Réessayez.", exact=True)).to_be_visible()
            fault("normal")
            page.get_by_role("button", name="Réessayer le catalogue", exact=True).click()
            expect(page.get_by_role("button", name="Zellige", exact=True)).to_be_visible()

        check("streamlit-panne-reprise", streamlit_api)

        def streamlit_missing(page, record):
            fault("no-places")
            page.goto(ST)
            page.get_by_role("button", name="Zellige", exact=True).wait_for()
            st_view(page, "Promenade")
            expect(page.get_by_text("Le réseau piéton est indisponible.", exact=True)).to_be_visible()
            expect(page.get_by_role("button", name="Calculer la promenade", exact=True)).to_have_count(0)

        check("streamlit-lieux-manquants", streamlit_missing)

        def react_mobile_trip(page, record):
            page.set_viewport_size({"width": 390, "height": 844})
            react_trips(page, record)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            record["viewport"] = {"width": 390, "height": 844}

        check("react-mobile-promenades", react_mobile_trip)

        def react_map_failure(page, record):
            page.goto(API)
            page.get_by_role("button", name="Créer une promenade", exact=True).click()
            page.locator('select[name="departure"]').select_option("heri-es-souani")
            page.locator('select[name="arrival"]').select_option("bou-inania")
            page.locator('input[name="day"]').fill("2026-11-22")
            page.locator('select[name="hours"]').select_option("1")
            page.locator('select[name="speed"]').select_option("3")
            fault("no-map")
            page.get_by_role("button", name="Calculer la promenade", exact=True).click()
            expect(page.get_by_role("heading", name="48 min estimées", exact=True)).to_be_visible()
            page.get_by_role("button", name="Recharger le fond de carte", exact=True).wait_for()
            expect(page.locator("ol li")).to_have_count(1)
            fault("normal")
            page.get_by_role("button", name="Recharger le fond de carte", exact=True).click()
            expect(page.locator('path[stroke="#a9b6a5"]').first).to_be_attached(timeout=30000)
            expect(page.get_by_role("button", name="Recharger le fond de carte", exact=True)).to_have_count(0)
            record["injection"] = "GET /map HTTP 503; list retained; real GeoJSON loaded on retry."

        check("react-fond-carte-reprise", react_map_failure)

        def streamlit_correction(page, record):
            page.goto(ST)
            page.get_by_role("button", name="Zellige", exact=True).wait_for()
            st_view(page, "Identifier une photo")
            page.locator('input[type="file"]').set_input_files(str(PHOTO))
            page.get_by_role("button", name="Analyser la photo", exact=True).click()
            page.get_by_role("button", name="Confirmer Bab Mansour", exact=True).wait_for()
            page.get_by_role("button", name="Choisir une fiche manuellement", exact=True).click()
            query = page.get_by_role("textbox", name="Rechercher par nom ou alias", exact=True)
            query.fill("medersa")
            query.press("Enter")
            page.get_by_role("button", name="Médersa Bou Inania de Meknès", exact=True).click()
            expect(page.get_by_role("heading", name="Médersa Bou Inania de Meknès", exact=True)).to_be_visible()
            record["corrected_id"] = "bou-inania"

        check("streamlit-correction", streamlit_correction)

        for client in ("react", "streamlit"):
            def no_catalog(page, record, client=client):
                fault("no-catalog")
                page.goto(API if client == "react" else ST)
                expect(page.get_by_text(re.compile("Aucune fiche trouvée"))).to_be_visible()
                fault("normal")
                if client == "react":
                    page.get_by_role("button", name="Recharger le catalogue", exact=True).click()
                    expect(page.get_by_role("button", name="artisanat Zellige", exact=False)).to_be_visible()
                else:
                    query = page.get_by_role("textbox", name="Rechercher par nom ou alias", exact=True)
                    query.fill("zellij")
                    query.press("Enter")
                    expect(page.get_by_role("button", name="Zellige", exact=True)).to_be_visible()
                record["injection"] = "GET /catalog returns empty list, then restored."
            check(client + "-catalogue-vide-reprise", no_catalog)

        # Actually follow the two source links from each UI in a new tab. External
        # unavailability is reported as a failed source check, never a visual success.
        for client in ("react", "streamlit"):
            def sources(page, record, client=client):
                page.goto(API if client == "react" else ST)
                page.get_by_role("button", name="artisanat Zellige" if client == "react" else "Zellige", exact=client != "react").click()
                link = page.locator('a[href="https://fnm.ma/museums/37"]').first
                expect(link).to_be_visible()
                with context.expect_page() as popup:
                    link.click(modifiers=["Control"])
                source = popup.value
                source.wait_for_load_state("domcontentloaded", timeout=30000)
                record["opened_source_url"] = source.url
                assert "fnm.ma" in source.url
                source.screenshot(path=str(output / (client + "-source-fnm.png")), full_page=True)
                source.close()
            check(client + "-ouverture-source", sources)

            def bab_source(page, record, client=client):
                page.goto(API if client == "react" else ST)
                page.get_by_role("button", name="monument Bab Mansour" if client == "react" else "Bab Mansour", exact=client != "react").click()
                link = page.locator('a[href="https://visit-meknes.com/fr/portfolio/bab-mansour-laalej-2/"]').first
                expect(link).to_be_visible()
                with context.expect_page() as popup:
                    link.click(modifiers=["Control"])
                source = popup.value
                source.wait_for_load_state("domcontentloaded", timeout=30000)
                record["opened_source_url"] = source.url
                record["source_title"] = source.title()
                record["source_excerpt"] = source.locator("body").inner_text()[:600]
                source.screenshot(path=str(output / (client + "-source-bab.png")), full_page=True)
                expect(source.get_by_text("Bab Mansour Laalej", exact=True).first).to_be_visible()
                source.screenshot(path=str(output / (client + "-source-bab.png")), full_page=True)
                source.close()
            check(client + "-ouverture-source-bab", bab_source)

        events = requests.get(API + "/__recipe/events", timeout=30).json()
        context.tracing.stop(path=str(output / "trace.zip"))
        result = {"git_sha": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                  "started_at_utc": started, "ended_at_utc": datetime.now(timezone.utc).isoformat(),
                  "browser": browser.version, "engine": "Installed Chrome headless via Playwright",
                  "python": sys.version, "platform": platform.platform(),
                  "photo": {"path": str(PHOTO.relative_to(ROOT)), "sha256": hashlib.sha256(PHOTO.read_bytes()).hexdigest()},
                  "results": results, "passed": sum(r["status"] == "passed" for r in results),
                  "failed": sum(r["status"] == "failed" for r in results), "react_http_routes": routes}
        (output / "browser.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (output / "api-events.json").write_text(json.dumps(events, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        browser.close()
        print(f"Browser recipe: {result['passed']} passed, {result['failed']} failed", flush=True)
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("data/lot-7/recette-finale-b/browser-01"))
    parser.add_argument("--only", help="Comma-separated case IDs for targeted rechecks")
    args = parser.parse_args()
    result = run(ROOT / args.output, set(args.only.split(",")) if args.only else None)
    raise SystemExit(1 if result["failed"] or not result["passed"] else 0)

"""HTTP client shared by the Streamlit views."""

import os

import requests


class ApiError(Exception):
    pass


class Api:
    def __init__(self):
        self.base = os.getenv("TOURISMO_API_URL", "http://127.0.0.1:8000").rstrip("/")

    def get(self, path, **params):
        return self._request("GET", path, params=params)

    def post(self, path, **kwargs):
        return self._request("POST", path, **kwargs)

    def _request(self, method, path, **kwargs):
        try:
            response = requests.request(method, self.base + path, timeout=(3, 30), **kwargs)
        except requests.RequestException as error:
            raise ApiError("Connexion au service impossible. Réessayez.") from error
        try:
            body = response.json()
        except ValueError as error:
            raise ApiError("Le service a renvoyé une réponse illisible. Réessayez.") from error
        if not response.ok:
            detail = body.get("detail") if isinstance(body, dict) else None
            if isinstance(detail, str):
                raise ApiError(detail)
            if response.status_code == 422:
                raise ApiError("Demande invalide. Vérifiez les champs saisis.")
            raise ApiError(f"Erreur du service (HTTP {response.status_code}). Réessayez.")
        return body

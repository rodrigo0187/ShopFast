"""Tus pruebas de la API (Hito 5).  pytest pruebas -q
Ya hay 2 de ejemplo. Escribe AL MENOS 5 mas (una por cada cosa que tu API promete):
  - sin clave da 401              - n=3 devuelve 3 productos         - producto inexistente da 404
  - interaccion invalida da 422   - usuario nuevo recibe los mas vendidos
Copia el patron de las de ejemplo; cada nombre de funcion debe decir que caso cubre."""
import pytest
from fastapi.testclient import TestClient

from app.api import BackendLocal, crear_app

H = {"X-API-Key": "k"}


@pytest.fixture(scope="module")
def c():
    return TestClient(crear_app(BackendLocal(), "k", limite_por_minuto=1000))


def test_salud_responde_sin_clave(c):
    assert c.get("/salud").status_code == 200


def test_recomendaciones_devuelve_10_productos(c):
    j = c.get("/v1/recomendaciones/10", headers=H).json()
    assert len(j["recomendaciones"]) == 10


# TODO: tus pruebas aqui

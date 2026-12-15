"""Tus pruebas de la API (Hito 5).  pytest pruebas -q
Ya hay 2 de ejemplo. Escribe AL MENOS 5 mas (una por cada cosa que tu API promete):
  - sin clave da 401              - n=3 devuelve 3 productos         - producto inexistente da 404
  - interaccion invalida da 422   - usuario nuevo recibe los mas vendidos
Copia el patron de las de ejemplo; cada nombre de funcion debe decir que caso cubre."""
import pytest
from fastapi.testclient import TestClient
import warnings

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

# retornara 401
def test_sin_clave(c):
    assert c.get("/v1/recomendaciones/10").status_code==401

# retorna 3 productos
def test_n_3_productos(c):
    j= c.get("/v1/recomendaciones/10?n=3", headers=H).json()
    assert len(j["recomendaciones"])==3

# retorna 404
def test_producto_inexistente(c):
    resp= c.get("/v1/productos/99999999/similares", params={"n":5} ,headers=H)
    assert resp.status_code== 404

# interaccion invalida(422)
def interaccion_invalida(c):
    resp= c.post("/v1/interacciones", json={"usuario_id": 10}, headers=H)
    assert resp.status_code==422

# el test usuario nuevo recibe lo mas vendido (200)
def test_usuario_nuevo(c):
    resp= c.get("/v1/recomendaciones/99999999", headers=H)
    assert resp.status_code==200
    j = resp.json()
    assert len(j["recomendaciones"]) > 0


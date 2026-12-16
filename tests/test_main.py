"""Tests unitaires : exécutés automatiquement par le pipeline CI."""
from fastapi.testclient import TestClient

from app.main import app, calculer_total

client = TestClient(app)


def test_calculer_total():
    assert calculer_total([100, 50.5]) == 150.5


def test_calculer_total_liste_vide():
    assert calculer_total([]) == 0


def test_health():
    reponse = client.get("/health")
    assert reponse.status_code == 200
    assert reponse.json() == {"statut": "ok"}


def test_ventes_filtre_region():
    reponse = client.get("/ventes", params={"region": "montreal"})
    assert reponse.status_code == 200
    assert len(reponse.json()) == 2


def test_total_toutes_regions():
    reponse = client.get("/ventes/total")
    assert reponse.json()["total"] == 2750.0


def test_total_region_inconnue():
    reponse = client.get("/ventes/total", params={"region": "Paris"})
    assert reponse.status_code == 404


def test_total_par_region():
    reponse = client.get("/ventes/par-region")
    assert reponse.status_code == 200
    assert reponse.json() == {"Montreal": 1650.0, "Quebec": 800.0, "Laval": 300.0}

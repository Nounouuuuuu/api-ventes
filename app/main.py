"""API Ventes : petite API pour apprendre le DevOps de A à Z."""
from fastapi import FastAPI, HTTPException

app = FastAPI(title="API Ventes", version="1.0.0")

# Données d'exemple (en vrai, elles viendraient d'une base de données)
VENTES = [
    {"id": 1, "region": "Montreal", "montant": 1200.0},
    {"id": 2, "region": "Quebec", "montant": 800.0},
    {"id": 3, "region": "Montreal", "montant": 450.0},
    {"id": 4, "region": "Laval", "montant": 300.0},
]


def calculer_total(montants: list[float]) -> float:
    """Additionne une liste de montants (fonction testée par les tests unitaires)."""
    return round(sum(montants), 2)


@app.get("/health")
def health():
    """Point de santé : utilisé par Kubernetes et par les tests de fumée."""
    return {"statut": "ok"}


@app.get("/ventes")
def lister_ventes(region: str | None = None):
    """Liste les ventes, avec un filtre optionnel par région."""
    if region is None:
        return VENTES
    return [v for v in VENTES if v["region"].lower() == region.lower()]


@app.get("/ventes/total")
def total_ventes(region: str | None = None):
    """Total des ventes, pour toutes les régions ou une seule."""
    ventes = lister_ventes(region)
    if region is not None and not ventes:
        raise HTTPException(status_code=404, detail="Région inconnue")
    return {"region": region or "toutes", "total": calculer_total([v["montant"] for v in ventes])}


@app.get("/ventes/par-region")
def total_par_region():
    """Total des ventes par région (comme un GROUP BY en SQL)."""
    totaux: dict[str, float] = {}
    for vente in VENTES:
        totaux[vente["region"]] = totaux.get(vente["region"], 0) + vente["montant"]
    return {region: round(total, 2) for region, total in totaux.items()}

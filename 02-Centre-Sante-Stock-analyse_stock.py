"""
Analyse des stocks - Réseau de 5 centres de santé (Janvier - Mars 2026)
MAHOUSSI DATA INSIGHTS

Ce script reproduit le pipeline utilisé pour l'étude de cas :
  1. Chargement des relevés bruts (tels que reçus, avec incohérences volontaires)
  2. Nettoyage : normalisation des noms de centre, des dates, gestion des valeurs manquantes
  3. Calcul des indicateurs : consommation, taux de consommation, taux de rupture, taux de rotation
  4. Synthèse par centre et par mois (les mêmes chiffres que le rapport PDF)

Dépendances : pandas
    pip install pandas
"""

import pandas as pd

# ---------------------------------------------------------------------------
# 1. DONNÉES BRUTES
# Reproduction fidèle du fichier reçu : noms de centre sous 4 formats différents,
# dates en texte libre OU en numéro de série Excel, et valeurs manquantes (None).
# ---------------------------------------------------------------------------
raw_data = [
    # centre,       mois_brut,     stock_debut, stock_fin, ruptures
    ("CENTRE-1",    "janvier",     108,  85,   0),
    ("Centre 2",    46023,         106,  None, 0),   # stock fin manquant
    ("CENTRE-3",    46023,         135,  86,   0),
    ("Centre 4",    "Janv 2026",   219,  146,  0),
    ("CENTRE-5",    "Janv 2026",   81,   41,   0),
    ("CENTRE-1",    46054,         119,  72,   0),
    ("centre2",     46054,         104,  39,   0),
    ("Centre 3",    "Fev 2026",    197,  None, 0),   # stock fin manquant
    ("CENTRE-4",    "fevrier",     155,  89,   0),
    ("centre_5",    46054,         91,   42,   0),
    ("CENTRE-1",    "Mars 2026",   105,  37,   0),
    ("centre2",     46082,         173,  133,  0),
    ("CENTRE-3",    "mars",        148,  119,  0),
    ("centre4",     "Mars 2026",   142,  102,  0),
    ("Centre 5",    "mars",        136,  75,   0),
    ("CENTRE-3",    46023,         135,  86,   0),   # relevé complémentaire
    ("Centre 2",    46082,         140,  38,   0),   # relevé complémentaire
    ("Centre 5",    46054,         None, 45,   1),   # relevé complémentaire, stock début manquant
]

df = pd.DataFrame(raw_data, columns=["centre_brut", "mois_brut", "stock_debut", "stock_fin", "ruptures"])


# ---------------------------------------------------------------------------
# 2. NETTOYAGE
# ---------------------------------------------------------------------------
def normaliser_centre(valeur: str) -> str:
    """Unifie les 4 variantes d'écriture rencontrées (CENTRE-1, Centre 2, centre2, centre_5...)."""
    num = "".join(ch for ch in str(valeur) if ch.isdigit())
    return f"Centre {num}"


# Numéros de série Excel observés dans le fichier brut -> mois correspondant.
SERIALS_EXCEL = {
    46023: "janv 2026",
    46054: "févr 2026",
    46082: "mars 2026",
}

# Variantes texte libre observées -> mois normalisé.
TEXTE_LIBRE = {
    "janvier": "janv 2026", "janv 2026": "janv 2026",
    "fevrier": "févr 2026", "fev 2026": "févr 2026",
    "mars": "mars 2026", "mars 2026": "mars 2026",
}


def normaliser_mois(valeur) -> str:
    if isinstance(valeur, (int, float)):
        return SERIALS_EXCEL[int(valeur)]
    return TEXTE_LIBRE[str(valeur).strip().lower()]


df["centre"] = df["centre_brut"].apply(normaliser_centre)
df["mois"] = df["mois_brut"].apply(normaliser_mois)
df = df.drop(columns=["centre_brut", "mois_brut"])

# ---------------------------------------------------------------------------
# 3. INDICATEURS DÉRIVÉS
# Les relevés avec une valeur de stock manquante sont exclus du calcul de
# consommation correspondant, mais restent dans les totaux d'origine.
# ---------------------------------------------------------------------------
df["consommation"] = df["stock_fin"].notna() & df["stock_debut"].notna()
df["consommation"] = df.apply(
    lambda r: r["stock_debut"] - r["stock_fin"] if pd.notna(r["stock_debut"]) and pd.notna(r["stock_fin"]) else pd.NA,
    axis=1,
)
df["taux_consommation"] = df.apply(
    lambda r: round(r["consommation"] / r["stock_debut"] * 100, 1) if pd.notna(r["consommation"]) else pd.NA,
    axis=1,
)

print("=== Détail des relevés nettoyés ===")
print(df.to_string(index=False))

# ---------------------------------------------------------------------------
# 4. SYNTHÈSE PAR CENTRE
# ---------------------------------------------------------------------------
synthese_centre = df.groupby("centre").agg(
    stock_debut_total=("stock_debut", "sum"),
    stock_fin_total=("stock_fin", "sum"),
    consommation_totale=("consommation", "sum"),
    nb_releves=("centre", "count"),
    nb_ruptures=("ruptures", "sum"),
).reset_index()
synthese_centre["taux_rupture_%"] = round(
    synthese_centre["nb_ruptures"] / synthese_centre["nb_releves"] * 100, 1
)
synthese_centre["taux_rotation_%"] = round(
    synthese_centre["consommation_totale"] / synthese_centre["stock_debut_total"] * 100, 1
)

print("\n=== Synthèse par centre ===")
print(synthese_centre.to_string(index=False))

# ---------------------------------------------------------------------------
# 5. SYNTHÈSE PAR MOIS
# ---------------------------------------------------------------------------
ordre_mois = ["janv 2026", "févr 2026", "mars 2026"]
synthese_mois = df.groupby("mois").agg(
    stock_debut_total=("stock_debut", "sum"),
    stock_fin_total=("stock_fin", "sum"),
    consommation_totale=("consommation", "sum"),
    nb_ruptures=("ruptures", "sum"),
).reindex(ordre_mois).reset_index()

print("\n=== Synthèse par mois ===")
print(synthese_mois.to_string(index=False))

# ---------------------------------------------------------------------------
# 6. TOTAUX RÉSEAU (doivent correspondre au rapport : 2294 / 1235 / 801 / 18 / 1 / 5.6%)
# ---------------------------------------------------------------------------
total_stock_debut = int(df["stock_debut"].sum())
total_stock_fin = int(df["stock_fin"].sum())
total_consommation = int(df["consommation"].sum())
total_releves = len(df)
total_ruptures = int(df["ruptures"].sum())
taux_rupture_moyen = round(total_ruptures / total_releves * 100, 1)

print("\n=== Totaux réseau ===")
print(f"Stock début total     : {total_stock_debut}")
print(f"Stock fin total       : {total_stock_fin}")
print(f"Consommation totale   : {total_consommation}")
print(f"Nb relevés            : {total_releves}")
print(f"Nb ruptures           : {total_ruptures}")
print(f"Taux de rupture moyen : {taux_rupture_moyen}%")

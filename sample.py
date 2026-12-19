import pandas as pd

PANNE_CHOISIE = 1   # 1 à 4
MARGE = pd.Timedelta(days=1)

df = pd.read_csv("data/metropt_clean.csv", parse_dates=["timestamp"])
p = df[df["failure_id"] == PANNE_CHOISIE]
debut, fin = p["timestamp"].min() - MARGE, p["timestamp"].max() + MARGE

echantillon = df[(df["timestamp"] >= debut) & (df["timestamp"] <= fin)]
print(len(echantillon), "lignes,", debut, "→", fin)
echantillon.to_csv("data/metropt_sample.csv", index=False)
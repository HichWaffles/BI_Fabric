import pandas as pd

df = pd.read_csv("data/metropt_sample.csv", parse_dates=["timestamp"])
capteurs = ["TP2", "TP3", "H1", "DV_pressure", "Reservoirs", "Oil_temperature", "Motor_current"]

pd.set_option("display.width", 200)
for c in capteurs:
    print(f"\n=== {c} ===")
    print(df.groupby("is_failure")[c].describe(percentiles=[0.01, 0.05, 0.5, 0.95, 0.99]).round(2))

# Moyenne horaire pour voir la dérive avant/pendant la panne
horaire = df.set_index("timestamp")[capteurs + ["is_failure"]].resample("1h").mean().round(2)
horaire.to_csv("data/moyennes_horaires.csv")
print("\nMoyennes horaires sauvegardées dans data/moyennes_horaires.csv")
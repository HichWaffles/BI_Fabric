import argparse, json, time
from datetime import datetime, timezone
import pandas as pd

# Colonnes NON envoyées : un capteur ne sait pas qu'il est en panne
EXCLURE = ["is_failure", "failure_id", "Unnamed: 0"]

parser = argparse.ArgumentParser()
parser.add_argument("--fichier", default="data/metropt_sample.csv")
parser.add_argument("--vitesse", type=float, default=20, help="lignes envoyées par seconde")
parser.add_argument("--local", action="store_true", help="test sans Fabric : écrit dans data/test_stream.jsonl")
args = parser.parse_args()

df = pd.read_csv(args.fichier)
df = df.rename(columns={"timestamp": "OriginalTimestamp"})
df = df.drop(columns=[c for c in EXCLURE if c in df.columns])
print(f"{len(df)} événements à envoyer à {args.vitesse} lignes/s")

def evenement(row):
    e = row.to_dict()
    e["EventTime"] = datetime.now(timezone.utc).isoformat()   # heure d'envoi réelle
    return json.dumps(e)

if args.local:
    with open("data/test_stream.jsonl", "w") as f:
        for _, row in df.head(200).iterrows():
            f.write(evenement(row) + "\n")
    print("Test local OK : voir data/test_stream.jsonl")
else:
    import os
    from azure.eventhub import EventHubProducerClient, EventData
    conn = os.environ["EVENTSTREAM_CONN"]     # chaîne de connexion de l'Eventstream
    producer = EventHubProducerClient.from_connection_string(conn)
    taille = max(1, int(args.vitesse))        # un lot par seconde
    with producer:
        for i in range(0, len(df), taille):
            debut = time.time()
            lot = producer.create_batch()
            for _, row in df.iloc[i:i + taille].iterrows():
                lot.add(EventData(evenement(row)))
            producer.send_batch(lot)
            print(f"{min(i + taille, len(df))}/{len(df)} envoyés", end="\r")
            time.sleep(max(0, 1 - (time.time() - debut)))
    print("\nTerminé")
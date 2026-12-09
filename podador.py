import time
import urllib.parse
import pandas as pd
import requests

df = pd.read_csv("dataset.csv")

df = df.dropna(
    subset=["track_id", "track_name", "artists", "popularity", "track_genre"]
)
df = df.drop_duplicates(subset=["track_id"])

df["clean_title"] = df["track_name"].str.lower().str.strip()
df["clean_artist"] = df["artists"].str.lower().str.strip()
df = df.sort_values("popularity", ascending=False).drop_duplicates(
    subset=["clean_title", "clean_artist"]
)

print("Géneros disponibles tras limpiar:", df["track_genre"].value_counts())

num_generos = df["track_genre"].nunique()
canciones_por_genero = max(1, round(55 / num_generos))

df_podado = (
    df.sort_values("popularity", ascending=False)
    .groupby("track_genre", group_keys=False)
    .head(canciones_por_genero)
    .head(60)  # Tope máximo de 60 canciones
    .copy()
)

df_podado = df_podado.drop(columns=["clean_title", "clean_artist"])


def get_cover_url(track_name, artist):
    # Quedarse con el artista principal si hay varios separados por ';'
    main_artist = str(artist).split(";")[0]
    query = urllib.parse.quote(f"{track_name} {main_artist}")
    url = f"https://api.deezer.com/search?q={query}&limit=1"
    try:
        res = requests.get(url, timeout=5).json()
        if res.get("data"):
            return res["data"][0]["album"]["cover_medium"]
    except Exception:
        pass
    return "https://via.placeholder.com/300?text=No+Cover"


print("Descargando carátulas...")
covers = []
for _, row in df_podado.iterrows():
    covers.append(get_cover_url(row["track_name"], row["artists"]))
    time.sleep(0.1)  # Pausa corta para no saturar la API

df_podado["image_url"] = covers

df_podado["description"] = (
    "Artist: "
    + df_podado["artists"].str.replace(";", ", ")
    + " | Album: "
    + df_podado["album_name"]
    + " | Genre: "
    + df_podado["track_genre"].str.capitalize()
    + " | Tempo: "
    + df_podado["tempo"].round(0).astype(int).astype(str)
    + " BPM"
)

df_podado.to_csv("spotify_curated_55.csv", index=False)
print(f"Listo: guardado 'spotify_curated_55.csv' con {len(df_podado)} canciones.")
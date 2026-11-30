import io
import zipfile
import pandas as pd
from typing import Dict


def extract_csvs_from_zip(zip_bytes: bytes) -> Dict[str, pd.DataFrame]:
    dfs = {
        "watched": pd.DataFrame(),
        "ratings": pd.DataFrame(),
        "diary": pd.DataFrame(),
        "reviews": pd.DataFrame(),
        "watchlist": pd.DataFrame()
    }

    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        print("ARCHIVOS EN EL ZIP:", z.namelist())
        for filename in z.namelist():
            norm_name = filename.replace("\\", "/").lower()

            # Ignorar subcarpetas de borrados, huérfanos o likes para no pisar los CSV principales
            if any(folder in norm_name for folder in ["deleted/", "orphaned/", "likes/", "lists/"]):
                continue

            base_name = norm_name.split("/")[-1]

            if base_name == "watched.csv":
                dfs["watched"] = pd.read_csv(z.open(filename))
            elif base_name == "ratings.csv":
                dfs["ratings"] = pd.read_csv(z.open(filename))
            elif base_name == "diary.csv":
                dfs["diary"] = pd.read_csv(z.open(filename))
            elif base_name == "reviews.csv":
                dfs["reviews"] = pd.read_csv(z.open(filename))
            elif base_name == "watchlist.csv":
                dfs["watchlist"] = pd.read_csv(z.open(filename))

    for k, v in dfs.items():
        print(f"CSV CARGADO [{k}] -> {len(v)} filas")

    return dfs
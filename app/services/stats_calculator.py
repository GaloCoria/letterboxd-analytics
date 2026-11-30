import datetime
import pandas as pd
import numpy as np
import pycountry
from typing import Dict, Any, List, Optional

DIAS_ORDEN = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES_ORDEN = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
ESCALAS_RATINGS = [f"{x/2:.1f}" for x in range(1, 11)]

ISO2_TO_ISO3_EXPLICIT = {
    "KR": "KOR", "KP": "PRK", "JP": "JPN", "CN": "CHN", "HK": "HKG", "TW": "TWN",
    "US": "USA", "GB": "GBR", "UK": "GBR", "FR": "FRA", "IT": "ITA", "DE": "DEU",
    "ES": "ESP", "AR": "ARG", "MX": "MEX", "BR": "BRA", "CA": "CAN", "AU": "AUS",
    "NZ": "NZL", "RU": "RUS", "SU": "RUS", "SE": "SWE", "DK": "DNK", "NO": "NOR",
    "FI": "FIN", "PL": "POL", "IR": "IRN", "IN": "IND", "IE": "IRL", "BE": "BEL",
    "AT": "AUT", "CH": "CHE", "NL": "NLD", "PT": "PRT", "CZ": "CZE", "HU": "HUN",
    "GR": "GRC", "RO": "ROU", "TR": "TUR", "TH": "THA", "PH": "PHL", "ID": "IDN",
    "VN": "VNM", "CL": "CHL", "CO": "COL", "UY": "URY", "PE": "PER", "CU": "CUB",
    "ZA": "ZAF", "EG": "EGY", "SN": "SEN", "NG": "NGA", "MA": "MAR", "IL": "ISR",
    # Códigos históricos frecuentes en TMDB
    "XC": "CZE", "YU": "SRB", "CS": "SRB", "DD": "DEU", "XG": "DEU", "XK": "XKX",
    "AN": "CUW",
}

LANG_TO_COUNTRY_FALLBACK = {
    "ko": ("KR", "South Korea"),
    "ja": ("JP", "Japan"),
    "fr": ("FR", "France"),
    "it": ("IT", "Italy"),
    "es": ("ES", "Spain"),
    "de": ("DE", "Germany"),
    "pt": ("BR", "Brazil"),
    "ru": ("RU", "Russia"),
    "zh": ("CN", "China"),
    "cn": ("HK", "Hong Kong"),
    "sv": ("SE", "Sweden"),
    "da": ("DK", "Denmark"),
    "pl": ("PL", "Poland"),
    "fa": ("IR", "Iran"),
    "hi": ("IN", "India"),
}

REGIONES_MAP = {
    # Norteamérica
    "US": "Norteamérica", "CA": "Norteamérica",
    # Latinoamérica y Caribe
    "AR": "Latinoamérica", "MX": "Latinoamérica", "BR": "Latinoamérica", "CL": "Latinoamérica",
    "CO": "Latinoamérica", "UY": "Latinoamérica", "PE": "Latinoamérica", "CU": "Latinoamérica",
    "VE": "Latinoamérica", "BO": "Latinoamérica", "EC": "Latinoamérica", "PY": "Latinoamérica",
    "CR": "Latinoamérica", "PA": "Latinoamérica", "GT": "Latinoamérica", "HN": "Latinoamérica",
    "SV": "Latinoamérica", "NI": "Latinoamérica", "DO": "Latinoamérica", "PR": "Latinoamérica",
    "HT": "Latinoamérica", "JM": "Latinoamérica", "TT": "Latinoamérica", "BZ": "Latinoamérica",
    "GY": "Latinoamérica", "SR": "Latinoamérica", "BS": "Latinoamérica", "BB": "Latinoamérica",
    "AN": "Latinoamérica", "AW": "Latinoamérica", "CW": "Latinoamérica",
    # Europa
    "GB": "Europa", "UK": "Europa", "FR": "Europa", "IT": "Europa", "DE": "Europa", "ES": "Europa",
    "SE": "Europa", "DK": "Europa", "NO": "Europa", "FI": "Europa", "PL": "Europa", "RU": "Europa",
    "SU": "Europa", "IE": "Europa", "BE": "Europa", "AT": "Europa", "CZ": "Europa", "GR": "Europa",
    "CH": "Europa", "NL": "Europa", "PT": "Europa", "HU": "Europa", "RO": "Europa",
    "UA": "Europa", "BY": "Europa", "RS": "Europa", "HR": "Europa", "SI": "Europa", "BA": "Europa",
    "MK": "Europa", "BG": "Europa", "SK": "Europa", "LT": "Europa", "LV": "Europa", "EE": "Europa",
    "IS": "Europa", "LU": "Europa", "MT": "Europa", "CY": "Europa", "AL": "Europa", "MD": "Europa",
    "ME": "Europa", "MC": "Europa", "AD": "Europa", "LI": "Europa", "SM": "Europa", "VA": "Europa",
    "XC": "Europa", "YU": "Europa", "CS": "Europa", "DD": "Europa", "XG": "Europa", "XK": "Europa",
    # Asia
    "JP": "Asia", "KR": "Asia", "KP": "Asia", "CN": "Asia", "HK": "Asia", "TW": "Asia",
    "IN": "Asia", "IR": "Asia", "TH": "Asia", "PH": "Asia", "ID": "Asia", "VN": "Asia",
    "TR": "Asia", "IL": "Asia", "PK": "Asia", "BD": "Asia", "LK": "Asia", "NP": "Asia",
    "MM": "Asia", "KH": "Asia", "LA": "Asia", "MY": "Asia", "SG": "Asia", "MN": "Asia",
    "KZ": "Asia", "UZ": "Asia", "KG": "Asia", "TJ": "Asia", "TM": "Asia", "GE": "Asia",
    "AM": "Asia", "AZ": "Asia", "IQ": "Asia", "SY": "Asia", "LB": "Asia", "JO": "Asia",
    "SA": "Asia", "AE": "Asia", "QA": "Asia", "KW": "Asia", "OM": "Asia", "YE": "Asia",
    "BH": "Asia", "AF": "Asia", "PS": "Asia", "MO": "Asia", "BN": "Asia", "BT": "Asia",
    # Oceanía
    "AU": "Oceanía", "NZ": "Oceanía", "FJ": "Oceanía", "PG": "Oceanía", "WS": "Oceanía",
    "TO": "Oceanía", "NC": "Oceanía", "PF": "Oceanía",
    # África
    "ZA": "África", "EG": "África", "SN": "África", "NG": "África", "MA": "África",
    "DZ": "África", "TN": "África", "LY": "África", "ET": "África", "KE": "África",
    "TZ": "África", "UG": "África", "GH": "África", "CM": "África", "CI": "África",
    "CD": "África", "CG": "África", "AO": "África", "ZW": "África", "MZ": "África",
    "MG": "África", "BF": "África", "ML": "África", "NE": "África", "RW": "África",
    "SD": "África", "BW": "África", "NA": "África", "MU": "África", "ZM": "África",
    "MR": "África", "TD": "África", "SO": "África", "BJ": "África", "TG": "África",
}


def _iso2_to_iso3(iso2: str) -> Optional[str]:
    if not iso2:
        return None
    code = iso2.upper().strip()
    if code in ISO2_TO_ISO3_EXPLICIT:
        return ISO2_TO_ISO3_EXPLICIT[code]
    try:
        country = pycountry.countries.get(alpha_2=code)
        if country:
            return country.alpha_3
        historic = pycountry.historic_countries.get(alpha_2=code)
        if historic:
            return historic.alpha_3
        return None
    except Exception:
        return None


COLUMNAS_BASE = ["Date", "Name", "Year", "Letterboxd URI", "Rating"]


def _tiene_columnas(df: pd.DataFrame, *cols: str) -> bool:
    return not df.empty and all(c in df.columns for c in cols)


def _limpiar_nombre_anio(df: pd.DataFrame) -> pd.DataFrame:
    """Descarta filas sin Name/Year y fuerza Year a int (tolera años no numéricos)."""
    out = df.copy()
    out["Year"] = pd.to_numeric(out["Year"], errors="coerce")
    out = out.dropna(subset=["Name", "Year"])
    out["Year"] = out["Year"].astype(int)
    return out


def _fechas(df: pd.DataFrame, col: str) -> pd.Series:
    """Serie de fechas válidas de la columna indicada, o vacía si la columna no existe."""
    if not _tiene_columnas(df, col):
        return pd.Series(dtype="datetime64[ns]")
    return pd.to_datetime(df[col], errors="coerce").dropna()


def _ratings_validos(ratings_df: pd.DataFrame) -> pd.Series:
    if not _tiene_columnas(ratings_df, "Rating"):
        return pd.Series(dtype=float)
    return pd.to_numeric(ratings_df["Rating"], errors="coerce").dropna()


def _merge_watched_ratings(watched_df: pd.DataFrame, ratings_df: pd.DataFrame) -> pd.DataFrame:
    if not _tiene_columnas(watched_df, "Name", "Year"):
        return pd.DataFrame(columns=COLUMNAS_BASE)

    df = _limpiar_nombre_anio(watched_df)
    if "Date" not in df.columns:
        df["Date"] = np.nan

    if not _tiene_columnas(ratings_df, "Rating"):
        df["Rating"] = np.nan
        return df

    rat = ratings_df.copy()
    rat["Rating"] = pd.to_numeric(rat["Rating"], errors="coerce")

    uri_col_w = "Letterboxd URI" if "Letterboxd URI" in df.columns else ("URI" if "URI" in df.columns else None)
    uri_col_r = "Letterboxd URI" if "Letterboxd URI" in rat.columns else ("URI" if "URI" in rat.columns else None)

    if uri_col_w and uri_col_r:
        rat_dedup = rat.drop_duplicates(subset=[uri_col_r])
        merged = pd.merge(df, rat_dedup[[uri_col_r, "Rating"]], left_on=uri_col_w, right_on=uri_col_r, how="left")
    elif _tiene_columnas(rat, "Name", "Year"):
        rat_dedup = _limpiar_nombre_anio(rat).drop_duplicates(subset=["Name", "Year"])
        merged = pd.merge(df, rat_dedup[["Name", "Year", "Rating"]], on=["Name", "Year"], how="left")
    else:
        df["Rating"] = np.nan
        merged = df

    return merged


def calcular_resumen(watched_df: pd.DataFrame, ratings_df: pd.DataFrame, watchlist_df: pd.DataFrame) -> Dict[str, Any]:
    total_watched = len(watched_df)
    total_rated = len(ratings_df)
    total_watchlist = len(watchlist_df)
    ratio_pct = round((total_rated / total_watched) * 100, 1) if total_watched > 0 else 0.0

    s_rat = _ratings_validos(ratings_df)
    if not s_rat.empty:
        avg_rating = round(float(s_rat.mean()), 2)
        mediana = round(float(s_rat.median()), 2)
        moda = round(float(s_rat.mode().iloc[0]), 2) if not s_rat.mode().empty else avg_rating
        desviacion = round(float(s_rat.std()), 2) if len(s_rat) > 1 else 0.0
        pct_aprobadas = round(float((s_rat >= 3.0).mean() * 100), 1)
    else:
        avg_rating, mediana, moda, desviacion, pct_aprobadas = 0.0, 0.0, 0.0, 0.0, 0.0

    if s_rat.empty:
        perfil = "Sin calificaciones"
    elif avg_rating >= 4.0:
        perfil = "Entusiasta Generoso"
    elif avg_rating >= 3.5:
        perfil = "Cinéfilo Equilibrado"
    elif avg_rating >= 3.0:
        perfil = "Crítico Selectivo"
    else:
        perfil = "Crítico Implacable"

    current_year = datetime.date.today().year
    years = pd.to_numeric(watched_df["Year"], errors="coerce").dropna().astype(int) if _tiene_columnas(watched_df, "Year") else pd.Series(dtype=int)
    if not years.empty:
        edad_promedio = int(round(current_year - years.mean()))
        anio_min = int(years.min())
        anio_max = int(years.max())
    else:
        edad_promedio, anio_min, anio_max = 0, 0, 0

    return {
        "peliculas_vistas": total_watched,
        "peliculas_puntuadas": total_rated,
        "en_watchlist": total_watchlist,
        "promedio_general": avg_rating,
        "mediana_rating": mediana,
        "moda_rating": moda,
        "desviacion_rating": desviacion,
        "pct_aprobadas": pct_aprobadas,
        "perfil_critico": perfil,
        "ratio_puntuadas_pct": ratio_pct,
        "edad_promedio_peliculas": edad_promedio,
        "anio_mas_antiguo": anio_min,
        "anio_mas_reciente": anio_max
    }


def calcular_distribucion_ratings(ratings_df: pd.DataFrame) -> Dict[str, int]:
    base = {k: 0 for k in ESCALAS_RATINGS}
    counts = _ratings_validos(ratings_df).value_counts()
    for k, v in counts.items():
        key_str = f"{float(k):.1f}"
        if key_str in base:
            base[key_str] = int(v)
    return base


def calcular_analisis_decadas(watched_df: pd.DataFrame, ratings_df: pd.DataFrame) -> List[Dict[str, Any]]:
    if watched_df.empty or "Year" not in watched_df.columns:
        return []
    merged = _merge_watched_ratings(watched_df, ratings_df)
    total = len(merged)
    merged["decada_num"] = (merged["Year"].astype(int) // 10) * 10
    grouped = merged.groupby("decada_num").agg(
        cantidad=("Name", "count"),
        promedio_rating=("Rating", lambda s: round(float(s.mean()), 2) if not s.dropna().empty else None)
    ).reset_index().sort_values("decada_num")

    return [
        {
            "decada": f"{int(row['decada_num'])}s",
            "cantidad": int(row["cantidad"]),
            "porcentaje": round((int(row["cantidad"]) / total) * 100, 1),
            "promedio_rating": row["promedio_rating"] if pd.notna(row["promedio_rating"]) else None
        }
        for _, row in grouped.iterrows()
    ]


def calcular_anios_estreno(watched_df: pd.DataFrame, ratings_df: pd.DataFrame):
    if watched_df.empty or "Year" not in watched_df.columns:
        return [], []
    merged = _merge_watched_ratings(watched_df, ratings_df)
    grouped = merged.groupby("Year").agg(
        vistas=("Name", "count"),
        promedio_rating=("Rating", lambda s: round(float(s.mean()), 2) if not s.dropna().empty else 0.0),
        obras_maestras=("Rating", lambda s: int((s >= 4.5).sum()))
    ).reset_index()

    filtro_calidad = grouped[grouped["vistas"] >= 5].sort_values(by=["promedio_rating", "vistas"], ascending=[False, False]).head(10)
    filtro_volumen = grouped.sort_values(by=["vistas", "promedio_rating"], ascending=[False, False]).head(10)

    def to_list(sub_df):
        return [
            {
                "anio": int(r["Year"]),
                "vistas": int(r["vistas"]),
                "promedio_rating": float(r["promedio_rating"]),
                "obras_maestras": int(r["obras_maestras"])
            }
            for _, r in sub_df.iterrows()
        ]
    return to_list(filtro_calidad), to_list(filtro_volumen)


def calcular_linea_tiempo_epica(merged_df: pd.DataFrame, tmdb_cache: Dict[str, Any]) -> List[Dict[str, Any]]:
    if merged_df.empty:
        return []
    df = merged_df.copy()
    if "Date" in df.columns:
        df["_fecha_ord"] = pd.to_datetime(df["Date"], errors="coerce")
        df = df.sort_values("_fecha_ord", ascending=True, na_position="last", kind="mergesort")
    df = df.reset_index(drop=True)
    total = len(df)
    posiciones = [1, 50, 100, 250, 500, 750, 1000]
    hitos = []
    prev_date = None

    def _make_hito(label: str, row: pd.Series, calc_days: bool = True):
        nonlocal prev_date
        key = f"{row['Name']} ({int(row['Year'])})"
        meta = tmdb_cache.get(key, {})
        raw_date = row.get("Date")
        cur_date_str = str(raw_date) if pd.notna(raw_date) and str(raw_date).strip() else "-"
        cur_date = pd.to_datetime(raw_date, errors="coerce")

        dias_diff = None
        if calc_days and pd.notna(cur_date):
            if prev_date is not None and pd.notna(prev_date):
                dias_diff = max(0, int((cur_date - prev_date).days))
            prev_date = cur_date

        return {
            "hito": label,
            "nombre": str(row["Name"]),
            "anio": int(row["Year"]),
            "fecha_registro": cur_date_str,
            "rating": float(row["Rating"]) if pd.notna(row.get("Rating")) else None,
            "dias_desde_anterior": dias_diff,
            "poster_url": meta.get("poster_url")
        }

    for pos in posiciones:
        if pos <= total:
            hitos.append(_make_hito(f"Película #{pos}", df.iloc[pos - 1], calc_days=True))

    if total > 1 and total not in posiciones:
        hitos.append(_make_hito(f"Última (#{total})", df.iloc[-1], calc_days=True))

    # Primer 5.0★ y primer 0.5★
    df_5 = df[df["Rating"] == 5.0]
    if not df_5.empty:
        hitos.append(_make_hito("Primera 5.0★", df_5.iloc[0], calc_days=False))

    df_05 = df[df["Rating"] == 0.5]
    if not df_05.empty:
        hitos.append(_make_hito("Primer 0.5★", df_05.iloc[0], calc_days=False))

    return hitos


def calcular_actividad(diary_df: pd.DataFrame, watched_df: pd.DataFrame) -> Dict[str, Any]:
    total_diario = len(diary_df)
    total_rewatches = int((diary_df["Rewatch"] == "Yes").sum()) if not diary_df.empty and "Rewatch" in diary_df.columns else 0

    if _tiene_columnas(diary_df, "Watched Date") and len(diary_df) >= 15:
        fechas = _fechas(diary_df, "Watched Date")
        fuente = "Diario de Visualización (Watched Date)"
    else:
        fechas = _fechas(watched_df, "Date")
        fuente = "Historial de Registro en Cuenta (Watched CSV)"

    por_anio = {}
    por_mes = {m: 0 for m in MESES_ORDEN}
    por_dia = {d: 0 for d in DIAS_ORDEN}
    racha_max = 0

    if not fechas.empty:
        anios_counts = fechas.dt.year.value_counts().sort_index()
        por_anio = {str(int(k)): int(v) for k, v in anios_counts.items()}
        mes_counts = fechas.dt.month.value_counts()
        for m_idx, count in mes_counts.items():
            por_mes[MESES_ORDEN[int(m_idx) - 1]] = int(count)
        dia_counts = fechas.dt.day_of_week.value_counts()
        for d_idx, count in dia_counts.items():
            por_dia[DIAS_ORDEN[int(d_idx)]] = int(count)
        fechas_unicas = pd.Series(pd.to_datetime(fechas.dt.date.unique())).sort_values()
        if len(fechas_unicas) == 1:
            racha_max = 1
        elif len(fechas_unicas) > 1:
            diffs = fechas_unicas.diff().dt.days
            grupos = (diffs != 1).cumsum()
            racha_max = int(grupos.value_counts().max())

    return {
        "fuente_datos": fuente,
        "total_registros_diario": total_diario,
        "total_rewatches": total_rewatches,
        "por_anio_actividad": por_anio,
        "por_mes_actividad": por_mes,
        "por_dia_semana": por_dia,
        "racha_maxima_dias": racha_max
    }


def obtener_extremos_ratings(ratings_df: pd.DataFrame):
    if not _tiene_columnas(ratings_df, "Name", "Year", "Rating"):
        return [], []
    df = _limpiar_nombre_anio(ratings_df)
    df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
    df = df.dropna(subset=["Rating"])
    if "Date" in df.columns:
        df["_fecha_ord"] = pd.to_datetime(df["Date"], errors="coerce")
        obras_maestras = df[df["Rating"] == 5.0].sort_values(
            "_fecha_ord", ascending=False, na_position="last", kind="mergesort"
        ).head(12)
        peores = df.sort_values(
            by=["Rating", "_fecha_ord"], ascending=[True, False], na_position="last", kind="mergesort"
        ).head(10)
    else:
        obras_maestras = df[df["Rating"] == 5.0].tail(12).iloc[::-1]
        peores = df.sort_values(by="Rating", ascending=True, kind="mergesort").head(10)

    def format_list(sub):
        return [
            {
                "nombre": str(r["Name"]),
                "anio": int(r["Year"]),
                "rating": float(r["Rating"]),
                "fecha": str(r["Date"]) if ("Date" in r.index and pd.notna(r["Date"]) and str(r["Date"]).strip()) else "-"
            }
            for _, r in sub.iterrows()
        ]
    return format_list(obras_maestras), format_list(peores)


def calcular_mesa_chica(
    merged_df: pd.DataFrame,
    tmdb_cache: Dict[str, Any],
    global_avg: float,
    min_dir: int = 4,
    min_act: int = 5
) -> Dict[str, Any]:
    if not tmdb_cache or merged_df.empty:
        return {
            "tmdb_activo": False, "peliculas_analizadas": 0,
            "min_pelis_director": min_dir, "min_pelis_actor": min_act,
            "directores_calidad": [], "directores_volumen": [],
            "actores_calidad": [], "actores_volumen": [],
            "todos_directores": [], "todos_actores": [],
            "duplas_fetiche": []
        }

    dir_records, act_records, duo_records = {}, {}, {}
    matched_movies = 0

    for _, row in merged_df.iterrows():
        key = f"{row['Name']} ({row['Year']})"
        meta = tmdb_cache.get(key)
        if not meta:
            continue

        matched_movies += 1
        rating = float(row["Rating"]) if pd.notna(row["Rating"]) else None
        movie_title = f"{row['Name']} ({row['Year']})"

        dirs_meta = meta.get("directors", [])
        acts_meta = meta.get("actors", [])

        for d in dirs_meta:
            pid = d.get("id") if d.get("id") is not None else d["nombre"]
            if pid not in dir_records:
                dir_records[pid] = {
                    "tmdb_id": d.get("id"),
                    "nombre": d["nombre"], "foto_url": d.get("foto_url"),
                    "vistas": 0, "ratings": [], "pelis": [],
                    "dist": {k: 0 for k in ESCALAS_RATINGS}
                }
            dir_records[pid]["vistas"] += 1
            if not dir_records[pid]["foto_url"] and d.get("foto_url"):
                dir_records[pid]["foto_url"] = d["foto_url"]
            if rating is not None:
                dir_records[pid]["ratings"].append(rating)
                dir_records[pid]["pelis"].append((rating, f"{movie_title} [{rating}★]"))
                r_key = f"{rating:.1f}"
                if r_key in dir_records[pid]["dist"]:
                    dir_records[pid]["dist"][r_key] += 1
            else:
                dir_records[pid]["pelis"].append((0.0, f"{movie_title} [Sin calif.]"))

        for a in acts_meta:
            pid = a.get("id") if a.get("id") is not None else a["nombre"]
            if pid not in act_records:
                act_records[pid] = {
                    "tmdb_id": a.get("id"),
                    "nombre": a["nombre"], "foto_url": a.get("foto_url"),
                    "vistas": 0, "ratings": [], "pelis": [],
                    "dist": {k: 0 for k in ESCALAS_RATINGS}
                }
            act_records[pid]["vistas"] += 1
            if not act_records[pid]["foto_url"] and a.get("foto_url"):
                act_records[pid]["foto_url"] = a["foto_url"]
            if rating is not None:
                act_records[pid]["ratings"].append(rating)
                act_records[pid]["pelis"].append((rating, f"{movie_title} [{rating}★]"))
                r_key = f"{rating:.1f}"
                if r_key in act_records[pid]["dist"]:
                    act_records[pid]["dist"][r_key] += 1
            else:
                act_records[pid]["pelis"].append((0.0, f"{movie_title} [Sin calif.]"))

        # Duplas Director + Actor (excluyendo cuando el director actúa en su propia película)
        for d in dirs_meta:
            d_pid = d.get("id") if d.get("id") is not None else d["nombre"]
            for a in acts_meta:
                a_pid = a.get("id") if a.get("id") is not None else a["nombre"]
                if d_pid == a_pid or d["nombre"] == a["nombre"]:
                    continue
                duo_key = (d_pid, a_pid)
                if duo_key not in duo_records:
                    duo_records[duo_key] = {
                        "director": d["nombre"],
                        "actor": a["nombre"],
                        "director_foto": d.get("foto_url"),
                        "actor_foto": a.get("foto_url"),
                        "peliculas_juntos": 0,
                        "ratings": [],
                        "pelis": [],
                    }
                rec = duo_records[duo_key]
                rec["peliculas_juntos"] += 1
                if not rec["director_foto"] and d.get("foto_url"):
                    rec["director_foto"] = d["foto_url"]
                if not rec["actor_foto"] and a.get("foto_url"):
                    rec["actor_foto"] = a["foto_url"]
                if rating is not None:
                    rec["ratings"].append(rating)
                    rec["pelis"].append((rating, f"{movie_title} [{rating}★]"))
                else:
                    rec["pelis"].append((0.0, f"{movie_title} [Sin calif.]"))

    def _build_rankings(records_dict: Dict[str, Any], m_min: int):
        lista = []
        for info in records_dict.values():
            v_vistas = info["vistas"]
            rats = info["ratings"]
            v_calif = len(rats)
            r_mean = float(np.mean(rats)) if v_calif > 0 else 0.0
            wr = (v_calif / (v_calif + m_min)) * r_mean + (m_min / (v_calif + m_min)) * global_avg if v_calif > 0 else 0.0
            pelis_ordenadas = [p[1] for p in sorted(info["pelis"], key=lambda x: x[0], reverse=True)]
            mejor_peli = pelis_ordenadas[0] if pelis_ordenadas else "-"

            lista.append({
                "tmdb_id": info.get("tmdb_id"),
                "nombre": info["nombre"],
                "foto_url": info["foto_url"],
                "vistas": v_vistas,
                "calificadas": v_calif,
                "promedio_simple": round(r_mean, 2),
                "score_ponderado": round(wr, 2),
                "mejor_pelicula": mejor_peli,
                "lista_peliculas": pelis_ordenadas,
                "distribucion_ratings": info["dist"]
            })

        calidad = [x for x in lista if x["vistas"] >= m_min and x["calificadas"] >= 2]
        calidad.sort(key=lambda x: (x["score_ponderado"], x["vistas"], x["promedio_simple"]), reverse=True)
        volumen = sorted(lista, key=lambda x: (x["vistas"], x["score_ponderado"]), reverse=True)
        todos_ordenados = sorted([x for x in lista if x["vistas"] >= 2], key=lambda x: (x["vistas"], x["score_ponderado"]), reverse=True)
        return calidad[:5], volumen[:5], todos_ordenados[:150]

    dir_cal, dir_vol, todos_dir = _build_rankings(dir_records, min_dir)
    act_cal, act_vol, todos_act = _build_rankings(act_records, min_act)

    duplas = []
    for info in duo_records.values():
        if info["peliculas_juntos"] < 2:
            continue
        rats = info["ratings"]
        duplas.append({
            "director": info["director"],
            "actor": info["actor"],
            "director_foto": info["director_foto"],
            "actor_foto": info["actor_foto"],
            "peliculas_juntos": info["peliculas_juntos"],
            "calificadas": len(rats),
            "promedio_rating": round(float(np.mean(rats)), 2) if rats else 0.0,
            "peliculas": [p[1] for p in sorted(info["pelis"], key=lambda x: x[0], reverse=True)],
        })
    duplas.sort(key=lambda x: (x["peliculas_juntos"], x["promedio_rating"], x["calificadas"]), reverse=True)

    return {
        "tmdb_activo": matched_movies > 0,
        "peliculas_analizadas": matched_movies,
        "min_pelis_director": min_dir,
        "min_pelis_actor": min_act,
        "directores_calidad": dir_cal,
        "directores_volumen": dir_vol,
        "actores_calidad": act_cal,
        "actores_volumen": act_vol,
        "todos_directores": todos_dir,
        "todos_actores": todos_act,
        "duplas_fetiche": duplas[:12],
    }


def calcular_pasaporte(merged_df: pd.DataFrame, tmdb_cache: Dict[str, Any]) -> Dict[str, Any]:
    country_stats = {}
    region_counts = {"Norteamérica": 0, "Europa": 0, "Asia": 0, "Latinoamérica": 0, "Oceanía": 0, "África": 0}
    total_asignaciones = 0

    for _, row in merged_df.iterrows():
        meta = tmdb_cache.get(f"{row['Name']} ({row['Year']})")
        if not meta:
            continue
        rating = float(row["Rating"]) if pd.notna(row["Rating"]) else None

        countries_list = list(meta.get("countries") or [])
        orig_lang = (meta.get("original_language") or "").lower().strip()

        if not countries_list and orig_lang in LANG_TO_COUNTRY_FALLBACK:
            iso2_fb, name_fb = LANG_TO_COUNTRY_FALLBACK[orig_lang]
            countries_list = [{"iso_2": iso2_fb, "name": name_fb}]

        for c in countries_list:
            iso2 = (c.get("iso_2") or "").upper().strip()
            cname = c.get("name") or iso2
            if not iso2:
                continue
            iso3 = _iso2_to_iso3(iso2)
            if not iso3:
                continue
            reg = REGIONES_MAP.get(iso2, "Otros")
            region_counts[reg] = region_counts.get(reg, 0) + 1
            total_asignaciones += 1

            if iso3 not in country_stats:
                country_stats[iso3] = {"iso_3": iso3, "nombre": cname, "region": reg, "cantidad": 0, "ratings": []}
            country_stats[iso3]["cantidad"] += 1
            if rating is not None:
                country_stats[iso3]["ratings"].append(rating)

    paises_list = []
    for info in country_stats.values():
        avg_r = round(float(np.mean(info["ratings"])), 2) if info["ratings"] else 0.0
        paises_list.append({
            "iso_3": info["iso_3"],
            "nombre": info["nombre"],
            "region": info["region"],
            "cantidad": info["cantidad"],
            "promedio_rating": avg_r
        })
    paises_list.sort(key=lambda x: x["cantidad"], reverse=True)

    no_anglo = [p for p in paises_list if p["iso_3"] not in ["USA", "GBR", "CAN", "AUS", "NZL"]]
    fetiche = f"{no_anglo[0]['nombre']} ({no_anglo[0]['cantidad']} pelis)" if no_anglo else "Ninguno aún"

    dist_reg = {
        k: round((v / total_asignaciones) * 100, 1) if total_asignaciones > 0 else 0.0
        for k, v in region_counts.items()
    }
    fronteras = [k for k, pct in dist_reg.items() if k != "Otros" and pct < 2.0]

    return {
        "total_paises": len(paises_list),
        "pais_fetiche_no_anglo": fetiche,
        "distribucion_regional_pct": dist_reg,
        "fronteras_inexploradas": fronteras,
        "paises": paises_list
    }


def calcular_generos(merged_df: pd.DataFrame, tmdb_cache: Dict[str, Any]) -> Dict[str, Any]:
    gen_records = {}
    for _, row in merged_df.iterrows():
        meta = tmdb_cache.get(f"{row['Name']} ({row['Year']})")
        if not meta:
            continue
        rating = float(row["Rating"]) if pd.notna(row["Rating"]) else None
        runtime = int(meta.get("runtime") or 0)
        for g in meta.get("genres", []):
            if g not in gen_records:
                gen_records[g] = {"vistas": 0, "ratings": [], "runtimes": []}
            gen_records[g]["vistas"] += 1
            if rating is not None:
                gen_records[g]["ratings"].append(rating)
            if runtime > 0:
                gen_records[g]["runtimes"].append(runtime)

    matriz = []
    for g, info in gen_records.items():
        matriz.append({
            "genero": g,
            "vistas": info["vistas"],
            "promedio_rating": round(float(np.mean(info["ratings"])), 2) if info["ratings"] else 0.0,
            "minutos_promedio": int(round(np.mean(info["runtimes"]))) if info["runtimes"] else 0
        })

    matriz.sort(key=lambda x: x["vistas"], reverse=True)
    mas_visto = matriz[0]["genero"] if matriz else "-"
    con_minimo = [x for x in matriz if x["vistas"] >= 5]
    mejor_calif = sorted(con_minimo, key=lambda x: x["promedio_rating"], reverse=True)[0]["genero"] if con_minimo else mas_visto

    return {
        "genero_mas_visto": mas_visto,
        "genero_mejor_calificado": mejor_calif,
        "radar_top": matriz[:8],
        "matriz_completa": matriz
    }


def calcular_screen_time(merged_df: pd.DataFrame, diary_df: pd.DataFrame, tmdb_cache: Dict[str, Any]) -> Dict[str, Any]:
    runtimes = []
    buckets = {"< 90 min (Cortas)": 0, "90-120 min (Estándar)": 0, "120-150 min (Largas)": 0, "+150 min (Épicas)": 0}

    for _, row in merged_df.iterrows():
        meta = tmdb_cache.get(f"{row['Name']} ({row['Year']})")
        rt = int(meta.get("runtime") or 0) if meta else 0
        if rt > 0:
            runtimes.append(rt)
            if rt < 90:
                buckets["< 90 min (Cortas)"] += 1
            elif rt <= 120:
                buckets["90-120 min (Estándar)"] += 1
            elif rt <= 150:
                buckets["120-150 min (Largas)"] += 1
            else:
                buckets["+150 min (Épicas)"] += 1

    total_min = int(sum(runtimes))
    horas = int(round(total_min / 60))
    dias = round(total_min / (60 * 24), 1)
    avg_min = int(round(np.mean(runtimes))) if runtimes else 0
    pref = max(buckets.items(), key=lambda x: x[1])[0] if runtimes else "-"

    vueltas_mundo = round(horas / 42, 1)
    equivalencia = f"Equivale a dar {vueltas_mundo} vueltas al mundo en avión o ver la trilogía extendida de El Señor de los Anillos {round(horas / 11.4, 1)} veces."

    if _tiene_columnas(diary_df, "Watched Date") and len(diary_df) >= 10:
        serie_dias = diary_df["Watched Date"]
    elif _tiene_columnas(merged_df, "Date"):
        serie_dias = merged_df["Date"]
    else:
        serie_dias = pd.Series(dtype=object)
    day_counts = serie_dias.dropna().value_counts()
    if not day_counts.empty:
        best_day = str(day_counts.index[0])
        best_count = int(day_counts.iloc[0])
        best_mins = best_count * (avg_min if avg_min > 0 else 110)
    else:
        best_day, best_count, best_mins = "-", 0, 0

    return {
        "minutos_totales": total_min,
        "horas_totales": horas,
        "dias_equivalentes": dias,
        "equivalencia_curiosa": equivalencia,
        "duracion_promedio_min": avg_min,
        "preferencia_formato": pref,
        "distribucion_duracion": buckets,
        "dia_maraton_fecha": best_day,
        "dia_maraton_peliculas": best_count,
        "dia_maraton_minutos": best_mins
    }


def calcular_trofeos_badges(
    merged_df: pd.DataFrame,
    tmdb_cache: Dict[str, Any],
    pasaporte: Dict[str, Any],
    actividad: Dict[str, Any],
    screen_time: Dict[str, Any]
) -> List[Dict[str, Any]]:
    years = merged_df["Year"].dropna().astype(int) if not merged_df.empty else pd.Series(dtype=int)
    pre_1930 = int((years < 1930).sum())
    era_dorada = int(((years >= 1940) & (years < 1960)).sum())
    videoclub = int(((years >= 1980) & (years < 2000)).sum())

    lynch_count = 0
    kurosawa_count = 0
    epica_count = 0

    for _, row in merged_df.iterrows():
        meta = tmdb_cache.get(f"{row['Name']} ({row['Year']})", {})
        dirs = [d["nombre"] for d in meta.get("directors", [])]
        if "David Lynch" in dirs:
            lynch_count += 1
        if "Akira Kurosawa" in dirs:
            kurosawa_count += 1
        rt = int(meta.get("runtime") or 0)
        rat = float(row["Rating"]) if pd.notna(row.get("Rating")) else 0.0
        if rt >= 210 and rat >= 4.0:
            epica_count += 1

    paises_list = pasaporte.get("paises", [])
    total_paises = pasaporte.get("total_paises", 0)
    asiatico_count = sum(p["cantidad"] for p in paises_list if p["iso_3"] in ["JPN", "KOR"])
    maraton_max = screen_time.get("dia_maraton_peliculas", 0)
    racha_max = actividad.get("racha_maxima_dias", 0)

    def _badge(bid, icono, titulo, cat, desc, actual, meta, detalle):
        desb = actual >= meta
        pct = min(100.0, round((actual / meta) * 100, 1)) if meta > 0 else 100.0
        return {
            "id": bid, "icono": icono, "titulo": titulo, "categoria": cat,
            "descripcion": desc, "desbloqueado": desb,
            "progreso_actual": actual, "progreso_meta": meta,
            "porcentaje": pct, "detalle_logro": detalle
        }

    return [
        _badge("cine_mudo", "🏛️", "Pionero del Cine Mudo", "Historia", "Ver al menos 3 películas estrenadas antes de 1930.", pre_1930, 3, f"{pre_1930}/3 obras pre-1930"),
        _badge("era_dorada", "🎩", "Era Dorada de Hollywood", "Historia", "Ver 25 películas de las décadas de 1940 y 1950.", era_dorada, 25, f"{era_dorada}/25 clásicos de los 40s-50s"),
        _badge("videoclub", "📼", "Fiebre de Videoclub", "Historia", "Ver 50 películas de las décadas de 1980 y 1990.", videoclub, 50, f"{videoclub}/50 películas de los 80s-90s"),
        _badge("lynchiano", "☕", "Mundo Lynchiano", "Autores", "Ver 10 o más obras dirigidas por David Lynch.", lynch_count, 10, f"{lynch_count}/10 obras de David Lynch"),
        _badge("samurai", "⚔️", "Honor Samurai", "Autores", "Ver al menos 5 películas dirigidas por Akira Kurosawa.", kurosawa_count, 5, f"{kurosawa_count}/5 obras de Kurosawa"),
        _badge("resistencia", "⏳", "Resistencia Extrema", "Hábitos", "Ver una película de +210 min y calificarla con ≥ 4.0★.", epica_count, 1, f"{epica_count} épica(s) de +3.5 hs aprobadas"),
        _badge("maraton", "🔥", "Maratonista Insomne", "Hábitos", "Registrar 4 o más películas vistas en un mismo día.", maraton_max, 4, f"Récord actual: {maraton_max} en un día"),
        _badge("racha", "📅", "Hábito de Hierro", "Hábitos", "Mantener una racha de cine durante 7 días seguidos.", racha_max, 7, f"Racha máxima: {racha_max} días"),
        _badge("ciudadano", "🌏", "Ciudadano del Mundo", "Geografía", "Explorar cine de al menos 15 países distintos.", total_paises, 15, f"{total_paises}/15 países explorados"),
        _badge("asiatico", "⛩️", "Pasaporte Asiático", "Geografía", "Ver 20 películas producidas en Japón o Corea del Sur.", asiatico_count, 20, f"{asiatico_count}/20 de Japón + Corea del Sur"),
    ]


def calcular_pace_velocity(watched_df: pd.DataFrame, diary_df: pd.DataFrame) -> Dict[str, Any]:
    total_vistas = len(watched_df)
    restantes_1000 = max(0, 1000 - total_vistas)

    if _tiene_columnas(diary_df, "Watched Date") and len(diary_df) >= 15:
        fechas = _fechas(diary_df, "Watched Date")
    else:
        fechas = _fechas(watched_df, "Date")

    historico = []
    ritmo_90_sem = 0.0
    fecha_est = "¡Ya superaste las 1.000 películas!" if restantes_1000 == 0 else "Sin ritmo reciente"
    dias_est = 0

    if not fechas.empty:
        anios_counts = fechas.dt.year.value_counts().sort_index()
        for anio, count in anios_counts.items():
            historico.append({
                "anio": str(int(anio)),
                "total_peliculas": int(count),
                "promedio_semanal": round(float(count) / 52.0, 2),
                "promedio_mensual": round(float(count) / 12.0, 1)
            })

        max_date = fechas.max()
        cutoff_90 = max_date - pd.Timedelta(days=90)
        ultimos_90 = int((fechas >= cutoff_90).sum())
        ritmo_diario = ultimos_90 / 90.0 if ultimos_90 > 0 else (len(fechas) / 365.0)
        ritmo_90_sem = round(ritmo_diario * 7.0, 2)

        if restantes_1000 > 0 and ritmo_diario > 0:
            dias_est = int(round(restantes_1000 / ritmo_diario))
            target_date = datetime.date.today() + datetime.timedelta(days=dias_est)
            fecha_est = target_date.strftime("%d/%m/%Y")

    return {
        "ritmo_ultimos_90_dias_semanal": ritmo_90_sem,
        "peliculas_restantes_1000": restantes_1000,
        "fecha_estimada_1000": fecha_est,
        "dias_estimados_1000": dias_est,
        "historico_anual": historico
    }


def calcular_rewatch_stats(diary_df: pd.DataFrame, tmdb_cache: Dict[str, Any]) -> Dict[str, Any]:
    if not _tiene_columnas(diary_df, "Name", "Year"):
        return {
            "total_rewatches": 0,
            "pelicula_confort": "Sin datos en Diary",
            "veces_vista_confort": 0,
            "director_confort": "Ninguno registrado",
            "rewatches_director_confort": 0
        }

    df = _limpiar_nombre_anio(diary_df)
    date_col = "Watched Date" if "Watched Date" in df.columns else ("Date" if "Date" in df.columns else None)
    if date_col:
        df["_fecha_ord"] = pd.to_datetime(df[date_col], errors="coerce")
        df = df.sort_values("_fecha_ord", ascending=True, na_position="last", kind="mergesort")
    df["key"] = df["Name"].astype(str) + " (" + df["Year"].astype(str) + ")"

    # Detectar el ícono de Rewatch (columna Rewatch == 'Yes')
    if "Rewatch" in df.columns:
        df["es_rewatch"] = df["Rewatch"].astype(str).str.strip().str.lower().isin(["yes", "true", "1"])
    else:
        df["es_rewatch"] = False

    rewatches_por_peli = {}
    vistas_totales_por_peli = {}
    ratings_por_peli = {}

    for key, group in df.groupby("key"):
        n_filas = len(group)
        n_marcadas_rw = int(group["es_rewatch"].sum())

        # Si la primera fila en el diario ya tiene el ícono de Rewatch, significa que ya la habías visto antes de loguearla
        primera_es_rw = bool(group.iloc[0]["es_rewatch"])
        rw_calculados = max((n_filas - 1) + (1 if primera_es_rw else 0), n_marcadas_rw)

        if rw_calculados > 0:
            rewatches_por_peli[key] = rw_calculados
            vistas_totales_por_peli[key] = n_filas + (1 if primera_es_rw else 0)
            if "Rating" in group.columns and not group["Rating"].dropna().empty:
                ratings_por_peli[key] = float(group["Rating"].dropna().max())
            else:
                ratings_por_peli[key] = 0.0

    if not rewatches_por_peli:
        return {
            "total_rewatches": 0,
            "pelicula_confort": "Sin rewatches registrados",
            "veces_vista_confort": 1,
            "director_confort": "Ninguno registrado",
            "rewatches_director_confort": 0
        }

    total_rw = int(sum(rewatches_por_peli.values()))

    # Elegir película con más rewatches (desempata por tu nota más alta, ej. The Godfather Part II con 5.0★)
    peli_confort = max(
        rewatches_por_peli.keys(),
        key=lambda k: (rewatches_por_peli[k], vistas_totales_por_peli[k], ratings_por_peli.get(k, 0.0))
    )
    veces_confort = int(vistas_totales_por_peli[peli_confort])

    # Sumar rewatches por director (ej. Francis Ford Coppola suma por Godfather II y III)
    dir_rw_counts = {}
    for peli_key, rw_num in rewatches_por_peli.items():
        meta = tmdb_cache.get(peli_key, {})
        for d in meta.get("directors", []):
            dname = d["nombre"]
            dir_rw_counts[dname] = dir_rw_counts.get(dname, 0) + rw_num

    if dir_rw_counts:
        best_dir = max(dir_rw_counts.items(), key=lambda x: x[1])
        dir_confort = f"{best_dir[0]} ({best_dir[1]} rewatches)"
        dir_rw_num = int(best_dir[1])
    else:
        dir_confort, dir_rw_num = "Sin director en caché", 0

    return {
        "total_rewatches": total_rw,
        "pelicula_confort": peli_confort,
        "veces_vista_confort": veces_confort,
        "director_confort": dir_confort,
        "rewatches_director_confort": dir_rw_num
    }


def calcular_obscurity_stats(merged_df: pd.DataFrame, tmdb_cache: Dict[str, Any]) -> Dict[str, Any]:
    items = []
    for _, row in merged_df.iterrows():
        key = f"{row['Name']} ({row['Year']})"
        meta = tmdb_cache.get(key)
        if not meta or not meta.get("tmdb_id"):
            continue
        vc = int(meta.get("vote_count") or 0)
        if vc <= 0:
            continue
        items.append({
            "nombre": str(row["Name"]),
            "anio": int(row["Year"]),
            "vote_count": vc,
            "tu_rating": float(row["Rating"]) if pd.notna(row.get("Rating")) else None,
            "poster_url": meta.get("poster_url")
        })

    if not items:
        return {
            "snob_index": 50, "nivel_rareza_titulo": "Equilibrado",
            "votos_promedio_catalogo": 0, "mas_mainstream": [], "mas_underground": []
        }

    votos_list = [x["vote_count"] for x in items]
    avg_votes = int(round(np.mean(votos_list)))
    pct_under = sum(1 for v in votos_list if v < 1500) / len(votos_list)
    snob_index = int(min(99, max(5, round(pct_under * 100 + (1 - min(avg_votes, 8000) / 8000) * 35))))

    if snob_index >= 75:
        titulo = "Explorador de Culto y Vanguardia"
    elif snob_index >= 50:
        titulo = "Cinéfilo Curioso (Balance Autor / Mainstream)"
    elif snob_index >= 30:
        titulo = "Clásico y Consagrado"
    else:
        titulo = "Amante de los Tanques y Blockbusters"

    mainstream = sorted(items, key=lambda x: x["vote_count"], reverse=True)[:8]
    underground = sorted(items, key=lambda x: x["vote_count"])[:8]

    return {
        "snob_index": snob_index,
        "nivel_rareza_titulo": titulo,
        "votos_promedio_catalogo": avg_votes,
        "mas_mainstream": mainstream,
        "mas_underground": underground
    }


def calcular_discrepancia(merged_df: pd.DataFrame, tmdb_cache: Dict[str, Any]) -> Dict[str, Any]:
    comparaciones = []
    diffs = []

    for _, row in merged_df.dropna(subset=["Rating"]).iterrows():
        meta = tmdb_cache.get(f"{row['Name']} ({row['Year']})")
        if not meta or not meta.get("tmdb_rating"):
            continue
        tmdb_10 = float(meta["tmdb_rating"])
        if tmdb_10 <= 0:
            continue
        tu_5 = float(row["Rating"])
        tu_10 = tu_5 * 2.0
        diff = round(tu_10 - tmdb_10, 2)
        diffs.append(diff)
        comparaciones.append({
            "nombre": str(row["Name"]),
            "anio": int(row["Year"]),
            "tu_rating_5": tu_5,
            "tu_rating_10": tu_10,
            "tmdb_rating_10": tmdb_10,
            "diferencia": diff
        })

    avg_diff = round(float(np.mean(diffs)), 2) if diffs else 0.0
    if avg_diff > 0.4:
        tendencia = f"Sos +{avg_diff} pts más generoso que el promedio mundial de TMDB"
    elif avg_diff < -0.4:
        tendencia = f"Sos {avg_diff} pts más exigente que el consenso mundial de TMDB"
    else:
        tendencia = "Tu criterio está casi alineado con el promedio global de TMDB"

    placeres = sorted([c for c in comparaciones if c["diferencia"] > 1.0], key=lambda x: x["diferencia"], reverse=True)[:8]
    implacable = sorted([c for c in comparaciones if c["diferencia"] < -1.0], key=lambda x: x["diferencia"])[:8]

    return {
        "indice_discrepancia_promedio": avg_diff,
        "tendencia_vs_mundo": tendencia,
        "placeres_culpables": placeres,
        "costado_implacable": implacable
    }


def calcular_watchlist(
    watchlist_df: pd.DataFrame,
    mesa: Dict[str, Any],
    generos_stats: Dict[str, Any],
    tmdb_cache: Dict[str, Any]
) -> Dict[str, Any]:
    if not _tiene_columnas(watchlist_df, "Name", "Year"):
        return {
            "total": 0, "decada_mas_pendiente": "-", "por_decada": {},
            "mas_antiguas": [], "mas_recientes": [],
            "recomendaciones_prioritarias": [], "catalogo_ruleta": []
        }

    df = _limpiar_nombre_anio(watchlist_df)
    df["decada"] = ((df["Year"] // 10) * 10).astype(str) + "s"

    dec_counts = df["decada"].value_counts().sort_index()
    por_decada = {str(k): int(v) for k, v in dec_counts.items()}
    dec_top = str(df["decada"].value_counts().idxmax()) if not df.empty else "-"

    antiguas = df.sort_values("Year", ascending=True).head(5)
    recientes = df.sort_values("Year", ascending=False).head(5)

    top_dirs = {d["nombre"] for d in mesa.get("directores_calidad", []) + mesa.get("directores_volumen", [])}
    top_acts = {a["nombre"] for a in mesa.get("actores_calidad", []) + mesa.get("actores_volumen", [])}
    top_gens = {g["genero"] for g in generos_stats.get("radar_top", [])[:3]}

    catalogo = []
    for _, r in df.iterrows():
        key = f"{r['Name']} ({r['Year']})"
        meta = tmdb_cache.get(key, {})
        dirs = [d["nombre"] for d in meta.get("directors", [])]
        acts = [a["nombre"] for a in meta.get("actors", [])]
        gens = meta.get("genres", [])

        score = 0
        motivos = []
        match_d = [d for d in dirs if d in top_dirs]
        match_a = [a for a in acts if a in top_acts]
        match_g = [g for g in gens if g in top_gens]

        if match_d:
            score += 50
            motivos.append(f"Dirigida por {match_d[0]} (de tu Mesa Chica)")
        if match_a:
            score += 30
            motivos.append(f"Actúa {match_a[0]} (de tu Mesa Chica)")
        if match_g:
            score += 10
            motivos.append(f"Género afín ({', '.join(match_g[:2])})")

        if not motivos:
            motivos.append("Clásico pendiente en tu lista")

        catalogo.append({
            "nombre": str(r["Name"]),
            "anio": int(r["Year"]),
            "decada": str(r["decada"]),
            "director": ", ".join(dirs) if dirs else "Desconocido",
            "generos": gens if gens else ["Sin clasificar"],
            "motivo": " + ".join(motivos),
            "prioridad_score": score
        })

    prioritarias = sorted(catalogo, key=lambda x: (x["prioridad_score"], x["anio"]), reverse=True)[:10]

    return {
        "total": len(watchlist_df),
        "decada_mas_pendiente": dec_top,
        "por_decada": por_decada,
        "mas_antiguas": [{"nombre": str(r["Name"]), "anio": int(r["Year"])} for _, r in antiguas.iterrows()],
        "mas_recientes": [{"nombre": str(r["Name"]), "anio": int(r["Year"])} for _, r in recientes.iterrows()],
        "recomendaciones_prioritarias": prioritarias,
        "catalogo_ruleta": catalogo
    }


def calcular_gabinete_sesgos(
    merged_df: pd.DataFrame,
    diary_df: pd.DataFrame,
    ratings_df: pd.DataFrame,
    tmdb_cache: Dict[str, Any],
) -> Dict[str, Any]:
    # 1) Fin de semana (Vie-Dom) vs. Semana (Lun-Jue)
    df_src = pd.DataFrame()
    fuente = "Sin fechas con calificación"

    if _tiene_columnas(diary_df, "Watched Date", "Rating"):
        tmp = diary_df[["Watched Date", "Rating"]].copy()
        tmp["_fecha"] = pd.to_datetime(tmp["Watched Date"], errors="coerce")
        tmp["_rat"] = pd.to_numeric(tmp["Rating"], errors="coerce")
        tmp = tmp.dropna(subset=["_fecha", "_rat"])
        if len(tmp) >= 15:
            df_src = tmp
            fuente = "Diario (Watched Date)"

    if df_src.empty and _tiene_columnas(ratings_df, "Date", "Rating"):
        tmp = ratings_df[["Date", "Rating"]].copy()
        tmp["_fecha"] = pd.to_datetime(tmp["Date"], errors="coerce")
        tmp["_rat"] = pd.to_numeric(tmp["Rating"], errors="coerce")
        tmp = tmp.dropna(subset=["_fecha", "_rat"])
        if not tmp.empty:
            df_src = tmp
            fuente = "Historial de Ratings (Date)"

    if not df_src.empty:
        dow = df_src["_fecha"].dt.day_of_week  # 0=Lun .. 6=Dom
        sem_rats = df_src.loc[dow < 4, "_rat"]
        fin_rats = df_src.loc[dow >= 4, "_rat"]
        cant_sem = int(len(sem_rats))
        cant_fin = int(len(fin_rats))
        prom_sem = round(float(sem_rats.mean()), 2) if cant_sem > 0 else 0.0
        prom_fin = round(float(fin_rats.mean()), 2) if cant_fin > 0 else 0.0
        disponible = cant_sem > 0 and cant_fin > 0
        diff = round(prom_fin - prom_sem, 2) if disponible else 0.0

        if not disponible:
            veredicto_dia = "Faltan calificaciones tanto en semana como en fin de semana para comparar."
        elif diff >= 0.15:
            veredicto_dia = f"Sos +{diff:.2f}★ más generoso los fines de semana (Vie–Dom) que de lunes a jueves."
        elif diff <= -0.15:
            veredicto_dia = f"Sos {abs(diff):.2f}★ más exigente los fines de semana (Vie–Dom) que de lunes a jueves."
        else:
            veredicto_dia = "Tu vara crítica es prácticamente idéntica toda la semana."
    else:
        disponible = False
        prom_sem, cant_sem, prom_fin, cant_fin, diff = 0.0, 0, 0.0, 0, 0.0
        veredicto_dia = "No hay suficientes calificaciones con fecha para medir este sesgo."

    # 2) Nota promedio según tramos de duración
    tramos = {
        "< 90 min (Cortas)": [],
        "90-120 min (Estándar)": [],
        "120-150 min (Largas)": [],
        "+150 min (Épicas)": [],
    }
    if not merged_df.empty and tmdb_cache:
        for _, row in merged_df.dropna(subset=["Rating"]).iterrows():
            meta = tmdb_cache.get(f"{row['Name']} ({row['Year']})")
            rt = int(meta.get("runtime") or 0) if meta else 0
            if rt <= 0:
                continue
            rat = float(row["Rating"])
            if rt < 90:
                tramos["< 90 min (Cortas)"].append(rat)
            elif rt <= 120:
                tramos["90-120 min (Estándar)"].append(rat)
            elif rt <= 150:
                tramos["120-150 min (Largas)"].append(rat)
            else:
                tramos["+150 min (Épicas)"].append(rat)

    sesgo_duracion = [
        {
            "tramo": tramo,
            "cantidad": len(rats),
            "promedio_rating": round(float(np.mean(rats)), 2) if rats else 0.0,
        }
        for tramo, rats in tramos.items()
    ]
    con_datos = [x for x in sesgo_duracion if x["cantidad"] >= 3] or [x for x in sesgo_duracion if x["cantidad"] > 0]
    if con_datos:
        mejor_tramo = max(con_datos, key=lambda x: x["promedio_rating"])
        peor_tramo = min(con_datos, key=lambda x: x["promedio_rating"])
        if mejor_tramo["tramo"] == peor_tramo["tramo"]:
            veredicto_dur = f"Tu tramo principal es {mejor_tramo['tramo']} ({mejor_tramo['promedio_rating']}★)."
        else:
            veredicto_dur = (
                f"Puntuás mejor las películas de {mejor_tramo['tramo']} ({mejor_tramo['promedio_rating']}★) "
                f"y sos más duro con las de {peor_tramo['tramo']} ({peor_tramo['promedio_rating']}★)."
            )
    else:
        veredicto_dur = "Sin suficientes películas calificadas con duración en TMDB."

    return {
        "sesgo_fin_de_semana": {
            "disponible": disponible,
            "fuente_datos": fuente,
            "promedio_semana": prom_sem,
            "cantidad_semana": cant_sem,
            "promedio_finde": prom_fin,
            "cantidad_finde": cant_fin,
            "diferencia_finde_vs_semana": diff,
            "veredicto": veredicto_dia,
        },
        "sesgo_duracion": sesgo_duracion,
        "veredicto_duracion": veredicto_dur,
    }


def calcular_historial_visto(
    watched_df: pd.DataFrame,
    merged_df: pd.DataFrame,
    tmdb_cache: Dict[str, Any],
    mesa: Dict[str, Any],
    generos: Dict[str, Any],
) -> Dict[str, Any]:
    tmdb_ids = set()
    titulos_anio = set()

    fuente_df = merged_df if not merged_df.empty else watched_df
    if _tiene_columnas(fuente_df, "Name", "Year"):
        df_clean = _limpiar_nombre_anio(fuente_df)
        for _, row in df_clean.iterrows():
            key = f"{row['Name']} ({int(row['Year'])})"
            titulos_anio.add(key)
            meta = tmdb_cache.get(key)
            if meta and meta.get("tmdb_id"):
                tmdb_ids.add(int(meta["tmdb_id"]))

    dir_ids = []
    seen_dirs = set()
    for d in mesa.get("directores_calidad", []) + mesa.get("directores_volumen", []):
        tid = d.get("tmdb_id")
        if tid and tid not in seen_dirs:
            seen_dirs.add(tid)
            dir_ids.append(int(tid))

    gen_favs = [g["genero"] for g in generos.get("radar_top", [])[:3]]

    return {
        "tmdb_ids": sorted(tmdb_ids),
        "titulos_anio": sorted(titulos_anio),
        "directores_favoritos_ids": dir_ids,
        "generos_favoritos": gen_favs,
    }


def build_full_analysis(dfs: Dict[str, pd.DataFrame], tmdb_cache: Dict[str, Any] = None) -> Dict[str, Any]:
    watched_df = dfs.get("watched", pd.DataFrame())
    ratings_df = dfs.get("ratings", pd.DataFrame())
    diary_df = dfs.get("diary", pd.DataFrame())
    watchlist_df = dfs.get("watchlist", pd.DataFrame())
    tmdb_cache = tmdb_cache or {}

    resumen = calcular_resumen(watched_df, ratings_df, watchlist_df)
    merged_df = _merge_watched_ratings(watched_df, ratings_df)
    mejores_anios, mas_vistos_anios = calcular_anios_estreno(watched_df, ratings_df)
    obras_maestras, peores = obtener_extremos_ratings(ratings_df)

    actividad = calcular_actividad(diary_df, watched_df)
    mesa = calcular_mesa_chica(merged_df, tmdb_cache, global_avg=resumen["promedio_general"], min_dir=4, min_act=5)
    pasaporte = calcular_pasaporte(merged_df, tmdb_cache)
    generos = calcular_generos(merged_df, tmdb_cache)
    screen_time = calcular_screen_time(merged_df, diary_df, tmdb_cache)
    discrepancia = calcular_discrepancia(merged_df, tmdb_cache)
    watchlist_analisis = calcular_watchlist(watchlist_df, mesa, generos, tmdb_cache)

    hitos = calcular_linea_tiempo_epica(merged_df, tmdb_cache)
    trofeos = calcular_trofeos_badges(merged_df, tmdb_cache, pasaporte, actividad, screen_time)
    pace_velocity = calcular_pace_velocity(watched_df, diary_df)
    rewatch_stats = calcular_rewatch_stats(diary_df, tmdb_cache)
    obscurity_stats = calcular_obscurity_stats(merged_df, tmdb_cache)
    gabinete_sesgos = calcular_gabinete_sesgos(merged_df, diary_df, ratings_df, tmdb_cache)
    historial_visto = calcular_historial_visto(watched_df, merged_df, tmdb_cache, mesa, generos)

    return {
        "resumen": resumen,
        "distribucion_ratings": calcular_distribucion_ratings(ratings_df),
        "analisis_decadas": calcular_analisis_decadas(watched_df, ratings_df),
        "mejores_anios_estreno": mejores_anios,
        "mas_vistos_anios_estreno": mas_vistos_anios,
        "hitos_historial": hitos,
        "trofeos_badges": trofeos,
        "pace_velocity": pace_velocity,
        "rewatch_stats": rewatch_stats,
        "obscurity_stats": obscurity_stats,
        "actividad": actividad,
        "watchlist_analisis": watchlist_analisis,
        "obras_maestras": obras_maestras,
        "peor_calificadas": peores,
        "mesa_chica": mesa,
        "pasaporte": pasaporte,
        "generos": generos,
        "screen_time": screen_time,
        "discrepancia": discrepancia,
        "gabinete_sesgos": gabinete_sesgos,
        "historial_visto": historial_visto,
    }
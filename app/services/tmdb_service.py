import os
import re
import asyncio
import datetime
import unicodedata
import httpx
import pandas as pd
from dotenv import load_dotenv
from typing import Dict, Any, List, Optional, Set, Tuple
from app.db.database import SessionLocal, init_db
from app.db.models import MovieCache

load_dotenv()
init_db()

TMDB_API_KEY = os.getenv("TMDB_API_KEY", "").strip()
TMDB_API_BASE = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w185"
TMDB_POSTER_BASE = "https://image.tmdb.org/t/p/w342"

TMDB_LINK_REGEX = re.compile(r"themoviedb\.org/(movie|tv)/(\d+)")

# Diferencia máxima entre el año de Letterboxd y el de TMDB para aceptar un resultado de búsqueda
YEAR_TOLERANCE = 1
# Días que se recuerda que una película no se encontró antes de volver a buscarla
NOT_FOUND_TTL_DAYS = 30

USER_AGENT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

LANG_TO_COUNTRY_FALLBACK = {
    "ko": {"iso_2": "KR", "name": "South Korea"},
    "ja": {"iso_2": "JP", "name": "Japan"},
    "fr": {"iso_2": "FR", "name": "France"},
    "it": {"iso_2": "IT", "name": "Italy"},
    "es": {"iso_2": "ES", "name": "Spain"},
    "de": {"iso_2": "DE", "name": "Germany"},
    "pt": {"iso_2": "BR", "name": "Brazil"},
    "ru": {"iso_2": "RU", "name": "Russia"},
    "zh": {"iso_2": "CN", "name": "China"},
    "cn": {"iso_2": "HK", "name": "Hong Kong"},
    "sv": {"iso_2": "SE", "name": "Sweden"},
    "da": {"iso_2": "DK", "name": "Denmark"},
    "pl": {"iso_2": "PL", "name": "Poland"},
    "fa": {"iso_2": "IR", "name": "Iran"},
    "hi": {"iso_2": "IN", "name": "India"},
}

# Resultado de _fetch_single_movie
STATUS_OK = "ok"                # encontrada: se guarda en caché
STATUS_NOT_FOUND = "not_found"  # TMDB respondió bien pero no hay coincidencia válida: caché negativa
STATUS_ERROR = "error"          # fallo de red / rate limit / 5xx: NO se cachea, se reintenta la próxima vez


class TMDBTransientError(Exception):
    """Error temporal de TMDB (timeout, 429, 5xx). No significa que la película no exista."""


def _utcnow() -> datetime.datetime:
    # SQLite guarda DateTime sin zona horaria: usamos UTC "naive"
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


def _api_key_configurada() -> bool:
    return bool(TMDB_API_KEY) and TMDB_API_KEY != "tu_api_key_aqui"


def load_db_cache() -> Tuple[Dict[str, Dict[str, Any]], Set[str]]:
    """
    Devuelve (cache, no_encontradas_recientes):
    - cache: películas encontradas en TMDB, indexadas por "Nombre (Año)".
    - no_encontradas_recientes: claves buscadas sin éxito dentro del TTL, para no volver a pedirlas.
    """
    db = SessionLocal()
    try:
        limite_ttl = _utcnow() - datetime.timedelta(days=NOT_FOUND_TTL_DAYS)
        cache: Dict[str, Dict[str, Any]] = {}
        no_encontradas: Set[str] = set()
        for r in db.query(MovieCache).all():
            if r.tmdb_id is None:
                if r.fetched_at is not None and r.fetched_at >= limite_ttl:
                    no_encontradas.add(r.cache_key)
                continue
            cache[r.cache_key] = {
                "tmdb_id": r.tmdb_id,
                "runtime": r.runtime or 0,
                "tmdb_rating": r.tmdb_rating or 0.0,
                "vote_count": r.vote_count or 0,
                "popularity": r.popularity or 0.0,
                "poster_url": r.poster_url,
                "original_language": r.original_language or "en",
                "genres": r.genres or [],
                "countries": r.countries or [],
                "directors": r.directors or [],
                "actors": r.actors or [],
                "media_type": r.media_type,
                "release_year": r.release_year,
            }
        return cache, no_encontradas
    finally:
        db.close()


def save_movies_to_db(new_records: List[Dict[str, Any]]) -> None:
    if not new_records:
        return
    db = SessionLocal()
    try:
        ahora = _utcnow()
        for rec in new_records:
            obj = MovieCache(
                cache_key=rec["cache_key"],
                tmdb_id=rec.get("tmdb_id"),
                title=rec["title"],
                year=rec["year"],
                runtime=rec.get("runtime", 0),
                tmdb_rating=rec.get("tmdb_rating", 0.0),
                vote_count=rec.get("vote_count", 0),
                popularity=rec.get("popularity", 0.0),
                poster_url=rec.get("poster_url"),
                original_language=rec.get("original_language", "en"),
                genres=rec.get("genres", []),
                countries=rec.get("countries", []),
                directors=rec.get("directors", []),
                actors=rec.get("actors", []),
                media_type=rec.get("media_type"),
                release_year=rec.get("release_year"),
                fetched_at=ahora,
            )
            db.merge(obj)
        db.commit()
    finally:
        db.close()


async def _tmdb_get(client: httpx.AsyncClient, path: str, **params) -> Optional[Dict[str, Any]]:
    """GET a TMDB. Devuelve None si es 404; lanza TMDBTransientError ante cualquier otro error."""
    try:
        resp = await client.get(f"{TMDB_API_BASE}{path}", params={"api_key": TMDB_API_KEY, **params})
    except httpx.HTTPError as e:
        raise TMDBTransientError(f"{path}: {type(e).__name__}") from e
    if resp.status_code == 404:
        return None
    if resp.status_code != 200:
        raise TMDBTransientError(f"{path}: HTTP {resp.status_code}")
    return resp.json()


async def _resolve_tmdb_from_letterboxd_uri(
    client: httpx.AsyncClient,
    lb_uri: str
) -> Optional[Tuple[str, int]]:
    if not lb_uri or not str(lb_uri).startswith("http"):
        return None
    try:
        resp = await client.get(str(lb_uri), headers=USER_AGENT_HEADERS, follow_redirects=True)
        if resp.status_code == 200:
            match = TMDB_LINK_REGEX.search(resp.text)
            if match:
                return match.group(1), int(match.group(2))
    except Exception:
        pass
    return None


def _normalizar_titulo(texto: str) -> str:
    """Minúsculas, sin acentos ni puntuación: 'Amélie!' -> 'amelie'."""
    sin_acentos = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", sin_acentos.lower()).strip()


def _anio_de_fecha(fecha: Optional[str]) -> Optional[int]:
    try:
        return int(str(fecha)[:4])
    except (TypeError, ValueError):
        return None


def _elegir_mejor_resultado(
    results: List[Dict[str, Any]],
    name: str,
    year: int,
    title_keys: Tuple[str, ...],
    date_key: str,
) -> Optional[Dict[str, Any]]:
    """
    Elige el resultado de búsqueda más probable. Solo acepta candidatos cuyo año de estreno
    esté a ±YEAR_TOLERANCE del año de Letterboxd. Entre ellos prefiere: título exacto,
    año más cercano y luego más votos.
    """
    objetivo = _normalizar_titulo(name)
    mejor, mejor_score = None, None
    for r in results:
        anio = _anio_de_fecha(r.get(date_key))
        if anio is None or abs(anio - year) > YEAR_TOLERANCE:
            continue
        titulos = {_normalizar_titulo(r.get(k) or "") for k in title_keys}
        score = (objetivo in titulos, -abs(anio - year), int(r.get("vote_count") or 0))
        if mejor_score is None or score > mejor_score:
            mejor, mejor_score = r, score
    return mejor


async def _fallback_search_tmdb(
    client: httpx.AsyncClient,
    name: str,
    year: int
) -> Optional[Tuple[str, int]]:
    """
    Busca la película por título validando el año. Devuelve None si no hay coincidencia
    confiable (en lugar de quedarse con el primer resultado cualquiera).
    Lanza TMDBTransientError si TMDB falla, para no confundir un error con "no existe".
    """
    movie_title_keys = ("title", "original_title")

    # 1) Película con año exacto de estreno
    data = await _tmdb_get(client, "/search/movie", query=name, primary_release_year=year)
    elegido = _elegir_mejor_resultado((data or {}).get("results", []), name, year, movie_title_keys, "release_date")
    if elegido:
        return "movie", int(elegido["id"])

    # 2) Película sin filtro de año (cubre diferencias de ±1 por estrenos regionales), validando el año
    data = await _tmdb_get(client, "/search/movie", query=name)
    elegido = _elegir_mejor_resultado((data or {}).get("results", []), name, year, movie_title_keys, "release_date")
    if elegido:
        return "movie", int(elegido["id"])

    # 3) Serie / miniserie (Letterboxd incluye algunas), también validando el año de estreno
    data = await _tmdb_get(client, "/search/tv", query=name, first_air_date_year=year)
    elegido = _elegir_mejor_resultado((data or {}).get("results", []), name, year, ("name", "original_name"), "first_air_date")
    if elegido:
        return "tv", int(elegido["id"])

    return None


def _persona(c: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": c["id"],
        "nombre": c["name"],
        "foto_url": f"{TMDB_IMAGE_BASE}{c['profile_path']}" if c.get("profile_path") else None
    }


async def _fetch_single_movie(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    name: str,
    year: int,
    lb_uri: str = ""
) -> Tuple[str, Optional[Dict[str, Any]]]:
    """Devuelve (status, datos). datos es None salvo cuando status == STATUS_OK."""
    if not _api_key_configurada():
        return STATUS_ERROR, None

    async with sem:
        try:
            resolved = await _resolve_tmdb_from_letterboxd_uri(client, lb_uri)
            if not resolved:
                resolved = await _fallback_search_tmdb(client, name, year)
            if not resolved:
                return STATUS_NOT_FOUND, None

            media_type, item_id = resolved

            d = await _tmdb_get(
                client, f"/{media_type}/{item_id}",
                append_to_response="credits,aggregate_credits"
            )
            if d is None:
                return STATUS_NOT_FOUND, None

            credits = d.get("aggregate_credits") or d.get("credits") or {}
            directors = []

            if media_type == "tv":
                for c in d.get("created_by", []):
                    directors.append(_persona(c))

            for c in credits.get("crew", []):
                job_val = c.get("job") or ""
                jobs_list = [j.get("job") for j in c.get("jobs", [])] if isinstance(c.get("jobs"), list) else []
                es_director = (
                    job_val in ["Director", "Co-Director", "Series Director"]
                    or any(j in ["Director", "Co-Director", "Series Director"] for j in jobs_list)
                )
                if es_director and not any(x["id"] == c["id"] for x in directors):
                    directors.append(_persona(c))

            actors = []
            for c in credits.get("cast", [])[:30]:
                if not any(x["id"] == c["id"] for x in actors):
                    actors.append(_persona(c))

            countries = [
                {"iso_2": c.get("iso_3166_1"), "name": c.get("name")}
                for c in d.get("production_countries", [])
                if c.get("iso_3166_1")
            ]
            if not countries and d.get("origin_country"):
                for iso2 in d.get("origin_country", []):
                    countries.append({"iso_2": iso2, "name": iso2})

            orig_lang = d.get("original_language") or "en"
            if not countries and orig_lang in LANG_TO_COUNTRY_FALLBACK:
                countries.append(LANG_TO_COUNTRY_FALLBACK[orig_lang])

            if media_type == "movie":
                runtime = int(d.get("runtime") or 0)
                release_year = _anio_de_fecha(d.get("release_date"))
            else:
                ep_time = (d.get("episode_run_time") or [60])[0]
                eps = int(d.get("number_of_episodes") or 1)
                runtime = min(ep_time * eps, 600)
                release_year = _anio_de_fecha(d.get("first_air_date"))

            poster_path = d.get("poster_path")
            poster_url = f"{TMDB_POSTER_BASE}{poster_path}" if poster_path else None

            return STATUS_OK, {
                "tmdb_id": item_id,
                "runtime": runtime,
                "tmdb_rating": round(float(d.get("vote_average") or 0.0), 2),
                "vote_count": int(d.get("vote_count") or 0),
                "popularity": round(float(d.get("popularity") or 0.0), 2),
                "poster_url": poster_url,
                "original_language": orig_lang,
                "genres": [g["name"] for g in d.get("genres", [])],
                "countries": countries,
                "directors": directors,
                "actors": actors,
                "media_type": media_type,
                "release_year": release_year,
            }
        except TMDBTransientError:
            return STATUS_ERROR, None
        except Exception:
            # Respuesta inesperada: no la cacheamos como "no encontrada" para reintentar luego
            return STATUS_ERROR, None


async def enrich_movies_metadata(movies_df: pd.DataFrame, max_new_fetches: int = 1500) -> Dict[str, Any]:
    cache, no_encontradas = await asyncio.to_thread(load_db_cache)
    if not _api_key_configurada():
        return cache

    if movies_df.empty or not {"Name", "Year"}.issubset(movies_df.columns):
        return cache

    df_clean = movies_df.copy()
    df_clean["Year"] = pd.to_numeric(df_clean["Year"], errors="coerce")
    df_clean = df_clean.dropna(subset=["Name", "Year"])
    df_clean["Year"] = df_clean["Year"].astype(int)

    uri_col = "Letterboxd URI" if "Letterboxd URI" in df_clean.columns else ("URI" if "URI" in df_clean.columns else None)

    to_fetch = []
    for _, row in df_clean.iterrows():
        key = f"{row['Name']} ({row['Year']})"
        if key not in cache and key not in no_encontradas:
            lb_uri = str(row[uri_col]) if (uri_col and pd.notna(row[uri_col])) else ""
            to_fetch.append((key, str(row["Name"]), int(row["Year"]), lb_uri))

    to_fetch = to_fetch[:max_new_fetches]

    if to_fetch:
        sem = asyncio.Semaphore(8)
        async with httpx.AsyncClient(timeout=25.0) as client:
            batch_size = 40
            for i in range(0, len(to_fetch), batch_size):
                batch = to_fetch[i:i + batch_size]
                tasks = [
                    _fetch_single_movie(client, sem, name, year, lb_uri)
                    for _, name, year, lb_uri in batch
                ]
                results = await asyncio.gather(*tasks)

                to_save = []
                for (key, name, year, _), (status, res) in zip(batch, results):
                    if status == STATUS_OK:
                        cache[key] = res
                        to_save.append({"cache_key": key, "title": name, "year": year, **res})
                    elif status == STATUS_NOT_FOUND:
                        # Caché negativa: se recuerda durante NOT_FOUND_TTL_DAYS
                        to_save.append({"cache_key": key, "title": name, "year": year, "tmdb_id": None})
                    # STATUS_ERROR: no se guarda nada, se reintenta en el próximo upload

                await asyncio.to_thread(save_movies_to_db, to_save)

    return cache


MOOD_GENRES_MAP = {
    "Tensión y Misterio": "53|9648",           # Thriller | Mystery
    "Viaje Surrealista / Autor": "14|878|9648", # Fantasy | Sci-Fi | Mystery
    "Épica e Historia": "36|10752|12",         # History | War | Adventure
    "Adrenalina y Acción": "28|80|53",         # Action | Crime | Thriller
    "Drama Humano": "18",                      # Drama
    "Risas y Desconexión": "35",               # Comedy
}


def _build_discover_params(
    mood: str,
    duracion: str,
    epoca: str,
    rareza: str,
    directores_favoritos_ids: List[int],
    usar_directores: bool = True,
) -> Dict[str, Any]:
    params: Dict[str, Any] = {
        "include_adult": "false",
        "include_video": "false",
        "language": "es-ES",
        "sort_by": "vote_average.desc",
    }

    genres = MOOD_GENRES_MAP.get(mood)
    if genres:
        params["with_genres"] = genres

    # Duración
    if "Corta" in duracion:
        params["with_runtime.gte"] = 60
        params["with_runtime.lte"] = 100
    elif "Estándar" in duracion:
        params["with_runtime.gte"] = 100
        params["with_runtime.lte"] = 130
    elif "Épica" in duracion:
        params["with_runtime.gte"] = 130

    # Época
    if "Pre-1970" in epoca:
        params["primary_release_date.lte"] = "1969-12-31"
    elif "70s-90s" in epoca:
        params["primary_release_date.gte"] = "1970-01-01"
        params["primary_release_date.lte"] = "1999-12-31"
    elif "Siglo XXI" in epoca:
        params["primary_release_date.gte"] = "2000-01-01"

    # Rareza
    if "Culto" in rareza:
        params["vote_count.gte"] = 50
        params["vote_count.lte"] = 1500
        params["vote_average.gte"] = 6.8
    elif "directores" in rareza.lower() and usar_directores and directores_favoritos_ids:
        params["with_crew"] = "|".join(str(did) for did in directores_favoritos_ids[:10])
        params["vote_count.gte"] = 30
        params["vote_average.gte"] = 6.5
    else:
        # Consagrada / Aclamada (o fallback si no hay directores favoritos)
        params["vote_count.gte"] = 1200
        params["vote_average.gte"] = 7.2

    return params


def _es_vista(
    item: Dict[str, Any],
    vistos_ids: Set[int],
    vistos_titulos_norm: Set[str],
) -> bool:
    tid = item.get("id")
    if tid is not None and int(tid) in vistos_ids:
        return True
    anio = _anio_de_fecha(item.get("release_date"))
    if anio is None:
        return False
    for key in ("title", "original_title"):
        t = item.get(key)
        if t and _normalizar_titulo(f"{t} ({anio})") in vistos_titulos_norm:
            return True
    return False


async def _enrich_recommendation(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    item: Dict[str, Any],
    mood: str,
    rareza: str,
    dir_fav_ids: Set[int],
) -> Dict[str, Any]:
    tid = int(item["id"])
    anio = _anio_de_fecha(item.get("release_date")) or 0
    titulo = item.get("title") or item.get("original_title") or "Sin título"
    sinopsis = (item.get("overview") or "").strip()
    poster_path = item.get("poster_path")
    duracion_min = None
    director = "Desconocido"
    director_fav_match = None
    generos: List[str] = []

    async with sem:
        try:
            det = await _tmdb_get(client, f"/movie/{tid}", append_to_response="credits", language="es-ES")
            if det:
                duracion_min = int(det["runtime"]) if det.get("runtime") else None
                generos = [g["name"] for g in det.get("genres", [])]
                if det.get("overview"):
                    sinopsis = det["overview"].strip()
                if det.get("poster_path"):
                    poster_path = det["poster_path"]
                dirs = [
                    c for c in (det.get("credits") or {}).get("crew", [])
                    if c.get("job") in ("Director", "Co-Director")
                ]
                if dirs:
                    director = ", ".join(dict.fromkeys(c["name"] for c in dirs[:2]))
                    for c in dirs:
                        if c.get("id") in dir_fav_ids:
                            director_fav_match = c["name"]
                            break
            if not sinopsis:
                det_en = await _tmdb_get(client, f"/movie/{tid}", language="en-US")
                if det_en and det_en.get("overview"):
                    sinopsis = det_en["overview"].strip()
        except TMDBTransientError:
            pass

    if len(sinopsis) > 220:
        sinopsis = sinopsis[:217].rstrip() + "..."
    if not sinopsis:
        sinopsis = "Sin sinopsis disponible en TMDB."

    tmdb_rating = round(float(item.get("vote_average") or 0.0), 1)
    vote_count = int(item.get("vote_count") or 0)
    partes_motivo = []
    if director_fav_match:
        partes_motivo.append(f"Dirigida por tu favorito {director_fav_match}")
    partes_motivo.append(f"Mood '{mood}'")
    if duracion_min:
        partes_motivo.append(f"{duracion_min} min")
    if "Culto" in rareza:
        partes_motivo.append(f"Joya poco vista ({vote_count:,} votos)")
    else:
        partes_motivo.append(f"{tmdb_rating}/10 en TMDB")

    return {
        "tmdb_id": tid,
        "titulo": titulo,
        "anio": anio,
        "duracion_min": duracion_min,
        "tmdb_rating": tmdb_rating,
        "vote_count": vote_count,
        "sinopsis": sinopsis,
        "poster_url": f"{TMDB_POSTER_BASE}{poster_path}" if poster_path else None,
        "director": director,
        "generos": generos,
        "motivo": " • ".join(partes_motivo),
    }


async def discover_recommendations(
    mood: str,
    duracion: str,
    epoca: str,
    rareza: str,
    vistos_tmdb_ids: List[int],
    vistos_titulos_anio: List[str],
    directores_favoritos_ids: List[int],
    limite: int = 8,
) -> Dict[str, Any]:
    if not _api_key_configurada():
        raise ValueError("TMDB_API_KEY no está configurada en el archivo .env del backend.")

    limite = max(1, min(int(limite), 16))
    vistos_ids = {int(i) for i in vistos_tmdb_ids}
    vistos_titulos_norm = {_normalizar_titulo(t) for t in vistos_titulos_anio}
    dir_fav_set = {int(i) for i in directores_favoritos_ids}

    elegidas: List[Dict[str, Any]] = []
    elegidas_ids: Set[int] = set()
    descartadas_vistas = 0
    mensaje = ""

    async with httpx.AsyncClient(timeout=20.0) as client:
        async def _recolectar(params: Dict[str, Any], max_pages: int = 4):
            nonlocal descartadas_vistas
            for page in range(1, max_pages + 1):
                if len(elegidas) >= limite:
                    break
                data = await _tmdb_get(client, "/discover/movie", page=page, **params)
                results = (data or {}).get("results", [])
                if not results:
                    break
                for item in results:
                    tid = item.get("id")
                    if tid is None or int(tid) in elegidas_ids:
                        continue
                    if _es_vista(item, vistos_ids, vistos_titulos_norm):
                        descartadas_vistas += 1
                        continue
                    elegidas_ids.add(int(tid))
                    elegidas.append(item)
                    if len(elegidas) >= limite:
                        break
                if page >= int((data or {}).get("total_pages") or 1):
                    break

        params = _build_discover_params(mood, duracion, epoca, rareza, directores_favoritos_ids, usar_directores=True)
        await _recolectar(params, max_pages=4)

        # Fallback si eligió "directores favoritos" pero ya vio casi toda su filmografía con esos filtros
        if len(elegidas) < limite and "directores" in rareza.lower() and directores_favoritos_ids:
            params_fb = _build_discover_params(mood, duracion, epoca, rareza, [], usar_directores=False)
            await _recolectar(params_fb, max_pages=2)
            if not elegidas:
                mensaje = "Ya viste casi todas las coincidencias de tus directores favoritos con estos filtros."
            else:
                mensaje = "Completamos la grilla con obras aclamadas del mismo clima además de tus directores favoritos."

        # Fallback suave si la combinación de filtros fue muy estricta
        if not elegidas:
            params_suave = _build_discover_params(mood, "Cualquiera", epoca, "Consagrada / Aclamada", [], usar_directores=False)
            params_suave["vote_count.gte"] = 100
            params_suave["vote_average.gte"] = 6.5
            await _recolectar(params_suave, max_pages=2)
            if elegidas:
                mensaje = "Relajamos levemente la duración/rareza para encontrarte joyas que todavía no viste."

        sem = asyncio.Semaphore(6)
        recomendaciones = await asyncio.gather(*[
            _enrich_recommendation(client, sem, item, mood, rareza, dir_fav_set)
            for item in elegidas[:limite]
        ])

    return {
        "recomendaciones": list(recomendaciones),
        "total_descartadas_vistas": descartadas_vistas,
        "mensaje": mensaje,
    }

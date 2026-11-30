import asyncio
import datetime
import io
import os
import tempfile
import unittest
import zipfile

import httpx
import pandas as pd
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base
from app.db.models import MovieCache
from app.main import app
from app.services import tmdb_service as tmdb
from app.services.stats_calculator import (
    _iso2_to_iso3,
    build_full_analysis,
    calcular_gabinete_sesgos,
    calcular_linea_tiempo_epica,
    calcular_mesa_chica,
    calcular_pasaporte,
    calcular_rewatch_stats,
    obtener_extremos_ratings,
)


def _make_zip(files: dict) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, content in files.items():
            z.writestr(name, content)
    return buf.getvalue()


class TestStatsCalculator(unittest.TestCase):
    def test_paises_historicos_y_regiones(self):
        self.assertIsNone(_iso2_to_iso3("ZZ"))
        self.assertEqual(_iso2_to_iso3("XC"), "CZE")
        self.assertEqual(_iso2_to_iso3("YU"), "SRB")
        self.assertEqual(_iso2_to_iso3("DD"), "DEU")

        merged = pd.DataFrame({
            "Name": ["P1", "P2", "P3", "P4"],
            "Year": [1966, 2020, 2019, 2021],
            "Rating": [4.5, 4.0, 3.5, 4.0],
        })
        cache = {
            "P1 (1966)": {"countries": [{"iso_2": "XC", "name": "Czechoslovakia"}]},
            "P2 (2020)": {"countries": [{"iso_2": "VE", "name": "Venezuela"}]},
            "P3 (2019)": {"countries": [{"iso_2": "LB", "name": "Lebanon"}]},
            "P4 (2021)": {"countries": [{"iso_2": "ZZ", "name": "Desconocido"}]},
        }
        pas = calcular_pasaporte(merged, cache)
        por_iso = {p["iso_3"]: p["region"] for p in pas["paises"]}
        self.assertNotIn("USA", por_iso)
        self.assertEqual(por_iso["VEN"], "Latinoamérica")
        self.assertEqual(por_iso["LBN"], "Asia")
        self.assertEqual(por_iso["CZE"], "Europa")
        self.assertNotIn("Otros", pas["fronteras_inexploradas"])

    def test_orden_por_fecha_hitos_y_ratings(self):
        merged = pd.DataFrame({
            "Date": ["2024-05-10", "2020-01-01", None, "2022-03-15"],
            "Name": ["Reciente", "Primera", "SinFecha", "Media"],
            "Year": [2024, 1990, 2000, 2010],
            "Rating": [5.0, 4.0, 3.0, 5.0],
        })
        hitos = {h["hito"]: h for h in calcular_linea_tiempo_epica(merged, {})}
        self.assertEqual(hitos["Película #1"]["nombre"], "Primera")
        self.assertEqual(hitos["Primera 5.0★"]["nombre"], "Media")
        self.assertEqual(hitos["Última (#4)"]["fecha_registro"], "-")

        ratings = pd.DataFrame({
            "Date": ["2020-01-01", "2024-12-01", "2022-06-15"],
            "Name": ["Vieja", "MasNueva", "Intermedia"],
            "Year": [1980, 2024, 2015],
            "Rating": [5.0, 5.0, 5.0],
        })
        obras, _ = obtener_extremos_ratings(ratings)
        self.assertEqual([o["nombre"] for o in obras], ["MasNueva", "Intermedia", "Vieja"])

    def test_rewatches_csv_invertido(self):
        diary = pd.DataFrame({
            "Watched Date": ["2024-08-01", "2021-02-01"],
            "Name": ["Heat", "Heat"],
            "Year": [1995, 1995],
            "Rating": [5.0, 4.5],
            "Rewatch": ["Yes", ""],
        })
        rw = calcular_rewatch_stats(diary, {})
        self.assertEqual(rw["total_rewatches"], 1)
        self.assertEqual(rw["veces_vista_confort"], 2)

    def test_mesa_chica_separa_homonimos_por_id(self):
        merged = pd.DataFrame({
            "Name": ["Film A", "Film B"],
            "Year": [2000, 2001],
            "Rating": [5.0, 2.0],
        })
        cache = {
            "Film A (2000)": {"directors": [{"id": 101, "nombre": "Steve McQueen"}], "actors": []},
            "Film B (2001)": {"directors": [{"id": 202, "nombre": "Steve McQueen"}], "actors": []},
        }
        mesa = calcular_mesa_chica(merged, cache, global_avg=3.5, min_dir=1, min_act=1)
        self.assertEqual(len(mesa["directores_volumen"]), 2)
        self.assertEqual([d["vistas"] for d in mesa["directores_volumen"]], [1, 1])

    def test_build_full_analysis_sin_ratings_ni_watched(self):
        out = build_full_analysis({"watchlist": pd.DataFrame({"Name": ["Ran"], "Year": [1985]})}, {})
        self.assertEqual(out["resumen"]["peliculas_vistas"], 0)
        self.assertEqual(out["resumen"]["promedio_general"], 0.0)
        self.assertEqual(out["resumen"]["perfil_critico"], "Sin calificaciones")
        self.assertIn("gabinete_sesgos", out)
        self.assertIn("historial_visto", out)

    def test_duplas_fetiche_y_exclusion_autoactuacion(self):
        merged = pd.DataFrame({
            "Name": ["Blue Velvet", "Twin Peaks", "Dune"],
            "Year": [1986, 1992, 1984],
            "Rating": [5.0, 4.5, 3.5],
        })
        lynch = {"id": 5602, "nombre": "David Lynch"}
        kyle = {"id": 6677, "nombre": "Kyle MacLachlan"}
        cache = {
            "Blue Velvet (1986)": {"tmdb_id": 793, "directors": [lynch], "actors": [kyle]},
            "Twin Peaks (1992)": {"tmdb_id": 1923, "directors": [lynch], "actors": [kyle, lynch]},
            "Dune (1984)": {"tmdb_id": 841, "directors": [lynch], "actors": [kyle]},
        }
        mesa = calcular_mesa_chica(merged, cache, global_avg=4.0, min_dir=2, min_act=2)
        duplas = mesa["duplas_fetiche"]
        self.assertEqual(len(duplas), 1)
        self.assertEqual(duplas[0]["director"], "David Lynch")
        self.assertEqual(duplas[0]["actor"], "Kyle MacLachlan")
        self.assertEqual(duplas[0]["peliculas_juntos"], 3)
        self.assertAlmostEqual(duplas[0]["promedio_rating"], 4.33, places=2)

    def test_gabinete_sesgos_finde_y_duracion(self):
        # 2024-01-01 = Lunes, 2024-01-02 = Martes, 2024-01-05 = Viernes, 2024-01-06 = Sábado
        ratings = pd.DataFrame({
            "Date": ["2024-01-01", "2024-01-02", "2024-01-05", "2024-01-06"],
            "Name": ["Corta", "Estandar", "Larga", "Epica"],
            "Year": [2000, 2001, 2002, 2003],
            "Rating": [3.0, 3.0, 4.5, 4.5],
        })
        cache = {
            "Corta (2000)": {"runtime": 85},
            "Estandar (2001)": {"runtime": 110},
            "Larga (2002)": {"runtime": 140},
            "Epica (2003)": {"runtime": 180},
        }
        sesgos = calcular_gabinete_sesgos(ratings, pd.DataFrame(), ratings, cache)
        sf = sesgos["sesgo_fin_de_semana"]
        self.assertTrue(sf["disponible"])
        self.assertEqual(sf["promedio_semana"], 3.0)
        self.assertEqual(sf["promedio_finde"], 4.5)
        self.assertEqual(sf["diferencia_finde_vs_semana"], 1.5)
        self.assertIn("más generoso", sf["veredicto"])

        por_tramo = {x["tramo"]: x["promedio_rating"] for x in sesgos["sesgo_duracion"]}
        self.assertEqual(por_tramo["< 90 min (Cortas)"], 3.0)
        self.assertEqual(por_tramo["+150 min (Épicas)"], 4.5)


class TestUploadEndpoint(unittest.TestCase):
    def setUp(self):
        self._orig_key = tmdb.TMDB_API_KEY
        tmdb.TMDB_API_KEY = ""
        self.client = TestClient(app, raise_server_exceptions=False)

    def tearDown(self):
        tmdb.TMDB_API_KEY = self._orig_key

    def test_casos_borde_endpoint(self):
        watched = "Date,Name,Year,Letterboxd URI\n2024-01-01,Heat,1995,https://boxd.it/a\n"
        ratings_vacio = "Date,Name,Year,Letterboxd URI,Rating\n2024-01-01,Heat,1995,https://boxd.it/a,\n"
        ratings_sin_date = "Name,Year,Letterboxd URI,Rating\nHeat,1995,https://boxd.it/a,4.5\n"
        watchlist = "Date,Name,Year,Letterboxd URI\n2024-01-01,Ran,1985,https://boxd.it/r\n"

        casos = [
            (_make_zip({"watchlist.csv": watchlist}), 200),
            (_make_zip({"watched.csv": watched, "ratings.csv": ratings_vacio}), 200),
            (_make_zip({"watched.csv": watched, "ratings.csv": ratings_sin_date}), 200),
            (_make_zip({"watched.csv": "Name,Year\nHeat,1995\n"}), 200),
            (_make_zip({"otro.txt": "hola"}), 422),
            (b"no es un zip", 422),
        ]
        for payload, expected in casos:
            resp = self.client.post(
                "/api/analysis/upload-zip",
                files={"file": ("export.zip", payload, "application/zip")},
            )
            self.assertEqual(resp.status_code, expected)


class TestTMDBMatchingYCacheNegativa(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        db_path = os.path.join(self._tmpdir.name, "test_cache.db")
        self._engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=self._engine)
        self._orig_session = tmdb.SessionLocal
        self._orig_key = tmdb.TMDB_API_KEY
        tmdb.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self._engine)
        tmdb.TMDB_API_KEY = "fake"

    def tearDown(self):
        tmdb.SessionLocal = self._orig_session
        tmdb.TMDB_API_KEY = self._orig_key
        self._engine.dispose()
        self._tmpdir.cleanup()

    def test_elegir_mejor_resultado(self):
        res = [
            {"id": 1, "title": "Heat", "release_date": "1986-01-01", "vote_count": 50},
            {"id": 2, "title": "Heat Wave", "release_date": "1995-05-01", "vote_count": 900},
            {"id": 3, "title": "Heat", "release_date": "1995-12-15", "vote_count": 400},
        ]
        best = tmdb._elegir_mejor_resultado(res, "Heat", 1995, ("title", "original_title"), "release_date")
        self.assertEqual(best["id"], 3)
        self.assertIsNone(tmdb._elegir_mejor_resultado(res[:1], "Heat", 1995, ("title",), "release_date"))

        amelie = [{"id": 9, "title": "Amélie", "release_date": "2002-01-01"}]
        self.assertEqual(tmdb._elegir_mejor_resultado(amelie, "Amelie", 2001, ("title",), "release_date")["id"], 9)

    def test_cache_negativa_y_error_temporal(self):
        llamadas = []

        def make_handler(escenario):
            def handler(request: httpx.Request):
                llamadas.append(request.url.path)
                if escenario == "rate_limit":
                    return httpx.Response(429)
                if request.url.path == "/3/search/movie":
                    return httpx.Response(200, json={"results": [{"id": 77, "title": "Obscura", "release_date": "1960-01-01"}]})
                if request.url.path == "/3/search/tv":
                    return httpx.Response(200, json={"results": [{"id": 88, "name": "Obscura", "first_air_date": "2015-01-01"}]})
                return httpx.Response(404)
            return handler

        df = pd.DataFrame({"Name": ["Obscura"], "Year": [2003]})

        async def enrich_con(escenario):
            original = httpx.AsyncClient
            class Mocked(original):
                def __init__(self, *a, **kw):
                    kw["transport"] = httpx.MockTransport(make_handler(escenario))
                    super().__init__(*a, **kw)
            tmdb.httpx.AsyncClient = Mocked
            try:
                return await tmdb.enrich_movies_metadata(df)
            finally:
                tmdb.httpx.AsyncClient = original

        # 429 -> error temporal, no se cachea
        asyncio.run(enrich_con("rate_limit"))
        self.assertNotIn("Obscura (2003)", tmdb.load_db_cache()[1])

        # Sin coincidencia válida -> se guarda como caché negativa
        llamadas.clear()
        asyncio.run(enrich_con("homonimos"))
        cache, no_enc = tmdb.load_db_cache()
        self.assertIn("Obscura (2003)", no_enc)
        self.assertNotIn("Obscura (2003)", cache)
        self.assertNotIn("/3/tv/88", llamadas)

        # Segundo upload -> no vuelve a pegar a TMDB
        llamadas.clear()
        asyncio.run(enrich_con("homonimos"))
        self.assertEqual(llamadas, [])

        # Con TTL vencido -> vuelve a consultar
        db = tmdb.SessionLocal()
        row = db.get(MovieCache, "Obscura (2003)")
        row.fetched_at = datetime.datetime(2000, 1, 1)
        db.commit()
        db.close()

        llamadas.clear()
        asyncio.run(enrich_con("homonimos"))
        self.assertTrue(len(llamadas) > 0)

    def test_oraculo_excluye_peliculas_vistas_por_id_y_titulo(self):
        def handler(request: httpx.Request):
            if request.url.path == "/3/discover/movie":
                return httpx.Response(200, json={
                    "total_pages": 1,
                    "results": [
                        {"id": 10, "title": "Ya Vista Por ID", "release_date": "1995-01-01", "vote_average": 8.5, "vote_count": 5000},
                        {"id": 20, "title": "Amélie", "original_title": "Le Fabuleux Destin d'Amélie Poulain", "release_date": "2001-04-25", "vote_average": 8.0, "vote_count": 4000},
                        {"id": 30, "title": "Inédita", "release_date": "1999-05-01", "vote_average": 7.9, "vote_count": 2000, "overview": "Sinopsis test"},
                    ]
                })
            if request.url.path == "/3/movie/30":
                return httpx.Response(200, json={
                    "id": 30, "runtime": 115, "overview": "Gran película inédita.",
                    "poster_path": "/p30.jpg", "genres": [{"name": "Thriller"}],
                    "credits": {"crew": [{"id": 999, "name": "Director Genial", "job": "Director"}]},
                })
            return httpx.Response(404)

        original = httpx.AsyncClient
        class Mocked(original):
            def __init__(self, *a, **kw):
                kw["transport"] = httpx.MockTransport(handler)
                super().__init__(*a, **kw)

        tmdb.httpx.AsyncClient = Mocked
        try:
            res = asyncio.run(tmdb.discover_recommendations(
                mood="Tensión y Misterio",
                duracion="Estándar (100-130 min)",
                epoca="Videoclub (70s-90s)",
                rareza="Consagrada / Aclamada",
                vistos_tmdb_ids=[10],
                vistos_titulos_anio=["Amelie (2001)"],
                directores_favoritos_ids=[999],
                limite=4,
            ))
        finally:
            tmdb.httpx.AsyncClient = original

        self.assertEqual(res["total_descartadas_vistas"], 2)
        self.assertEqual(len(res["recomendaciones"]), 1)
        rec = res["recomendaciones"][0]
        self.assertEqual(rec["tmdb_id"], 30)
        self.assertEqual(rec["duracion_min"], 115)
        self.assertEqual(rec["director"], "Director Genial")
        self.assertIn("Director Genial", rec["motivo"])


if __name__ == "__main__":
    unittest.main()

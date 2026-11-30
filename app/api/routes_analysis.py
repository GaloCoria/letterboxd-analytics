import zipfile
import pandas as pd
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.concurrency import run_in_threadpool
from app.schemas.analysis_schema import AnalysisResponse, RecommendRequest, RecommendResponse
from app.services.zip_extractor import extract_csvs_from_zip
from app.services.stats_calculator import build_full_analysis
from app.services.tmdb_service import enrich_movies_metadata, discover_recommendations, TMDBTransientError

router = APIRouter(prefix="/api/analysis", tags=["Analysis"])

@router.post("/upload-zip", response_model=AnalysisResponse)
async def analyze_letterboxd_zip(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Por favor subí un archivo con extensión .zip")

    try:
        zip_bytes = await file.read()
        dfs = await run_in_threadpool(extract_csvs_from_zip, zip_bytes)

        ratings_df = dfs.get("ratings", pd.DataFrame())
        watched_df = dfs.get("watched", pd.DataFrame())
        watchlist_df = dfs.get("watchlist", pd.DataFrame())

        if watched_df.empty and ratings_df.empty and watchlist_df.empty:
            raise ValueError(
                "El ZIP no contiene datos de Letterboxd (watched.csv, ratings.csv o watchlist.csv). "
                "Verificá que sea el export oficial."
            )

        # Unimos todo conservando Name, Year y Letterboxd URI
        combined = pd.concat([
            watched_df,
            ratings_df,
            watchlist_df
        ], ignore_index=True)
        if {"Name", "Year"}.issubset(combined.columns):
            combined = combined.drop_duplicates(subset=["Name", "Year"])

        tmdb_cache = await enrich_movies_metadata(combined, max_new_fetches=1500)
        resultados = await run_in_threadpool(build_full_analysis, dfs, tmdb_cache)
        return resultados
    except zipfile.BadZipFile:
        raise HTTPException(status_code=422, detail="El archivo no es un .zip válido o está dañado.")
    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno procesando los datos: {str(e)}")


@router.post("/recommend", response_model=RecommendResponse)
async def recommend_movies(req: RecommendRequest):
    try:
        return await discover_recommendations(
            mood=req.mood,
            duracion=req.duracion,
            epoca=req.epoca,
            rareza=req.rareza,
            vistos_tmdb_ids=req.vistos_tmdb_ids,
            vistos_titulos_anio=req.vistos_titulos_anio,
            directores_favoritos_ids=req.directores_favoritos_ids,
            limite=req.limite,
        )
    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except TMDBTransientError as te:
        raise HTTPException(status_code=502, detail=f"TMDB no respondió correctamente: {te}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generando recomendaciones: {str(e)}")
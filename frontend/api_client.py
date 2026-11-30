import os
import requests
from typing import Dict, Any

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000/api/analysis")

def upload_and_analyze_zip(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    """
    Envía el archivo .zip en memoria al endpoint de FastAPI
    y devuelve el JSON con las estadísticas calculadas.
    """
    url = f"{API_BASE_URL}/upload-zip"
    files = {
        "file": (filename, file_bytes, "application/zip")
    }
    
    try:
        response = requests.post(url, files=files, timeout=300)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        raise RuntimeError("No se pudo conectar con el backend. ¿Está corriendo Uvicorn en el puerto 8000?")
    except requests.exceptions.HTTPError as e:
        # Extraemos el mensaje de error detallado que manda FastAPI (HTTPException)
        try:
            detail = e.response.json().get("detail", str(e))
        except Exception:
            detail = str(e)
        raise ValueError(f"Error del servidor: {detail}")


def get_oracle_recommendations(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Consulta el endpoint de recomendaciones de TMDB excluyendo películas ya vistas."""
    url = f"{API_BASE_URL}/recommend"
    try:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        raise RuntimeError("No se pudo conectar con el backend. ¿Está corriendo Uvicorn en el puerto 8000?")
    except requests.exceptions.HTTPError as e:
        try:
            detail = e.response.json().get("detail", str(e))
        except Exception:
            detail = str(e)
        raise ValueError(f"Error del servidor: {detail}")
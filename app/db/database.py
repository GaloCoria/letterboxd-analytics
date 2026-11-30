import os
from pathlib import Path
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()


Path("data").mkdir(parents=True, exist_ok=True)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/letterboxd_cache.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def init_db():
    from app.db.models import MovieCache
    Base.metadata.create_all(bind=engine)
    _migrar_columnas_nuevas()


# Columnas agregadas después de crear la tabla original. create_all() no altera
# tablas existentes, así que las agregamos a mano si faltan.
_COLUMNAS_NUEVAS = {
    "media_type": "VARCHAR",
    "release_year": "INTEGER",
    "fetched_at": "DATETIME",
}


def _migrar_columnas_nuevas():
    existentes = {c["name"] for c in inspect(engine).get_columns("movie_cache")}
    with engine.begin() as conn:
        for nombre, tipo in _COLUMNAS_NUEVAS.items():
            if nombre not in existentes:
                conn.execute(text(f"ALTER TABLE movie_cache ADD COLUMN {nombre} {tipo}"))
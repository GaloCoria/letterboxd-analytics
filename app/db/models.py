from sqlalchemy import Column, String, Integer, Float, JSON, DateTime
from app.db.database import Base

class MovieCache(Base):
    __tablename__ = "movie_cache"

    cache_key = Column(String, primary_key=True, index=True)
    # tmdb_id NULL = película buscada y no encontrada (caché negativa, ver fetched_at)
    tmdb_id = Column(Integer, nullable=True)
    title = Column(String, nullable=False)
    year = Column(Integer, nullable=False)
    runtime = Column(Integer, default=0)
    tmdb_rating = Column(Float, default=0.0)
    vote_count = Column(Integer, default=0)
    popularity = Column(Float, default=0.0)
    poster_url = Column(String, nullable=True)
    original_language = Column(String, default="en")
    genres = Column(JSON, default=list)
    countries = Column(JSON, default=list)
    directors = Column(JSON, default=list)
    actors = Column(JSON, default=list)
    # "movie" / "tv". NULL en filas guardadas antes de esta columna.
    media_type = Column(String, nullable=True)
    # Año de estreno según TMDB (release_date / first_air_date)
    release_year = Column(Integer, nullable=True)
    # Momento (UTC) en que se consultó TMDB
    fetched_at = Column(DateTime, nullable=True)

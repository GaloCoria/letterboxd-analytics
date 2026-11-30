from pydantic import BaseModel
from typing import Dict, List, Optional


class ResumenStats(BaseModel):
    peliculas_vistas: int
    peliculas_puntuadas: int
    en_watchlist: int
    promedio_general: float
    mediana_rating: float
    moda_rating: float
    desviacion_rating: float
    pct_aprobadas: float
    perfil_critico: str
    ratio_puntuadas_pct: float
    edad_promedio_peliculas: int
    anio_mas_antiguo: int
    anio_mas_reciente: int


class DecadaDetalle(BaseModel):
    decada: str
    cantidad: int
    porcentaje: float
    promedio_rating: Optional[float] = None


class AnioEstrenoStats(BaseModel):
    anio: int
    vistas: int
    promedio_rating: float
    obras_maestras: int


class HitoPelicula(BaseModel):
    hito: str
    nombre: str
    anio: int
    fecha_registro: str
    rating: Optional[float] = None
    dias_desde_anterior: Optional[int] = None
    poster_url: Optional[str] = None


class BadgeTrofeo(BaseModel):
    id: str
    icono: str
    titulo: str
    categoria: str
    descripcion: str
    desbloqueado: bool
    progreso_actual: int
    progreso_meta: int
    porcentaje: float
    detalle_logro: str


class PaceAnualItem(BaseModel):
    anio: str
    total_peliculas: int
    promedio_semanal: float
    promedio_mensual: float


class PaceVelocityStats(BaseModel):
    ritmo_ultimos_90_dias_semanal: float
    peliculas_restantes_1000: int
    fecha_estimada_1000: str
    dias_estimados_1000: int
    historico_anual: List[PaceAnualItem]


class RewatchStats(BaseModel):
    total_rewatches: int
    pelicula_confort: str
    veces_vista_confort: int
    director_confort: str
    rewatches_director_confort: int


class RarezaMovieItem(BaseModel):
    nombre: str
    anio: int
    vote_count: int
    tu_rating: Optional[float] = None
    poster_url: Optional[str] = None


class ObscurityStats(BaseModel):
    snob_index: int
    nivel_rareza_titulo: str
    votos_promedio_catalogo: int
    mas_mainstream: List[RarezaMovieItem]
    mas_underground: List[RarezaMovieItem]


class ActividadStats(BaseModel):
    fuente_datos: str
    total_registros_diario: int
    total_rewatches: int
    por_anio_actividad: Dict[str, int]
    por_mes_actividad: Dict[str, int]
    por_dia_semana: Dict[str, int]
    racha_maxima_dias: int


class PeliculaSimple(BaseModel):
    nombre: str
    anio: int


class RecomendacionWatchlist(BaseModel):
    nombre: str
    anio: int
    decada: str
    director: str
    generos: List[str]
    motivo: str
    prioridad_score: int


class WatchlistStats(BaseModel):
    total: int
    decada_mas_pendiente: str
    por_decada: Dict[str, int]
    mas_antiguas: List[PeliculaSimple]
    mas_recientes: List[PeliculaSimple]
    recomendaciones_prioritarias: List[RecomendacionWatchlist]
    catalogo_ruleta: List[RecomendacionWatchlist]


class PeliculaCalificada(BaseModel):
    nombre: str
    anio: int
    rating: float
    fecha: str


class PersonaMesaChica(BaseModel):
    tmdb_id: Optional[int] = None
    nombre: str
    foto_url: Optional[str] = None
    vistas: int
    calificadas: int
    promedio_simple: float
    score_ponderado: float
    mejor_pelicula: str
    lista_peliculas: List[str]
    distribucion_ratings: Dict[str, int] = {}


class DuplaFetiche(BaseModel):
    director: str
    actor: str
    director_foto: Optional[str] = None
    actor_foto: Optional[str] = None
    peliculas_juntos: int
    calificadas: int
    promedio_rating: float
    peliculas: List[str]


class MesaChicaStats(BaseModel):
    tmdb_activo: bool
    peliculas_analizadas: int
    min_pelis_director: int
    min_pelis_actor: int
    directores_calidad: List[PersonaMesaChica]
    directores_volumen: List[PersonaMesaChica]
    actores_calidad: List[PersonaMesaChica]
    actores_volumen: List[PersonaMesaChica]
    todos_directores: List[PersonaMesaChica] = []
    todos_actores: List[PersonaMesaChica] = []
    duplas_fetiche: List[DuplaFetiche] = []


class PaisStats(BaseModel):
    iso_3: str
    nombre: str
    region: str
    cantidad: int
    promedio_rating: float


class PasaporteStats(BaseModel):
    total_paises: int
    pais_fetiche_no_anglo: str
    distribucion_regional_pct: Dict[str, float]
    fronteras_inexploradas: List[str]
    paises: List[PaisStats]


class GeneroStatsItem(BaseModel):
    genero: str
    vistas: int
    promedio_rating: float
    minutos_promedio: int


class GenerosStats(BaseModel):
    genero_mas_visto: str
    genero_mejor_calificado: str
    radar_top: List[GeneroStatsItem]
    matriz_completa: List[GeneroStatsItem]


class ScreenTimeStats(BaseModel):
    minutos_totales: int
    horas_totales: int
    dias_equivalentes: float
    equivalencia_curiosa: str
    duracion_promedio_min: int
    preferencia_formato: str
    distribucion_duracion: Dict[str, int]
    dia_maraton_fecha: str
    dia_maraton_peliculas: int
    dia_maraton_minutos: int


class PeliculaDiscrepancia(BaseModel):
    nombre: str
    anio: int
    tu_rating_5: float
    tu_rating_10: float
    tmdb_rating_10: float
    diferencia: float


class DiscrepanciaStats(BaseModel):
    indice_discrepancia_promedio: float
    tendencia_vs_mundo: str
    placeres_culpables: List[PeliculaDiscrepancia]
    costado_implacable: List[PeliculaDiscrepancia]


class SesgoDiaSemana(BaseModel):
    disponible: bool
    fuente_datos: str
    promedio_semana: float
    cantidad_semana: int
    promedio_finde: float
    cantidad_finde: int
    diferencia_finde_vs_semana: float
    veredicto: str


class SesgoDuracionItem(BaseModel):
    tramo: str
    cantidad: int
    promedio_rating: float


class GabineteSesgosStats(BaseModel):
    sesgo_fin_de_semana: SesgoDiaSemana
    sesgo_duracion: List[SesgoDuracionItem]
    veredicto_duracion: str


class HistorialVisto(BaseModel):
    tmdb_ids: List[int] = []
    titulos_anio: List[str] = []
    directores_favoritos_ids: List[int] = []
    generos_favoritos: List[str] = []


class RecommendRequest(BaseModel):
    mood: str
    duracion: str = "Cualquiera"
    epoca: str = "Sorprendeme"
    rareza: str = "Consagrada / Aclamada"
    vistos_tmdb_ids: List[int] = []
    vistos_titulos_anio: List[str] = []
    directores_favoritos_ids: List[int] = []
    limite: int = 8


class PeliculaRecomendada(BaseModel):
    tmdb_id: int
    titulo: str
    anio: int
    duracion_min: Optional[int] = None
    tmdb_rating: float
    vote_count: int
    sinopsis: str
    poster_url: Optional[str] = None
    director: str
    generos: List[str] = []
    motivo: str


class RecommendResponse(BaseModel):
    recomendaciones: List[PeliculaRecomendada]
    total_descartadas_vistas: int
    mensaje: str = ""


class AnalysisResponse(BaseModel):
    resumen: ResumenStats
    distribucion_ratings: Dict[str, int]
    analisis_decadas: List[DecadaDetalle]
    mejores_anios_estreno: List[AnioEstrenoStats]
    mas_vistos_anios_estreno: List[AnioEstrenoStats]
    hitos_historial: List[HitoPelicula]
    trofeos_badges: List[BadgeTrofeo]
    pace_velocity: PaceVelocityStats
    rewatch_stats: RewatchStats
    obscurity_stats: ObscurityStats
    actividad: ActividadStats
    watchlist_analisis: WatchlistStats
    obras_maestras: List[PeliculaCalificada]
    peor_calificadas: List[PeliculaCalificada]
    mesa_chica: MesaChicaStats
    pasaporte: PasaporteStats
    generos: GenerosStats
    screen_time: ScreenTimeStats
    discrepancia: DiscrepanciaStats
    gabinete_sesgos: GabineteSesgosStats
    historial_visto: HistorialVisto
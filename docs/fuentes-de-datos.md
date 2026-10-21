# Fuentes de datos de Open Data Euskadi

Catálogo oficial de APIs: <https://opendata.euskadi.eus/apis/-/apis-open-data/>. Base: `https://api.euskadi.eus/`.

Comprobadas en vivo el 2026-10-19 (responden JSON sin clave):

| API | Ruta probada | Contenido |
|---|---|---|
| BOPV | `/bopv/administrative-acts/{año}/{mes}?lang=SPANISH&itemsOfPage=50&currentPage=1` | Disposiciones del boletín con texto completo, tema y organismo. **La única que usa este proyecto.** |
| Tráfico: incidencias | `/traffic/v1.0/incidences` | ~383.000 incidencias históricas y las de hoy (tipo, causa, carretera, PK, nivel, coordenadas) |
| Tráfico: cámaras | `/traffic/v1.0/cameras` | 489 cámaras geolocalizadas |
| Eventos administrativos | `/administration/events/v1.0/events` | ~229.000 anuncios de contratos, premios, ayudas y subvenciones |

El resto de APIs del catálogo (tiempo, calidad del aire, Eustat, Udalmap…) no se han probado. Euskalmet pide registro gratuito.

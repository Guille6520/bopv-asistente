# Fuentes de datos de Open Data Euskadi

Investigación del 2026-10-19. Catálogo oficial de APIs: <https://opendata.euskadi.eus/apis/-/apis-open-data/>. Base de las que se probaron: `https://api.euskadi.eus/`.

## Comprobadas en vivo (responden JSON sin clave)

| API | Ruta probada | Contenido |
|---|---|---|
| BOPV | `/bopv/administrative-acts/{año}/{mes}?lang=SPANISH&itemsOfPage=50&currentPage=1` | Disposiciones del boletín con texto completo, tema y organismo. **La que usa este proyecto.** |
| Tráfico: incidencias | `/traffic/v1.0/incidences` | ~383.000 incidencias históricas y las de hoy (tipo, causa, carretera, PK, nivel, coordenadas) |
| Tráfico: cámaras | `/traffic/v1.0/cameras` | 489 cámaras geolocalizadas |
| Eventos administrativos | `/administration/events/v1.0/events` | ~229.000 anuncios de contratos, premios, ayudas y subvenciones |

Nota: las especificaciones Swagger están en `opendata.euskadi.eus/contenidos/recurso_tecnico/data_apirest/es_def/adjuntos/<api>.json` (según investigación anterior).

## Catalogadas, sin probar

Euskalmet (tiempo, mareas, radar, avisos; **pide registro gratuito**), calidad del aire, polen, calidad de aguas de consumo y de masas de agua (URA), subvenciones concedidas con beneficiario e importe, Eustat (con OpenAPI), Udalmap (más de 200 indicadores por municipio), certificados de eficiencia energética, inspección técnica de edificios, eventos culturales (Kulturklik), calendario laboral, directorio de cargos y establecimientos alimentarios. Mis intentos de adivinar las rutas de calidad del aire y de subvenciones concedidas dieron 404: hay que leer su documentación en el catálogo.

También hay GTFS y GTFS-RT de MovEuskadi (transporte público); el tiempo real localizado es sobre todo de Donostiabus.

## Ideas de líneas de producción para la fábrica (sin implementar)

1. **Parte diario de Euskadi:** tráfico + tiempo + aire + BOPV en un informe narrado por agentes.
2. **Dónde va el dinero público:** cruzar contratos y subvenciones con el BOPV (presentarlo como «patrones a revisar», nunca como acusaciones).
3. **Radar de municipio:** Udalmap + Eustat + novedades del BOPV de cada pueblo.
4. **Carreteras:** puntos negros y patrones por hora con las 383.000 incidencias históricas.

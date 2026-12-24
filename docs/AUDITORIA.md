# Auditoría de diciembre de 2026

Revisión de todo el código, la web, los workflows, las dependencias y la documentación, en la rama `auditoria-2026-12`. Cada fallo de la primera tabla se reprodujo o se comprobó en los datos antes de corregirlo.

**No cambian** los prompts, la búsqueda, el chunking ni los filtros de respuesta, así que las cifras publicadas (146/200 y el resto) siguen valiendo y no se han repetido las baterías.

## Vulnerabilidades y privacidad

| Gravedad | Qué pasaba | Ahora |
|---|---|---|
| Alta | La API guardaba en disco **la pregunta de cada visitante**, sin caducidad y en la misma carpeta de la que sale la web pública | Carpeta aparte, sin el texto y con borrado a los 30 días |
| Media | El filtro de PDF aceptaba `evil-euskadi.eus`, y las redirecciones se seguían antes de comprobarlas: el programa podía acabar pidiendo una dirección interna | Dominio exacto o subdominio; cada salto se comprueba antes de pedirlo |
| Media | `pypdf` 6.21.2 tiene 6 vulnerabilidades conocidas al leer PDF manipulados | Mínimo 7.2.0 |
| Media | La IP se guardaba como un hash sin sal: se revierte probando todas las IPv4 en unas dos horas y media | Sal diaria que se borra |
| Media | Con IPv6 cada visitante tiene millones de direcciones: el límite diario no servía | Se cuenta por prefijo /64 |
| Baja | Vite tenía una vulnerabilidad crítica, pero solo afecta al servidor de desarrollo, no a la web publicada | Actualizado; `npm audit` sale limpio |
| Baja | Un cuerpo de 20 MB se leía entero en memoria | Corte a 8 KB (413) |
| Baja | Versiones sin fijar en la imagen y acciones de GitHub por etiqueta | Fijadas con hash; Dependabot propone actualizaciones una vez al mes |

Sin hallazgos: no hay claves de API en ningún punto del historial (búsqueda por patrones de NVIDIA, Groq, AWS y GitHub), ni forma de colar HTML desde la respuesta del modelo (probado en el navegador).

## Fallos

| Qué pasaba | Efecto |
|---|---|
| La web cortaba a los 30 s, y **el 12 % de las 4.304 respuestas medidas tarda más** | El visitante veía un error y perdía una pregunta de su cupo. Ahora espera 3 minutos y avisa de que sigue buscando |
| Si la API de embeddings fallaba al arrancar, el índice se quedaba solo con BM25 **hasta reiniciar** | La calidad de 120/200 en vez de 146/200, sin avisar. Ahora se reintenta cada 5 minutos |
| El contenedor cargaba un solo mes, y el día 1 podía quedarse con cero disposiciones | Contestaba «no lo encuentro» a todo. Ahora carga tres meses, como en las mediciones, y un mes vacío no pisa nada |
| Un `</script>` suelto borraba el resto del texto de la disposición | Respuestas perdidas en silencio |
| Un carácter Unicode roto o un `NaN` daban un error 500 | Ahora 422 con un mensaje claro |
| Preguntas en otro alfabeto compartían la misma entrada de caché | Una recibía la respuesta de otra |
| Preguntar en euskera sin el corpus en euskera daba un 500 | Ahora 503 con el motivo |
| Si fallaba el reescritor, la abstención se guardaba 24 h en caché | Una caída de un minuto duraba un día |
| `Retry-After: 0` («ya puedes») apagaba el modelo un minuto | Esperas sin motivo |
| NVIDIA responde con un alias: los aciertos se apuntaban a un nombre y los fallos a otro | El modelo principal aparecía con un 100 % de errores |

## Observabilidad

Nueva; se explica en [observabilidad.md](observabilidad.md): `/ready`, `/metrics`, registro JSON con `run_id` y `python -m bopv_assistant.stats`. El fallo del alias lo encontró este último la primera vez que se ejecutó.

## Lo que sobraba o no era cierto

- Borrados: `docs/NOCTURNO.md` (entrega de noviembre, ya obsoleta), `web/public/boot.js` (no hacía nada) y la caché del modelo local en `daily.yml`, que ya no se usa.
- `fastembed` pasa a `requirements-local.txt`: por defecto no se usa y engordaba la imagen.
- Documentos que decían «84 pruebas», «122 pruebas», «Dockerfile no probado», «solo castellano» u «85/112», y un enlace a un archivo inexistente.
- La imagen para compartir en LinkedIn tenía una ruta relativa, que muchas redes no resuelven.
- La CI no pasaba las pruebas de la web, ni el linter, ni construía el contenedor. Ahora sí, en cada subida.

## Propuestas, sin hacer

Por orden de lo que más aporta:

1. **Preguntas escritas por personas.** 30-50 bastan. Es el punto débil de la evaluación: las baterías las redactó una IA, y las 200 coloquiales sirvieron a la vez para elegir la búsqueda y para medirla.
2. **Un tope de tiempo por respuesta.** Hay límites por llamada, pero no uno total: la más lenta tardó 526 s. Cortar cambia los resultados, así que hay que medirlo.
3. **Revisor de otra familia de modelos.** Hoy quien responde y quien revisa son los dos Nemotron.
4. **Reutilizar vectores entre ingestas.** Un boletín nuevo obliga a recalcular los de todo el corpus.
5. **Demo en vivo.** El contenedor ya arranca. Falta leer las condiciones de NVIDIA y elegir alojamiento.
6. **Resumen en inglés** en el README, si interesa el mercado internacional.

## Prueba con modelos reales (23 y 24-12-2026)

`main` y la rama a la vez, con las mismas preguntas, claves y corpus (534 disposiciones):

| Prueba | `main` | Rama |
|---|---|---|
| Fragmentos recuperados con BM25, 1.054 preguntas | — | idénticos, y en el mismo orden |
| Las 50 originales, solo BM25, con juez | 49/50 | 48/50 |
| Las 200 coloquiales, solo BM25 (publicado: 120/200) | 119/200 | 125/200 |
| Fragmentos recuperados con BM25 + embeddings, 200 coloquiales | — | idénticos, con el mismo orden y puntuación |
| Las 200 coloquiales, BM25 + embeddings (publicado: 146/200) | 134/200 | 137/200 |

Las diferencias están dentro del ruido (McNemar: p = 1, p = 0,18 y p = 0,71): como el código que decide la respuesta es el mismo, no hay que leer el 125 ni el 137 como una mejora. También se probó la descarga real de tres meses, cinco anexos en PDF y la API completa.

Las filas con embeddings usan los vectores reales de NVIDIA guardados en noviembre, porque el servicio estaba caído. La segunda búsqueda, la que sigue a una abstención, usa un texto reescrito que no tiene vector guardado y fue solo con BM25. Por eso 134 y 137 no son comparables con el 146 publicado, aunque sí entre ellos. Las preguntas que el proveedor dejó sin responder (11 y 13) se repitieron.

La prueba encontró un fallo más, que también está en `main`: NVIDIA tenía caído el modelo de embeddings y lo comunica con un 400 («DEGRADED function cannot be invoked»), el código con el que rechaza un texto. El programa no lo trataba como una caída y, al construir el índice, habría partido cada lote hasta pedir los textos de uno en uno. Ahora se trata como un 503.

## Lo que no se ha comprobado

- La configuración por defecto con el servicio de embeddings en vivo, incluida la segunda búsqueda: seguía caído el 24-12. Cuando vuelva, conviene repetir la batería y ver si se mantiene el 146/200.
- `pypdf` 7 extrae el mismo texto en 25 PDF de muestra, pero con otros espacios (une mejor las palabras partidas). Los anexos están apagados por defecto; si se activan, conviene repetir su batería (11/13).

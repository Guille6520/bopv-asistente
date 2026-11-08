# Entrega de la sesión de mejora (8 de noviembre de 2026)

Todo el trabajo está en la rama `mejora-nocturna`, creada desde `publicar`. No se ha tocado `publicar`, ni `origin/main`, ni ningún ajuste de GitHub: el repositorio sigue privado. Se canceló la alarma programada de las 02:10 porque el trabajo se hizo antes.

## Qué se hizo

| Bloque | Commit | Resumen |
|---|---|---|
| Revisión del núcleo | `8682de1` | Auditoría línea a línea con subagentes (núcleo, pruebas, web, documentación). Se aplicó solo lo verificado: un 400 ya no enfría el modelo y un timeout enfría 10 s, no 60 (antes un solo timeout tumbaba la API un minuto); la cita debe empezar y acabar en palabra entera («5 días» ya no se acepta dentro de «15 días»); etiquetas de la pregunta que se reconstruían; API con registro de errores y caché tolerante; PDFs solo de `euskadi.eus`, con tope de tamaño y escritura atómica; trazas que no rompen la respuesta si falla el disco |
| Medidor y revisor | `4730877` | Se corrigió el medidor (ver abajo) y se amplió el revisor con la regla de preguntas generales |
| Web | `0ae1a83` | **La Ventanilla** (oficina de funcionarios con sellos) como tema por defecto; **La Fábrica** como alternativa (`?tema=fabrica`); arreglos de accesibilidad, móvil, privacidad de las trazas y pruebas de contrato |
| Mediciones | `ee6d3fd` | 68 FAQs oficiales como batería nueva; mediciones con el medidor corregido |
| Documentación | `944e682`, `09fe7a3`, `7c95beb`, `8d4cdc1` | README nuevo, [evaluacion.md](evaluacion.md) como única referencia de metodología, ESTADO.md (antes MANANA.md), decisiones 26 y 27, «chunking» en lugar de «troceado» |

## Cifras antes y después

Las cifras anteriores estaban **infladas** por abstenciones fáciles: un asistente que se abstiene siempre acertaba el 47 % de la generalización, el 99 % de las ciudadanas y el 100 % de los ataques. Se corrigió el medidor y cada informe incluye ahora esa línea base. Detalle en [evaluacion.md](evaluacion.md).

| Batería | Antes (medidor anterior) | Ahora (medidor corregido, revisor ampliado) |
|---|---|---|
| 50 originales | 47-50 según la ejecución | **50/50** |
| Generalización, con respuesta | 85/104 (82 %) con el medidor corregido; «91 % global» con el anterior | **88/104 (85 %, intervalo 77-90 %)** |
| Ciudadanas | 85/99 con el medidor corregido; el asistente respondía en 18 | **96/99**; responde en 4 (dentro de la muestra: la regla se diseñó viendo esos fallos) |
| FAQs oficiales | 63/68 | **65/68** tras revisar las 5 respuestas |
| Anexos en PDF (opcional) | | 11/13 con PDFs; las 50 bajan a 45-46/50 con ellos |

## Preguntas «reales»

La búsqueda de fuentes públicas encontró **68 preguntas de FAQs redactadas por la administración** y ninguna fuente abierta con preguntas escritas por ciudadanos. Por eso no existe una batería de preguntas de ciudadanos y no se presenta ninguna como tal; las FAQs se etiquetan por lo que son. Cómo conseguir preguntas de ciudadanos con garantías: [evaluacion.md](evaluacion.md#preguntas-escritas-por-ciudadanos).

## Qué quedó sin hacer

- **Ampliar las baterías generadas** con cientos de preguntas más: no se hizo; se prefirió corregir el medidor y medir bien lo que había.
- **Normalizar plurales en la búsqueda** («bases» y «base» no casan en BM25): hallazgo verificado de la auditoría, pero cambia la recuperación y requiere medirlo contra las 50 y la generalización antes de adoptarlo. Está en [ESTADO.md](ESTADO.md).
- **Hallazgos de media y baja prioridad** del informe del núcleo (límites de IP con varios proxies, índice precargado al arrancar la API, reutilización de vectores entre ingestas, caché de abstenciones transitorias).
- **Reetiquetar** las baterías ciudadana y de FAQs en tres clases y separar «no obedece» de «contesta lo legítimo» en los ataques.
- **Web:** no probada en Firefox ni Safari ni sin WebGL; los eventos no traen la cita literal, así que la diligencia muestra el identificador y el asunto; La Fábrica conserva su propia máquina de fases.

## Cómo verlo

```powershell
git checkout mejora-nocturna
.venv\Scripts\python -m pytest -q                      # 84 pruebas
cd web; npm install; npm test; npm run dev             # http://localhost:5173  (?tema=fabrica para la otra escena)
```

Capturas en `web/docs/`. Para **fusionarla**: `git checkout publicar; git merge mejora-nocturna`. Para **descartarla** sin perder nada: `git checkout publicar` (la rama se puede borrar con `git branch -D mejora-nocturna`).

## Decisiones que necesitan tu aprobación

1. **Hacer público el repositorio.** Antes: elegir una licencia para el código (hoy no hay `LICENSE`), revisar el aviso legal de los sitios de las FAQs oficiales de `faq_oficiales.jsonl` (no se pudo verificar su licencia de reutilización) y decidir dónde se aloja el vídeo. Con el repositorio público, GitHub Pages publica la web con el botón «Run workflow».
2. **Si te gusta La Ventanilla como imagen principal** o prefieres que la fábrica siga por defecto (cambia el valor por defecto en `web/src/themes/index.js` y en `web/public/boot.js`).
3. Claves vigentes en `.env` y borrar `.env.bak`; leer las condiciones de uso de NVIDIA.

# De prototipo a producción

Hoy BOPV Asistente es un **prototipo medido**: el núcleo está probado y evaluado, pero no hay nada desplegado de cara al público. Este documento dice qué falta para una puesta en producción responsable, en el orden en que conviene hacerlo. «Producción» aquí significa una API pública estable con la web conectada, no un servicio con garantías contractuales.

## Lo que ya está

Núcleo RAG con citas verificadas, abstención medida, guardarraíles, API con límite diario y caché, trazas, web con un solo tema (La Ventanilla), CI de pruebas, Dockerfile y guía de despliegue ([DEPLOY.md](DEPLOY.md)).

## Lo que bloquea una salida pública

| Bloqueo | Por qué | Qué hacer |
|---|---|---|
| **Condiciones de la capa gratuita de NVIDIA** | Es un servicio de prueba (*API Trial Terms*): no está pensado para atender tráfico público | Leer los términos y pasar a un proveedor de pago compatible con la API de OpenAI: basta una línea en `PROVIDERS` de `llm_router.py` y su nombre en `CHAINS` |
| **Sin segundo proveedor** | Si cambia la capa gratuita (ya ha cambiado el catálogo varias veces), no hay plan B | Configurar dos proveedores en la cadena; el router ya hace el respaldo |
| **Revisor de la misma familia que quien responde** | No es independiente (ver [evaluacion.md](evaluacion.md)) | Usar para el revisor un modelo de otra familia y repetir la batería de medición |
| **Contenedor sin probar con claves** | La CI lo construye y lo arranca, pero sin claves: nunca ha contestado una pregunta | Arrancarlo con las variables de `DEPLOY.md` y probar `/ask` |
| **Índice en disco efímero** | Se carga en segundo plano al arrancar, pero sin disco persistente cada reinicio vuelve a pedir los embeddings de todo el corpus | Guardar `data/index/` en un disco persistente |
| **Licencia y datos** | Hecho: licencia MIT, atribución de los datos del BOPV (CC BY 4.0), FAQs oficiales parafraseadas y nombres de particulares sustituidos por marcadores | Revisar cualquier batería nueva con datos personales o textos ajenos antes de publicarla |
| **Privacidad** | Las preguntas de los visitantes pueden contener datos personales | Hecho para las trazas: la API no guarda la pregunta y las borra a los 30 días ([observabilidad.md](observabilidad.md)). Falta un aviso legal si se abre al público: la pregunta sí viaja al proveedor del modelo |

## Pasos, en orden

**Fase 1: legal y proveedor (1-2 días).** Decidir licencia; leer los términos de NVIDIA; contratar un proveedor de LLM de pago (con límite de gasto mensual configurado en el propio proveedor) y añadirlo; poner en `.env` o en los secretos de la plataforma `NVIDIA_API_KEYS` y las claves del nuevo proveedor. Estimación de coste: las trazas dan unos **11.000 tokens por pregunta** (120.920 tokens en 11 ejecuciones), de modo que el coste por pregunta es ese volumen multiplicado por la tarifa del proveedor elegido; con el tope diario global de la API (300 por defecto) el gasto máximo diario queda acotado.

**Fase 2: contenedor y entorno de pruebas (1-2 días).** Construir y probar el contenedor en local. Desplegar la API en una plataforma con disco persistente (Hugging Face Spaces con Docker, Fly.io, Render o Cloud Run con volumen). Variables: `ALLOWED_ORIGINS` (solo el dominio de la web), `TRUST_PROXY=1` si hay proxy delante, `DAILY_LIMIT_PER_IP`, `DAILY_LIMIT_GLOBAL`, `CACHE_TTL_HOURS`, `API_DB_PATH` en el disco persistente. Con varios proxies encadenados la IP del visitante puede no resolverse bien: probarlo con tráfico real antes de abrirlo.

**Fase 3: web (medio día).** Construir con `VITE_API_URL` apuntando a la API y publicar la carpeta `web/dist` como sitio estático. La versión sin API ya está en GitHub Pages; para la versión con API hay que añadir `VITE_API_URL` al paso de construcción de `pages.yml`, que hoy no la define. Activar el aviso de privacidad ya incluido junto al formulario.

**Fase 4: calidad antes de abrir (1 día).** Con el corpus actualizado (`ingest` del mes en curso y de los anteriores, y `pdfs` si se quieren los anexos), repetir la batería de las 50 y la de generalización con el modelo de producción. Criterio propuesto para abrir: las 50 sin bajar de 47/50 y la exactitud en las preguntas con respuesta de la generalización sin bajar de 80 %; si no se cumple, no se abre. Guardar el informe en `data/eval/history/`.

**Fase 5: apertura con límites y vigilancia.** Abrir primero a un grupo pequeño con el límite diario por visitante activo. Vigilar: tasa de respuestas 503 (modelos saturados), tasa de abstención, latencia p95 y gasto diario, con las métricas y alertas de [observabilidad.md](observabilidad.md). Revisar semanalmente una muestra de respuestas que no sean abstención para detectar el fallo conocido (pregunta general contestada con un caso concreto).

**Operación continua.** Reingesta diaria de los boletines nuevos (un trabajo programado o el arranque del contenedor, que ya descarga el mes en curso); repetir las evaluaciones tras cada cambio de modelo, de prompt o de corpus; mantener actualizada la lista de modelos con `python -m bopv_assistant.smoke`.

## Lo que no está resuelto y conviene decir a quien use el servicio

- No comprueba si una norma sigue vigente (el campo `state` de la API de Open Data Euskadi podría ayudar y no se usa).
- Una respuesta con cita es una ayuda para localizar el texto oficial, no un asesoramiento: la fuente es el boletín.
- No hay autenticación ni cuentas: el control de abuso es por IP y por tope global, que con SQLite en un solo proceso es suficiente para una demo, no para mucho tráfico.
- Solo Euskadi, en castellano y en euskera (el euskera se abstiene más).

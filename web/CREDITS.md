# Créditos

## Tipografías (instaladas localmente con fontsource, sin CDN)
| Fuente | Autoría | URL | Licencia |
|---|---|---|---|
| Bevan | The Bevan Project Authors (Vernon Adams) | https://github.com/googlefonts/BevanFont | SIL OFL 1.1 |
| Old Standard TT | The Old Standard Project Authors (Alexey Kryukov) | https://github.com/akryukov/oldstand | SIL OFL 1.1 |
| Courier Prime | Quote-Unquote Apps (Alan Dague-Greene) | https://quoteunquoteapps.com/courierprime/ | SIL OFL 1.1 |
| Special Elite | Astigmatic (Brian J. Bonislawsky) | https://fonts.google.com/specimen/Special+Elite | Apache 2.0 |

Paquetes: `@fontsource/bevan`, `@fontsource/old-standard-tt`, `@fontsource/courier-prime`, `@fontsource/special-elite` (Fontsource, MIT; las licencias de las fuentes se incluyen en cada paquete).

## Gráficos
No hay imágenes ni packs de terceros: las ventanillas, los funcionarios, el tubo neumático, los sellos y las diligencias de La Ventanilla (`src/themes/ventanilla/`), la fábrica, los operarios y las fichas de La Fábrica (`src/themes/fabrica/`) y la trama se dibujan en código (Pixi.Graphics y `src/style.css`). El grano de papel es un SVG de ruido inline (`feTurbulence`).

## Librerías
| Librería | Autoría | URL | Licencia |
|---|---|---|---|
| PixiJS 8 | Pixi.js contributors | https://pixijs.com | MIT |
| Vite 6 | Evan You y colaboradores | https://vite.dev | MIT |

## Datos
`public/data/runs.sample.json` es sintético: escrito a mano siguiendo `docs/contracts.md`, sin ejecuciones reales. Los textos y nombres de los personajes son originales.

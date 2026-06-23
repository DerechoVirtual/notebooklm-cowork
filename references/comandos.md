# Referencia de comandos — NotebookLM CLI

Ejecuta **todo** con el wrapper multiplataforma, desde el directorio de la skill:

```
python scripts/nlm.py <comando>
```

equivale a llamar al ejecutable `notebooklm` (lo localiza en cualquier SO). Añade
`--json` a casi cualquier comando para salida estructurada, y `-v` / `-vv` para depurar.

## Notebooks
| Tarea | Comando |
|---|---|
| Listar | `nlm.py list`  (o `list --json`) |
| Crear | `nlm.py create "Título"` |
| Fijar contexto activo | `nlm.py use <notebook_id>`  (acepta id parcial, p.ej. `use abc`) |
| Ver contexto actual | `nlm.py status` |
| Renombrar | `nlm.py rename <id> "Nuevo título"` |
| Resumen con IA | `nlm.py summary` |
| Metadatos + lista de fuentes | `nlm.py metadata` |
| Borrar (DESTRUCTIVO) | `nlm.py delete <id>` |

## Fuentes (`source`)
| Tarea | Comando |
|---|---|
| Añadir URL / web | `nlm.py source add "https://..."` |
| Añadir YouTube | `nlm.py source add "https://youtube.com/watch?v=..."` |
| Añadir archivo local | `nlm.py source add ./documento.pdf` |
| Añadir desde Google Drive | `nlm.py source add-drive <id-o-url>` |
| Investigación web (rápida) | `nlm.py source add-research "consulta"` |
| Investigación web (profunda) | `nlm.py source add-research "consulta" --mode deep --no-wait` |
| Listar fuentes | `nlm.py source list`  (o `--json`) |
| Esperar a que procese | `nlm.py source wait <source_id>` |
| Texto íntegro de una fuente | `nlm.py source fulltext <source_id>` |

Tras añadir fuentes, espera a que estén **ready** (`source list --json` hasta `status=ready`)
antes de generar artefactos; si no, el artefacto puede salir incompleto.

## Chat
| Tarea | Comando |
|---|---|
| Preguntar | `nlm.py ask "tu pregunta"` |
| Preguntar a fuentes concretas | `nlm.py ask "..." -s <src1> -s <src2>` |
| Respuesta con citas (JSON) | `nlm.py ask "..." --json` |
| Guardar respuesta como nota | `nlm.py ask "..." --save-as-note` |
| Historial de conversación | `nlm.py history` |

## Generar artefactos
Tarda y puede fallar por *rate limit* de Google (audio 10-20 min, vídeo 15-45 min,
quiz/flashcards 5-15 min). Opciones comunes: `-s/--source` (fuentes concretas),
`--language es`, `--json`, `--retry N`.

| Tipo | Comando | Opciones | Formato |
|---|---|---|---|
| Podcast (audio) | `nlm.py generate audio "instrucciones"` | `--format deep-dive\|brief\|critique\|debate`, `--length short\|default\|long` | .mp3 |
| Vídeo | `nlm.py generate video "..."` | `--format explainer\|brief`, `--style auto\|classic\|whiteboard\|anime\|...` | .mp4 |
| Presentación | `nlm.py generate slide-deck` | `--format detailed\|presenter`, `--length default\|short` | .pdf / .pptx |
| Infografía | `nlm.py generate infographic` | `--orientation landscape\|portrait\|square`, `--detail concise\|standard\|detailed` | .png |
| Informe | `nlm.py generate report` | `--format briefing-doc\|study-guide\|blog-post\|custom`, `--append "..."` | .md |
| Mapa mental | `nlm.py generate mind-map` | (instantáneo) | .json |
| Tabla de datos | `nlm.py generate data-table "descripción"` | | .csv |
| Quiz | `nlm.py generate quiz` | `--difficulty easy\|medium\|hard`, `--quantity fewer\|standard\|more` | .json/.md/.html |
| Flashcards | `nlm.py generate flashcards` | `--difficulty ...`, `--quantity ...` | .json/.md/.html |

Estado: `nlm.py artifact list`. Esperar a que termine: `nlm.py artifact wait <artifact_id>`.

## Descargar artefactos (escriben en disco)
```
nlm.py download audio ./podcast.mp3
nlm.py download video ./video.mp4
nlm.py download slide-deck ./slides.pdf        # o: --format pptx
nlm.py download report ./informe.md
nlm.py download mind-map ./mapa.json
nlm.py download quiz ./quiz.json
nlm.py download flashcards ./cartas.json
nlm.py download infographic ./infografia.png
nlm.py download data-table ./datos.csv
```

## Idioma
`nlm.py language list` · `nlm.py language set es` · `nlm.py language get`

## Perfiles (varias cuentas de Google)
`nlm.py profile list` · `nlm.py profile create <nombre>` · `nlm.py profile switch <nombre>`
Para entrar con otra cuenta por ventana: `python scripts/login.py --fresh`.

## Flujo típico: de fuentes a podcast
1. `nlm.py create "Investigación: <tema>"`
2. `nlm.py use <id>`
3. `nlm.py source add <url/archivo>`  (repite por cada fuente)
4. Espera READY: `nlm.py source list --json`
5. `nlm.py generate audio "Enfócate en <ángulo>" --language es`
6. `nlm.py artifact list`  (hasta `completed`)
7. `nlm.py download audio ./podcast.mp3`

## Manejo de errores
| Síntoma | Causa | Acción |
|---|---|---|
| "Not logged in" / error de auth | Sesión ausente o expirada | Re-login (`login.py`) o reimportar sesión (`import_session.py`) |
| "No notebook context" | No hay notebook activo | `nlm.py use <id>` |
| Rate limit | Throttle de Google | Esperar 5-10 min y reintentar (usa `--retry`) |
| La descarga falla | El artefacto no terminó | `nlm.py artifact list` y esperar a `completed` |

# NotebookLM para Claude / Cowork

Skill que conecta **Google NotebookLM** con Claude (Cowork, Claude Code, Claude Desktop).
Permite, por lenguaje natural: crear notebooks, añadir fuentes (URLs, YouTube, PDFs,
webs, Google Drive), preguntar a tu contenido y generar **podcasts, vídeos, informes,
quizzes, flashcards, infografías, mapas mentales y presentaciones**, y descargarlos.

> ⚠️ NotebookLM **no tiene API oficial de Google**. Esta skill usa el CLI open-source
> [`notebooklm-py`](https://pypi.org/project/notebooklm-py/), que automatiza tu sesión
> web. Inicias sesión **una vez** con tu cuenta de Google y la skill reutiliza esa
> sesión. Es una herramienta no oficial; Google puede cambiar el servicio sin aviso.

## Requisitos

- **Python 3.10+**
- Una cuenta de Google con acceso a NotebookLM

## Instalación

Coloca la carpeta `notebooklm-cowork/` en tu directorio de skills:

- **Windows:** `C:\Users\<tu-usuario>\.claude\skills\`
- **macOS / Linux:** `~/.claude/skills/`

O clónala directamente:

```bash
git clone https://github.com/DerechoVirtual/notebooklm-cowork.git ~/.claude/skills/notebooklm-cowork
```

Reinicia Claude para que detecte la skill.

## Primer uso (onboarding automático)

Pídele a Claude algo como *"conecta mi cuenta de NotebookLM"* o *"hazme un podcast de
estos PDFs con NotebookLM"*. La skill se encarga de todo:

1. **Instala el motor** si falta (en un entorno aislado, no toca tu Python).
2. **Te guía para iniciar sesión** en tu cuenta de Google:
   - **Con pantalla (PC / Mac / Cowork de escritorio):** abre una ventana del navegador;
     inicias sesión y la sesión se guarda sola.
   - **En la nube sin pantalla (Cowork Cloud):** aportas tu sesión una vez (ver abajo).
3. **Verifica** la conexión y ya puedes operar.

### Login en Cowork Cloud / servidores sin navegador

1. En tu **PC local** (con navegador), instala y haz login una vez:
   ```bash
   python scripts/setup.py --browser
   python scripts/login.py
   ```
2. Copia el contenido de `~/.notebooklm/profiles/default/storage_state.json`.
3. En el entorno cloud, impórtalo:
   ```bash
   python scripts/import_session.py --file storage_state.json
   ```
   *(Alternativa para secretos: define la variable de entorno `NOTEBOOKLM_AUTH_JSON`
   con ese mismo JSON; el motor la usa sin tocar disco.)*

## Ejemplos de uso

- "Crea un notebook con estas 3 URLs y hazme un resumen de los puntos clave."
- "Genérame un podcast (audio overview) del notebook de oposiciones, enfocado en las
  novedades de 2026, y descárgalo."
- "Hazme un quiz difícil y unas flashcards de este material."
- "Convierte este notebook en una presentación."

La referencia completa de comandos está en [`references/comandos.md`](references/comandos.md).

## Seguridad

Tu sesión (`storage_state.json` o la variable `NOTEBOOKLM_AUTH_JSON`) contiene **cookies
de tu cuenta de Google**: trátala como una contraseña. El `.gitignore` ya impide subirla
por accidente. No la compartas ni la publiques.

## Estructura

```
notebooklm-cowork/
├── SKILL.md                  # instrucciones para Claude (onboarding + uso)
├── scripts/
│   ├── nlm.py                # ejecutor multiplataforma del CLI
│   ├── setup.py              # instala/repara el motor (idempotente)
│   ├── login.py              # login por ventana de navegador (local)
│   └── import_session.py     # login por cookies (cloud / headless)
└── references/
    └── comandos.md           # referencia completa de comandos
```

## Licencia

[MIT](LICENSE) · © 2026 Carlos Rivero (Derecho Virtual)

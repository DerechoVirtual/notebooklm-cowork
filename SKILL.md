---
name: notebooklm-cowork
description: >-
  Conecta y opera Google NotebookLM desde Claude: crear notebooks, añadir fuentes
  (URLs, YouTube, PDFs, webs, Google Drive), preguntar al contenido y generar
  artefactos —podcast de audio, vídeo, informe, quiz, flashcards, infografía, mapa
  mental y presentación— para luego descargarlos. Incluye un ONBOARDING automático
  que instala el motor y guía al usuario a iniciar sesión en su cuenta de Google
  (por ventana de navegador en local, o por cookies en Cowork Cloud / servidores sin
  pantalla). USA ESTA SKILL SIEMPRE que el usuario mencione "NotebookLM" o "notebook
  lm", pida un podcast / "audio overview" / resumen en audio de unos documentos, un
  cuaderno de IA con sus fuentes, un quiz o flashcards a partir de material, o quiera
  conectar/instalar NotebookLM en Claude o en Cowork —aunque no diga la palabra
  "skill". Multiplataforma: Cowork Cloud (Linux) y Windows/Mac/Linux de escritorio.
---

# NotebookLM para Claude (Cowork)

Esta skill da acceso programático a **Google NotebookLM**. Como NotebookLM **no tiene
API oficial de Google**, el motor (`notebooklm-py`, instalado en un entorno aislado)
automatiza tu sesión web: el usuario inicia sesión **una vez** con su cuenta de Google
y la skill reutiliza esa sesión para todo.

**Ejecuta todos los comandos con el wrapper multiplataforma**, desde el directorio de
esta skill (sustituye `scripts/` por la ruta absoluta de la skill si hace falta):

```
python scripts/nlm.py <comando>
```

`nlm.py` localiza el ejecutable correcto en Windows/Mac/Linux. La referencia completa
de comandos está en **`references/comandos.md`** — léela cuando necesites opciones de
generación o descarga.

---

## Paso 0 — Puesta en marcha (solo la primera vez)

Cuando la skill se activa, **primero comprueba si ya está lista**:

```
python scripts/nlm.py auth check
```

- Si ves `SID cookie ✓ pass` → ya está conectado. Ve directo a **Operar**.
- Si el comando dice que falta el motor, o la auth falla → haz **A) instalar** y
  **B) iniciar sesión** según el entorno.

### A) Instalar el motor

- **Equipo con pantalla** (Windows/Mac/Linux de escritorio) y quieres login por ventana:
  ```
  python scripts/setup.py --browser
  ```
- **Cowork Cloud / servidor sin pantalla** (operarás con una sesión ya aportada):
  ```
  python scripts/setup.py
  ```

Es idempotente: si ya está instalado, no reinstala (usa `--force` para actualizar).

### B) Iniciar sesión — elige según el entorno

**B1. Hay pantalla (local / Cowork de escritorio): login por ventana.**
Anuncia al usuario, con tus palabras, algo como: *"Voy a abrir una ventana del
navegador. Inicia sesión en tu cuenta de Google y entra en notebooklm.google.com; la
sesión se guarda sola, no cierres la ventana."* Luego ejecuta:

```
python scripts/login.py
```

En Windows usa Microsoft Edge automáticamente (el Chromium incluido falla con
`spawn UNKNOWN`) e intenta traer la ventana al frente. El login detecta el inicio de
sesión solo, con un límite de ~5 minutos. Si caduca sin completarse, vuelve a lanzarlo.

**B2. No hay pantalla (Cowork Cloud headless): login por cookies.**
No se puede abrir un navegador. Pide al usuario que aporte su sesión:

1. En **su ordenador** (con navegador), que instale el motor y haga login una vez:
   `python scripts/setup.py --browser` y luego `python scripts/login.py`.
2. Que copie el **contenido** del archivo
   `~/.notebooklm/profiles/default/storage_state.json` (es un JSON con sus cookies).
3. Impórtalo en el entorno cloud:
   ```
   python scripts/import_session.py --file <ruta-al-json>
   ```
   o pásalo por entrada estándar con `--stdin` y pega el JSON.
   *(Alternativa para secretos: definir la variable de entorno `NOTEBOOKLM_AUTH_JSON`
   con ese mismo JSON; el motor la usa sin tocar disco.)*

### C) Verificar que quedó conectado

```
python scripts/nlm.py auth check --test
```

`Token fetch ✓ pass` significa que la sesión funciona de verdad (no solo que existen
cookies). Confírmalo además listando los notebooks:

```
python scripts/nlm.py list
```

Cuando pase, dile al usuario que NotebookLM está conectado y con qué cuenta.

---

## Operar

Con la sesión activa, trabaja en lenguaje natural traduciendo a comandos
(`references/comandos.md`). Patrón habitual:

```
python scripts/nlm.py create "Investigación: <tema>"
python scripts/nlm.py use <id>
python scripts/nlm.py source add "<url-o-archivo>"      # repite por cada fuente
python scripts/nlm.py source list --json                # espera a status=ready
python scripts/nlm.py generate audio "Enfócate en <ángulo>" --language es
python scripts/nlm.py artifact list                     # espera a completed
python scripts/nlm.py download audio ./podcast.mp3
```

Por defecto genera en el **idioma del usuario** (`--language es` para español).

## Reglas de autonomía

**Ejecuta sin pedir confirmación** (lectura / acciones baratas y reversibles):
`auth check`, `status`, `list`, `use`, `create`, `source add`, `source list`,
`ask` (sin `--save-as-note`), `artifact list`, `language *`.

**Confirma antes** (acciones caras, lentas o que escriben fuera):
- `delete` (notebook o fuente) — **destructivo**.
- `generate *` — tarda y consume cuota; confirma el tipo y formato.
- `download *` — escribe archivos; confirma la ruta de salida.
- `ask ... --save-as-note` — escribe una nota en el notebook.

## Seguridad

La sesión (`~/.notebooklm/profiles/default/storage_state.json` o la variable
`NOTEBOOKLM_AUTH_JSON`) contiene **cookies de la cuenta de Google del usuario**:
equivale a una contraseña. No la muestres, no la subas a repos ni la pegues en chats.
Está protegida por el perfil del sistema operativo.

## Problemas frecuentes

| Síntoma | Causa | Acción |
|---|---|---|
| `spawn UNKNOWN` al abrir el navegador (Windows) | Chromium incluido falla | Ya forzamos Edge; si persiste, prueba `python scripts/login.py --browser chrome` |
| "No veo la ventana de login" | Quedó detrás de otras ventanas | Búscala en la barra de tareas; `login.py` ya intenta traerla al frente |
| El login expira a los 5 min | El usuario no completó a tiempo | Vuelve a ejecutar `login.py` y avísale de que entre ya |
| Entorno sin pantalla | Cowork Cloud / servidor | Usa el login por cookies (`import_session.py`) — Paso 0 B2 |
| "Not logged in" tras un tiempo | Google caducó la sesión | Re-login (`login.py`) o reimportar la sesión |
| Rate limit al generar | Throttle de Google | Esperar 5-10 min y reintentar con `--retry` |

## Notas

- El motor es la herramienta no oficial `notebooklm-py`; Google puede cambiar el
  servicio sin aviso. Si algo deja de funcionar, suele bastar con `setup.py --force`
  para actualizar el motor.
- Para varias cuentas de Google, usa perfiles (`references/comandos.md` → Perfiles).

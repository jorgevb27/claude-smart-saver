<div align="center">

<img src="images/hero-es.png" alt="Smart Saver 4.0 — Ahorra cuota de Claude Code sin perder calidad" width="100%">

[English](../README.md) · **Español** · [Português](README.pt-BR.md) · [繁體中文](README.zh-TW.md)

![Versión](https://img.shields.io/badge/versión-4.0-66e3c3?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-D97757?style=for-the-badge)
![Local](https://img.shields.io/badge/datos-100%25%20locales-102b3e?style=for-the-badge)
![Plataformas](https://img.shields.io/badge/Windows%20·%20Linux%20·%20WSL-compatible-0b1e2c?style=for-the-badge)
![Licencia](https://img.shields.io/badge/licencia-MIT-green?style=for-the-badge)

### Mirá tus límites en vivo. Gastá tokens con intención. Mantené la calidad donde importa.

</div>

---

## Índice

1. [¿Qué es Smart Saver?](#-qué-es-smart-saver)
2. [Funciones](#-funciones)
3. [Cómo funciona](#-cómo-funciona)
4. [Instalación](#-instalación)
5. [Uso diario](#-uso-diario)
6. [Monitor de terminal](#-monitor-de-terminal)
7. [Panel web](#-panel-web)
8. [Medí el ahorro vos mismo](#-medí-el-ahorro-vos-mismo)
9. [Versiones y recuperación](#-versiones-y-recuperación)
10. [Configuración](#-configuración)
11. [Privacidad y límites honestos](#-privacidad-y-límites-honestos)
12. [Problemas y desinstalación](#-problemas-y-desinstalación)
13. [Preguntas frecuentes](#-preguntas-frecuentes)

---

## 💡 ¿Qué es Smart Saver?

**Smart Saver** es una skill con hooks para **Claude Code** que vigila en tiempo real tus límites de **sesión de 5 horas** y **semana de 7 días**, y ajusta con suavidad la forma de trabajar de Claude para que la cuota rinda más — sin recortar en tareas críticas.

- 📊 Una **barra de estado** muestra cuota, contexto y presupuesto del día en cada turno.
- 🤖 El **modo auto** pasa por `normal → eco → intensivo → reserva` a medida que sube el uso.
- 🛡️ **Protección de calidad**: si el mensaje habla de autenticación, pagos, migraciones, seguridad o producción, se desactiva todo recorte.
- 🖥️ **Monitor de terminal** y **panel web privado** con historial, exportaciones y recuperación.
- 🔒 **Todo queda en tu equipo.** Sin telemetría ni servidores externos.

---

## ✨ Funciones

| | Función | Qué hace |
|---|---|---|
| 📈 | **Barra de límites en vivo** | `5h 38% · 7d 57% · Ctx 24%` con barras de color, minutos al reinicio y presupuesto de 24 h |
| ⚙️ | **Modo auto** | Sube el ahorro según uso, ritmo (`!ritmo`) y predicción lineal de agotamiento |
| 🛡️ | **Protección de calidad** | Detecta tareas sensibles por palabras clave y pide a Claude verificación completa |
| 🗜️ | **Compresión de Bash** | Agrupa líneas idénticas consecutivas (`[x40] línea`) si ahorra >256 caracteres y no hay errores |
| 🔁 | **Avisos de relectura y bucles** | Huellas SHA‑256 de archivos de hasta 2 MB avisan si Claude relee contenido sin cambios o repite herramientas |
| ⏸️ | **Retomar tras cortes** | Notas con `/saver save` + historial con `/saver resume`; detecta trabajo interrumpido sin evento `Stop` |
| 🗂️ | **Versiones locales (opcional)** | Copias de archivos antes/después de `Edit`/`Write`, extracción verificada con SHA‑256 |
| 🔐 | **Exportación cifrada** | Archivo AES‑GCM de las versiones guardadas para guardar fuera del equipo |
| 📤 | **Exportaciones** | CSV, Excel y PDF imprimible desde el panel |
| 🧪 | **Ensayos A/B** | Compará `turbo` vs `auto` en la misma tarea: tokens, segundos y aprobado/fallido |

---

## 🔄 Cómo funciona

<img src="images/flow-es.png" alt="Cómo funciona Smart Saver" width="100%">

```mermaid
flowchart LR
    A[Claude Code] -- JSON de la barra --> B(saver.py status)
    B --> C[(local.db<br/>SQLite)]
    A -->|"hooks: UserPromptSubmit<br/>PreToolUse · PostToolUse · Stop"| D(saver.py hook)
    D --> C
    C --> E{Nivel}
    E -->|"normal / eco / intensivo / reserva"| F[Guía breve inyectada<br/>en el contexto de Claude]
    E -->|"tarea crítica"| G[Verificación completa,<br/>sin recortes]
    C --> H["/saver · Terminal · Panel web"]
```

<img src="images/modes-es.png" alt="Niveles del modo auto" width="100%">

| Modo | Cuándo usarlo |
|---|---|
| `auto` *(predeterminado)* | Smart Saver elige el nivel según tu cuota y ritmo |
| `eco` | Siempre respuestas breves y exploración ajustada |
| `turbo` | Suspende optimizaciones y avisos de repetición — para trabajo crítico |
| `off` | Pausa el registro y la barra en este directorio |

---

## 📦 Instalación

**Requisitos:** Python 3.10+ y Claude Code. En Windows: el lanzador `py` y Git Bash como shell de Claude Code. WSL tiene su propia instalación.

### Windows

1. Descargá el repositorio (**Code → Download ZIP**) o el ZIP de la release y **extraé todo**.
2. Cerrá Claude Code.
3. Doble clic en **`SmartSaver/Instalar.cmd`**. No requiere administrador.
4. Reiniciá Claude Code, revisá `/hooks` y ejecutá **`Diagnostico.cmd`**: todas las líneas deberían decir `OK`.

### Linux / WSL / macOS

```bash
git clone https://github.com/jorgevb27/claude-smart-saver.git
cd claude-smart-saver/SmartSaver
python3 install.py
python3 doctor.py      # diagnóstico
```

> **¿Ya tenés una barra de estado propia?** El instalador se detiene para protegerla. Para sustituirla (se guarda copia): `py -3 install.py --replace-bar`.
> **¿Venís de 1.0–3.0?** Ejecutá antes `Desinstalar.cmd` del paquete anterior; el historial se conserva.

**Opcional** (Excel y cifrado):

```bash
python3 -m pip install -r SmartSaver/opcionales.txt
```

Los ajustes quedan en `~/.claude` (o `CLAUDE_CONFIG_DIR`) y la aplicación se copia a `~/.claude/smart-saver/`.

---

## 🚀 Uso diario

Después de instalar, verás esto bajo el prompt en cada turno:

```text
5h 38% ███░░░░░░  7d 57% █████░░░░  Ctx 24% ██░░░░░░░
Saver · eco · 135 min · 24h ≤10.8 pp
```

`5h` uso de la sesión · `7d` uso semanal · `Ctx` ventana de contexto · nivel actual · minutos al reinicio de sesión · **presupuesto**: puntos porcentuales semanales que podés gastar en las próximas 24 h manteniendo 10 puntos de reserva.

### Comandos `/saver`

| Comando | Acción |
|---|---|
| `/saver` o `/saver report` | Informe completo: límites, reinicios, modelos, tokens y actividad diaria |
| `/saver dashboard` | Tablero de terminal dentro del chat |
| `/saver auto` · `eco` · `turbo` · `off` | Cambia el modo **del directorio actual** |
| `/saver save "nota"` | Guarda un punto de control (letras, números y espacios) |
| `/saver resume` | Muestra tu última nota y acciones recientes tras un corte de luz o cierre |
| `/saver panel` | Genera un informe HTML estático |

> 💡 Los comandos `/saver` pasan por Claude y consumen algo de cuota. Para consultar gratis, ejecutá el script directo:
> ```powershell
> $s = "$HOME\.claude\smart-saver\saver.py"; py -3 $s report
> ```
> ```bash
> python3 ~/.claude/smart-saver/saver.py report
> ```

---

## 🖥️ Monitor de terminal

Doble clic en **`Terminal.cmd`**, elegí la carpeta del proyecto y tendrás un monitor en vivo (se actualiza cada 2 s, necesita ≥ 58×29).
En Linux: `python3 ~/.claude/smart-saver/saver.py tui` desde la carpeta del proyecto.

<div align="center"><img src="images/terminal.png" alt="Monitor de terminal" width="640"></div>

| Tecla | Vista |
|---|---|
| `1` | Resumen — límites y tokens diarios |
| `2` | Historial y ensayos |
| `3` | Ajustes — `M` cambia de modo, `J/K` mueve, `Espacio` activa/desactiva |
| `4` | Copias — `E` extrae una copia verificada |
| `5` | Ayuda · `Q` salir |

---

## 🌐 Panel web

Doble clic en **`Panel.cmd`** y elegí la carpeta donde iniciás Claude Code. Linux/WSL: `python3 ~/.claude/smart-saver/saver.py web`.
El servidor escucha **solo en `127.0.0.1:8787`** detrás de una URL secreta aleatoria (`SAVER_PORT` cambia el puerto, `Ctrl+C` lo detiene). No compartas esa URL.

| Resumen | Configuración |
|---|---|
| <img src="images/panel-resumen.png" alt="Resumen"> | <img src="images/panel-config.png" alt="Configuración"> |

| Consumo y exportación | Comparar modos | Recuperar versiones |
|---|---|---|
| <img src="images/panel-consumo.png" alt="Consumo"> | <img src="images/panel-comparar.png" alt="Comparar"> | <img src="images/panel-recuperar.png" alt="Recuperar"> |

Pestañas: **Resumen** · **Consumo** (CSV/Excel/PDF) · **Comparar** · **Recuperar** · **Auditoría** · **Configuración** (interruptores por proyecto). Los avisos de escritorio al ≥ 90 % requieren permiso del navegador y el panel abierto.

---

## 🧪 Medí el ahorro vos mismo

Smart Saver no promete un número mágico: te deja **medir**.

```powershell
py -3 $s turbo          # 1. modo base, sesión nueva, esperá la primera lectura de la barra
py -3 $s bench start    # 2. iniciá el ensayo
# 3. hacé una tarea y sus pruebas en Claude Code
py -3 $s bench pass     # 4. o bien: bench fail
# 5. repetí con auto, mismo modelo, archivos y tarea, en una sesión nueva
```

Los resultados aparecen en la pestaña **Comparar**. Evitá sesiones simultáneas y cambios de modo durante el ensayo. Los ensayos no prueban causalidad.

---

## 🗂️ Versiones y recuperación

Apagado por defecto. Activá **"Guardar versiones locales…"** por proyecto en Configuración.

- Guarda archivos compatibles ≤ 1 MiB en `Edit`/`Write` (antes y después), máximo 200 por proyecto, retención de 30 días.
- Omite carpetas ocultas, dependencias y nombres sensibles; filtra patrones comunes de secretos (sin garantía).
- **Recuperar**: panel → *Recuperar* → *Extraer*, o `py -3 $s versions` y `py -3 $s restore ID`. Se escribe una copia `.txt` verificada con SHA‑256 en `smart-saver/recuperados`: comparala antes de usarla.
- **Cifrar**: `py -3 $s encrypt` → archivo AES‑GCM. `py -3 $s decrypt RUTA` lo extrae. Sin la clave no hay recuperación.

> ⚠️ Las versiones se guardan en SQLite local **sin cifrar**. No reemplaza Git ni respaldos reales.

---

## ⚙️ Configuración

`~/.claude/smart-saver/config.json`:

```json
{"mode": "auto", "reserve": 10, "eco": 31, "intense": 71, "days": 30}
```

| Clave | Significado |
|---|---|
| `mode` | Modo predeterminado de los directorios nuevos |
| `reserve` | Puntos de reserva (el nivel `reserva` empieza en `100 - reserve`) |
| `eco` / `intense` | Umbrales (%) — deben cumplir `0 < eco < intense < 100 - reserve` |
| `days` | Días de historial que se conservan |

Interruptores por proyecto (panel o vista 3 de la terminal): protección de calidad, previsión, compresión de Bash, versiones locales, detección de bucles, caché SHA‑256 y alertas.

---

## 🔒 Privacidad y límites honestos

- ✅ Métricas, notas, rutas y muestras quedan **en tu computadora**. Los proyectos se guardan como hashes cortos.
- ✅ El panel web escucha solo en localhost y exige un token secreto.
- ❌ **No** envía WhatsApp/Telegram, no cambia el modelo, no administra permisos ni garantiza restauración completa.
- ℹ️ Los totales de tokens son incrementos observados de entrada/salida, **no facturación**. El ahorro se estima como caracteres ÷ 4.
- ℹ️ La protección de calidad usa palabras clave y puede fallar. En tareas críticas usá `turbo` y revisá las pruebas.
- ℹ️ `s/d` significa "sin datos": ausente, vencido o con más de 15 minutos.

---

## 🩺 Problemas y desinstalación

| Problema | Solución |
|---|---|
| La barra muestra `Saver s/d` | Esperá la primera respuesta de la sesión; revisá `/usage`; ejecutá `Diagnostico.cmd` |
| `VER` en el diagnóstico | Comprobación pendiente: la línea indica qué revisar |
| Archivos dañados | `py -3 doctor.py --repair` repone 5 archivos de la app desde el paquete (con copia de los modificados) |
| Puerto 8787 ocupado | `SAVER_PORT=8790` |

**Desinstalar:** `Desinstalar.cmd` (o `python3 install.py --uninstall`). Desvincula hooks, barra y skill y **conserva tus datos locales**. Para borrar el historial, eliminá `~/.claude/smart-saver` después de rescatar lo que necesites.

---

## ❓ Preguntas frecuentes

<details><summary><b>¿Reduce lo que pago?</b></summary>
Ayuda a que Claude use menos tokens por tarea para que los límites de tu plan rindan más. No cambia precios y no hay equivalencia fija entre tokens ahorrados y cuota.
</details>

<details><summary><b>¿Claude trabajará peor?</b></summary>
La guía conserva errores, pruebas y revisiones críticas. Las tareas sensibles desactivan el recorte. Si querés cero intervención, usá <code>/saver turbo</code> u <code>off</code>.
</details>

<details><summary><b>¿Funciona con varias cuentas?</b></summary>
Usá un perfil (<code>CLAUDE_CONFIG_DIR</code>) por cuenta.
</details>

<details><summary><b>¿Puedo correr las pruebas?</b></summary>
<code>python3 test.py</code> y <code>python3 test3.py</code> usan perfiles temporales; nunca tu cuenta real de Claude.
</details>

📘 También tenés la guía ilustrada en PDF: [`SmartSaver/Manual_Smart_Saver_4.pdf`](../SmartSaver/Manual_Smart_Saver_4.pdf).

---

<div align="center">

Hecho con 💚 para la comunidad de Claude Code · Si te sirve, dejá una ⭐ · [Licencia MIT](../LICENSE)

</div>

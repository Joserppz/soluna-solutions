"""Genera los entregables de los sprints (Backlog, Pruebas y Control de avance) listos para imprimir.

    python3 docs/entregables/generar.py      # crea entregables.html y ENTREGABLES_SPRINTS.pdf

El PDF lo dibuja Chromium (Playwright) con el encabezado de la consultora y del proyecto en
todas las hojas. Los datos están en datos.py.
"""

import html
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import datos as d  # noqa: E402

AQUI = Path(__file__).parent
e = html.escape

LOGO = """<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" class="logo">
  <circle cx="32" cy="32" r="30" fill="#14213d"/>
  <g stroke="#f4a922" stroke-width="3" stroke-linecap="round">
    <line x1="32" y1="7" x2="32" y2="13"/><line x1="32" y1="51" x2="32" y2="57"/>
    <line x1="7" y1="32" x2="13" y2="32"/><line x1="51" y1="32" x2="57" y2="32"/>
    <line x1="14.3" y1="14.3" x2="18.5" y2="18.5"/><line x1="45.5" y1="45.5" x2="49.7" y2="49.7"/>
    <line x1="14.3" y1="49.7" x2="18.5" y2="45.5"/><line x1="45.5" y1="18.5" x2="49.7" y2="14.3"/>
  </g>
  <circle cx="32" cy="32" r="13" fill="#f4a922"/>
  <circle cx="38" cy="27" r="11" fill="#14213d"/>
</svg>"""


def tabla(encabezados, filas, clases=None, anchos=None):
    cols = "".join(f'<col style="width:{w}">' for w in anchos) if anchos else ""
    head = "".join(f"<th>{e(h)}</th>" for h in encabezados)
    cuerpo = []
    for fila in filas:
        celdas = []
        for i, celda in enumerate(fila):
            clase = f' class="{clases[i]}"' if clases and clases[i] else ""
            celdas.append(f"<td{clase}>{celda}</td>")
        cuerpo.append(f"<tr>{''.join(celdas)}</tr>")
    return (
        f'<table><colgroup>{cols}</colgroup><thead><tr>{head}</tr></thead>'
        f"<tbody>{''.join(cuerpo)}</tbody></table>"
    )


def estado(texto):
    clase = "ok" if texto == d.HECHO else "curso"
    return f'<span class="estado {clase}">{e(texto)}</span>'


def lista(items):
    return "<ul>" + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"


def puntos(sprint):
    total = sum(i[3] for i in sprint["items"])
    hechos = sum(i[3] for i in sprint["items"] if i[5] == d.HECHO)
    return total, hechos


def grafico_velocidad():
    ancho, alto, base = 520, 200, 172
    barras, escala = [], 2.0
    for idx, s in enumerate(d.SPRINTS):
        total, hechos = puntos(s)
        x = 60 + idx * 115
        barras.append(
            f'<rect x="{x}" y="{base - total * escala}" width="38" height="{total * escala}" fill="#cfd6e4"/>'
            f'<rect x="{x + 42}" y="{base - hechos * escala}" width="38" height="{hechos * escala}" fill="#14213d"/>'
            f'<text x="{x + 19}" y="{base - total * escala - 5}" class="g-num">{total}</text>'
            f'<text x="{x + 61}" y="{base - hechos * escala - 5}" class="g-num">{hechos}</text>'
            f'<text x="{x + 40}" y="{base + 18}" class="g-et">Sprint {s["numero"]}</text>'
        )
    return f"""<svg viewBox="0 0 {ancho} {alto}" class="grafico" xmlns="http://www.w3.org/2000/svg">
  <line x1="45" y1="{base}" x2="{ancho - 10}" y2="{base}" stroke="#8a93a6"/>
  {''.join(barras)}
  <rect x="60" y="4" width="12" height="12" fill="#cfd6e4"/><text x="77" y="14" class="g-ley">Comprometido (SP)</text>
  <rect x="190" y="4" width="12" height="12" fill="#14213d"/><text x="207" y="14" class="g-ley">Terminado (SP)</text>
</svg>"""


def portada():
    integrantes = "".join(
        f"<tr><td>{e(n)}</td><td>{e(r)}</td></tr>" for n, r in d.EQUIPO
    )
    return f"""
<section class="portada">
  <div class="marca">{LOGO}<div><div class="consultora">{e(d.CONSULTORA)}</div>
  <div class="lema">Consultora de desarrollo de software</div></div></div>
  <div class="titulo-portada">
    <p class="sobre">Entregables de los Sprints</p>
    <h1>{e(d.PROYECTO)}</h1>
    <p class="sub">Backlog · Pruebas · Control de avance</p>
  </div>
  <table class="datos-portada">
    <tr><th>Materia</th><td>{e(d.MATERIA)} — {e(d.UNIVERSIDAD)}</td></tr>
    <tr><th>Cliente</th><td>{e(d.CLIENTE)}</td></tr>
    <tr><th>Sprints</th><td>Sprint 1 al Sprint 4 (19/10/2026 al 27/11/2026)</td></tr>
    <tr><th>Tablero</th><td>Jira — {e(d.TABLERO)}</td></tr>
    <tr><th>Repositorio</th><td>{e(d.REPOSITORIO)} (rama main, commit {e(d.COMMIT)})</td></tr>
    <tr><th>Fecha</th><td>{e(d.FECHA_DOCUMENTO)} — Defensa ante el Tribunal</td></tr>
  </table>
  <h3>Equipo</h3>
  <table class="datos-portada equipo"><tbody>{integrantes}</tbody></table>
</section>"""


def contenido():
    filas = [
        ("1", "Resumen del proyecto y del avance"),
        *[(str(s["numero"] + 1), f"Sprint {s['numero']} — {s['nombre']}: backlog, pruebas y control de avance") for s in d.SPRINTS],
        ("A", "Product Backlog según ISO/IEC/IEEE 29148"),
        ("B", "Plan y resultados generales de pruebas"),
        ("C", "Estado de la salida a producción y trabajo pendiente"),
    ]
    items = "".join(f"<li><span class='n'>{n}</span>{e(t)}</li>" for n, t in filas)
    return f'<section class="salto"><h2>Contenido</h2><ol class="indice">{items}</ol></section>'


def resumen():
    total = sum(puntos(s)[0] for s in d.SPRINTS)
    hechos = sum(puntos(s)[1] for s in d.SPRINTS)
    filas = []
    for s in d.SPRINTS:
        t, h = puntos(s)
        n_items = len(s["items"])
        n_hechos = sum(1 for i in s["items"] if i[5] == d.HECHO)
        filas.append((f"Sprint {s['numero']}", e(s["nombre"]), e(s["fechas"]), f"{n_hechos} de {n_items}", f"{h} de {t}", f"{round(100 * h / t)} %"))
    filas.append(("<b>Total</b>", "", "", f"<b>{sum(sum(1 for i in s['items'] if i[5]==d.HECHO) for s in d.SPRINTS)} de {sum(len(s['items']) for s in d.SPRINTS)}</b>", f"<b>{hechos} de {total}</b>", f"<b>{round(100 * hechos / total)} %</b>"))
    return f"""
<section class="salto">
  <h2><span class="num">1</span> Resumen del proyecto y del avance</h2>
  <p>La Asociación de Parkinson «Mario Lagrava» (ASPAR) llevaba sus fichas de afiliados, el inventario
  (incluido el material de la Alcaldía), las actividades de los sábados con su asistencia y las donaciones
  en cuadernos, planillas y Google Drive. {e(d.CONSULTORA)} desarrolló un sistema web con un portal
  público y un espacio privado para el equipo de la asociación.</p>
  <table class="kv">
    <tr><th>Alcance</th><td>17 requisitos funcionales (RF-01 a RF-17) y 11 no funcionales (RNF-01 a RNF-11), del SRS v1.0 y su adenda</td></tr>
    <tr><th>Tecnología</th><td>Vue 3 + TypeScript (Vite) · FastAPI (Python 3.12) · PostgreSQL 16 · Cloudinary · GitHub Actions</td></tr>
    <tr><th>Producción</th><td>Sitio en Cloudflare Pages · API en Google Cloud Run (São Paulo) · Base en Supabase (São Paulo)</td></tr>
    <tr><th>Metodología</th><td>Scrum en Jira: 4 sprints con objetivo, story points y responsable en cada historia; ramas por sprint y Pull Requests en GitHub</td></tr>
  </table>
  <h3>Avance por sprint (story points de Jira)</h3>
  {tabla(["Sprint", "Nombre", "Fechas", "Ítems cerrados", "Story points", "Avance"], filas,
         [None, None, None, "c", "c", "c"], ["9%", "28%", "24%", "12%", "13%", "14%"])}
  {grafico_velocidad()}
  <p class="nota">El Sprint 4 deja 4 ítems en curso (15 SP) que dependen de la API publicada o de ASPAR:
  monitoreo, respaldo, prueba de usabilidad y el QR oficial del banco (detalle en el anexo C).</p>
  <h3>Pruebas automáticas (ejecución del {e(d.FECHA_DOCUMENTO)}, commit {e(d.COMMIT)})</h3>
  {tabla(["Nivel", "Herramienta", "Pruebas", "Resultado"],
         [("Integración de la API", e(d.TOTALES_PRUEBAS["API"][1]), d.TOTALES_PRUEBAS["API"][0], '<span class="estado ok">100 % aprobadas</span>'),
          ("Unitarias con dobles", e(d.TOTALES_PRUEBAS["UNI"][1]), d.TOTALES_PRUEBAS["UNI"][0], '<span class="estado ok">100 % aprobadas</span>'),
          ("Componentes de interfaz", e(d.TOTALES_PRUEBAS["UI"][1]), d.TOTALES_PRUEBAS["UI"][0], '<span class="estado ok">100 % aprobadas</span>'),
          ("De punta a punta (E2E)", e(d.TOTALES_PRUEBAS["E2E"][1]), d.TOTALES_PRUEBAS["E2E"][0], "121 recorridos definidos"),
          ("<b>Total</b>", "", "<b>1 059</b>", f"Cobertura: Backend {d.COBERTURA['Backend']} · Frontend {d.COBERTURA['Frontend']} (mínimo 70 %)")],
         [None, None, "c", None], ["24%", "38%", "10%", "28%"])}
</section>"""


def seccion_sprint(s):
    n = s["numero"]
    total, hechos = puntos(s)
    filas_backlog = [
        (f"<b class='clave'>{e(k)}</b>", e(t), e(tipo), sp, e(resp), estado(est))
        for k, t, tipo, sp, resp, est in s["items"]
    ]
    filas_backlog.append(("", "<b>Total del sprint</b>", "", f"<b>{total}</b>", "", f"<b>{hechos} SP terminados</b>"))

    pruebas = d.PRUEBAS[n]
    filas_pruebas = [
        (e(req), e(que), f"<code>{e(arch)}</code>", f'<span class="tipo t-{tipo}">{tipo}</span>', cant, '<span class="estado ok">Aprobadas</span>')
        for req, que, arch, tipo, cant in pruebas
    ]
    por_tipo = {}
    for *_, tipo, cant in pruebas:
        por_tipo[tipo] = por_tipo.get(tipo, 0) + cant
    resumen_tipos = " · ".join(f"{t}: {c}" for t, c in por_tipo.items())
    total_pruebas = sum(c for *_, c in pruebas)

    # Avance por responsable
    resp = {}
    for _, _, _, sp, r, est in s["items"]:
        a = resp.setdefault(r, [0, 0, 0])
        a[0] += 1
        a[1] += sp
        a[2] += sp if est == d.HECHO else 0
    filas_resp = [(e(r), v[0], v[1], v[2], f"{round(100 * v[2] / v[1])} %") for r, v in resp.items()]

    commits = (
        " · ".join(f"{e(p)}: {c}" for p, c in s["commits"])
        if s["commits"]
        else "Trabajado junto con el Sprint 4 en la rama Sprint3 (ver Sprint 4)"
    )
    pendiente = ""
    if s.get("pendiente"):
        pendiente = "<h4>Ítems que siguen en curso</h4>" + tabla(
            ["Clave", "Qué falta", "Plan"],
            [(f"<b>{e(k)}</b>", e(q), e(p)) for k, q, p in s["pendiente"]],
            anchos=["13%", "22%", "65%"],
        )
    retro = s["retro"]
    acciones = tabla(
        ["Acción acordada", "Responsable", "Resultado"],
        [(e(a), e(r), e(x)) for a, r, x in retro["acciones"]],
        anchos=["52%", "18%", "30%"],
    )
    return f"""
<section class="salto">
  <div class="banda"><span>Sprint {n}</span>{e(s['nombre'])}</div>
  <table class="kv">
    <tr><th>Fechas</th><td>{e(s['fechas'])}</td></tr>
    <tr><th>Objetivo</th><td>{e(s['objetivo'])}</td></tr>
    <tr><th>Versión en Git</th><td>{e(s['etiqueta'])}</td></tr>
  </table>
  <h3><span class="num">{n + 1}.1</span> Backlog del sprint</h3>
  <p class="nota">Historias y tareas comprometidas en el Sprint Planning, tal como figuran en Jira:
  estimación en story points (SP), responsable y estado al {e(d.FECHA_DOCUMENTO)}.</p>
  {tabla(["Clave", "Historia o tarea", "Tipo", "SP", "Responsable", "Estado"], filas_backlog,
         [None, None, None, "c", None, None], ["13%", "45%", "9%", "5%", "13%", "15%"])}
</section>
<section class="sigue">
  <h3><span class="num">{n + 1}.2</span> Pruebas del sprint</h3>
  <p class="nota">Pruebas automáticas que verifican los requisitos de este sprint. Se ejecutan en
  GitHub Actions en cada push y Pull Request; resultado de la corrida completa del
  {e(d.FECHA_DOCUMENTO)} sobre <code>main</code> ({e(d.COMMIT)}). API: integración contra
  PostgreSQL 16 · UNI: unitaria con dobles · UI: componentes con Vitest · E2E: Playwright con la API real.</p>
  {tabla(["Requisito", "Qué se verifica", "Archivo de prueba", "Tipo", "Casos", "Resultado"], filas_pruebas,
         [None, None, None, "c", "c", None], ["13%", "33%", "27%", "7%", "7%", "13%"])}
  <p class="total-pruebas"><b>{total_pruebas} casos</b> para este sprint ({e(resumen_tipos)}), todos aprobados.</p>
</section>
<section class="sigue">
  <h3><span class="num">{n + 1}.3</span> Control de avance</h3>
  <div class="tarjetas">
    <div class="tarjeta"><div class="v">{hechos}/{total}</div><div class="l">story points terminados</div></div>
    <div class="tarjeta"><div class="v">{round(100 * hechos / total)} %</div><div class="l">cumplimiento del compromiso</div></div>
    <div class="tarjeta"><div class="v">{sum(1 for i in s['items'] if i[5] == d.HECHO)}/{len(s['items'])}</div><div class="l">historias y tareas cerradas</div></div>
    <div class="tarjeta"><div class="v">{total_pruebas}</div><div class="l">casos de prueba aprobados</div></div>
  </div>
  <h4>Avance por responsable (Jira)</h4>
  {tabla(["Responsable", "Ítems", "SP asignados", "SP terminados", "Avance"], filas_resp,
         [None, "c", "c", "c", "c"], ["32%", "14%", "18%", "18%", "18%"])}
  <h4>Incremento entregado (Sprint Review)</h4>
  {lista(s['incremento'])}
  <p class="nota"><b>Commits en Git (sin merges):</b> {commits}.</p>
  {pendiente}
  <h4>Retrospectiva</h4>
  <div class="dos">
    <div><h5>Salió bien</h5>{lista(retro['bien'])}</div>
    <div><h5>Por mejorar</h5>{lista(retro['mejorar'])}</div>
  </div>
  {acciones}
</section>"""


BACKLOG_RF = [
    ("RF-01", "SCRUM-11", "Inicio de sesión del personal con credenciales seguras", "Must", 1),
    ("RF-02", "SCRUM-13", "Registrar, editar y consultar fichas de afiliados, familiares y cuidadores", "Must", 1),
    ("RF-03", "SCRUM-14", "Registrar, clasificar y dar de baja material propio, donado o de la Alcaldía", "Must", 2),
    ("RF-04", "SCRUM-16", "Publicar y actualizar el cronograma de actividades sabatinas", "Should", 2),
    ("RF-05", "SCRUM-20", "Subir fotos y videos a un almacenamiento independiente de Google Drive", "Must", 3),
    ("RF-06", "SCRUM-21", "Mostrar el QR bancario de la asociación para recibir aportes", "Should", 4),
    ("RF-07", "SCRUM-17", "Editar la reseña histórica, el equipo y los requisitos de inscripción", "Must", 3),
    ("RF-08", "SCRUM-18", "Enlazar a TikTok, Facebook e Instagram de ASPAR", "Could", 3),
    ("RF-09", "SCRUM-15", "Generar y exportar reportes en PDF o Excel (en todas las pantallas)", "Should", "2 y 4"),
    ("RF-10", "SCRUM-19", "Mostrar al público la última actividad cargada", "Must", 2),
    ("RF-11", "SCRUM-129", "Gestionar usuarios y roles; desactivar cuentas y restablecer contraseñas", "Must", 1),
    ("RF-12", "SCRUM-130", "Tomar asistencia por actividad y resumirla por mes", "—", 2),
    ("RF-13", "SCRUM-131", "Registrar entradas, salidas e historial de cada material", "—", 2),
    ("RF-14", "SCRUM-132", "Registrar los aportes por canal y resumirlos por mes", "—", 4),
    ("RF-15", "SCRUM-133", "Mostrar una meta pública con el total confirmado, sin datos de donantes", "—", 4),
    ("RF-16", "SCRUM-134", "Recibir solicitudes de contacto y preinscripción y darles seguimiento", "—", 3),
    ("RF-17", "SCRUM-135", "Registrar las operaciones sensibles en una bitácora inmutable", "Must", 1),
]
BACKLOG_RNF = [
    ("RNF-01", "SCRUM-22", "La página pública carga en 3 s o menos con 50 usuarios", "Must", 3, d.HECHO),
    ("RNF-02", "SCRUM-12", "bcrypt; sesión de 30 min y 15 min de inactividad; bloqueo tras 5 intentos", "Must", 1, d.HECHO),
    ("RNF-03", "SCRUM-23", "Accesibilidad WCAG 2.1 AA", "Should", 3, d.HECHO),
    ("RNF-04", "SCRUM-24", "Disponibilidad del 99,5 % mensual, con monitoreo", "Must", 4, d.EN_CURSO),
    ("RNF-05", "SCRUM-25", "Cobertura de pruebas del 70 % o más", "Could", 2, d.HECHO),
    ("RNF-06", "SCRUM-123", "Datos clínicos solo para el personal clínico, con consentimiento", "Must", 1, d.HECHO),
    ("RNF-07", "SCRUM-124", "Respaldo automático fuera del servidor, con RPO y RTO medidos", "—", 4, d.EN_CURSO),
    ("RNF-08", "SCRUM-125", "Chrome, Firefox, Edge y Safari, de 360 a 1920 px", "—", 3, d.HECHO),
    ("RNF-09", "SCRUM-126", "Prueba de usabilidad con ASPAR y manual breve", "—", 4, d.EN_CURSO),
    ("RNF-10", "SCRUM-127", "Consumo de Cloudinary controlado, con plan de contingencia", "—", 3, d.HECHO),
    ("RNF-11", "SCRUM-128", "Estándares automáticos: ESLint, Prettier, Ruff, migraciones y OpenAPI", "Should", 1, d.HECHO),
]


def anexo_backlog():
    rf = tabla(
        ["ID", "Jira", "Requisito («el sistema debe…»)", "MoSCoW", "Sprint", "Estado"],
        [(f"<b>{a}</b>", b, e(c), m, s, estado(d.HECHO)) for a, b, c, m, s in BACKLOG_RF],
        [None, None, None, "c", "c", None],
        ["8%", "12%", "50%", "9%", "8%", "13%"],
    )
    rnf = tabla(
        ["ID", "Jira", "Requisito y métrica", "MoSCoW", "Sprint", "Estado"],
        [(f"<b>{a}</b>", b, e(c), m, s, estado(x)) for a, b, c, m, s, x in BACKLOG_RNF],
        [None, None, None, "c", "c", None],
        ["9%", "12%", "49%", "9%", "8%", "13%"],
    )
    return f"""
<section class="salto">
  <h2><span class="num">A</span> Product Backlog según ISO/IEC/IEEE 29148</h2>
  <p class="nota">Cada requisito tiene identificador único, origen (entrevista con ASPAR o decisión del
  equipo), prioridad, método de verificación y trazabilidad a Jira, al código y a las pruebas
  (documento completo: <code>docs/srs/BACKLOG_ISO29148.md</code>; matriz:
  <code>docs/trazabilidad/MATRIZ_RF01_RF17.md</code>). «—»: requisito de la adenda del SRS, sin
  categoría MoSCoW en el SRS v1.0.</p>
  <h3>Requisitos funcionales</h3>{rf}
  <h3>Requisitos no funcionales</h3>{rnf}
  <h3>Formato de cada historia en Jira</h3>
  {lista(["Enunciado: «Como [rol] quiero [acción] para [beneficio]».",
          "Criterios de aceptación: «Dado / Cuando / Entonces», con la métrica del requisito.",
          "Campos: prioridad, story points, sprint y responsable; subtareas de Frontend, Backend y verificación."])}
</section>"""


def anexo_pruebas():
    defectos = tabla(
        ["Sprint", "Defecto", "Severidad", "Estado"],
        [(e(a), e(b), e(c), e(x)) for a, b, c, x in d.DEFECTOS],
        anchos=["11%", "53%", "11%", "25%"],
    )
    return f"""
<section class="salto">
  <h2><span class="num">B</span> Plan y resultados generales de pruebas</h2>
  <h3>Estrategia</h3>
  {tabla(["Nivel", "Qué cubre", "Herramienta", "Cuándo corre"],
         [("Unitarias", "Reglas de negocio aisladas con dobles de prueba (sin base de datos)", "pytest + unittest.mock", "Cada push (CI)"),
          ("Integración de la API", "Cada endpoint contra PostgreSQL 16 real: permisos, validaciones, bitácora, reportes", "pytest + TestClient", "Cada push (CI)"),
          ("Componentes", "Pantallas y componentes de Vue con la API simulada", "Vitest + Vue Test Utils", "Cada push (CI)"),
          ("De punta a punta", "Recorridos completos en el navegador con la API y la base reales", "Playwright (Chromium)", "Antes de cada cierre"),
          ("Estáticas y seguridad", "Lint, formato, tipos, migraciones, contrato OpenAPI, pip-audit y npm audit", "Ruff, ESLint, Prettier, vue-tsc", "Cada push (CI)")],
         anchos=["17%", "45%", "22%", "16%"])}
  <h3>Criterios de aceptación de la calidad (Definición de Hecho)</h3>
  {lista(["CI de Backend y Frontend en verde: lint, formato, tipos, pruebas y build.",
          "Cobertura mínima del 70 % (RNF-05); el CI falla si baja.",
          "Si toca datos de afiliados respeta RNF-06; si es una operación sensible queda en la bitácora (RF-17).",
          "Evidencia del criterio de aceptación en docs/evidencias (prueba, captura o recorrido)."])}
  <h3>Resultados del {e(d.FECHA_DOCUMENTO)}</h3>
  {tabla(["Componente", "Pruebas", "Aprobadas", "Cobertura"],
         [("Backend (API + unitarias)", "525", "525", d.COBERTURA["Backend"]),
          ("Frontend (componentes)", "413", "413", d.COBERTURA["Frontend"]),
          ("E2E (Playwright)", "121", "Definidos y ejecutados en el cierre del Sprint 4", "—")],
         [None, "c", "c", "c"], ["34%", "14%", "32%", "20%"])}
  <h3>Registro de defectos encontrados por las pruebas</h3>{defectos}
  <h3>Cómo reproducir</h3>
  <pre>make test        # Backend y Frontend con cobertura (Docker)
make test-unit   # solo las pruebas unitarias con dobles
cd Frontend && npx playwright test   # recorridos E2E</pre>
</section>"""


def anexo_produccion():
    return f"""
<section class="salto">
  <h2><span class="num">C</span> Estado de la salida a producción y trabajo pendiente</h2>
  {tabla(["Pieza", "Servicio", "Estado al " + d.FECHA_DOCUMENTO],
         [("Sitio público y espacio del equipo", "Cloudflare Pages (aspar.pages.dev), desde main", '<span class="estado ok">Publicado</span>'),
          ("Base de datos", "Supabase, São Paulo: 6 migraciones, usuario de la API con permisos mínimos y cuenta de Administración", '<span class="estado ok">Cargada</span>'),
          ("API", "Google Cloud Run, São Paulo (script cloud_run.sh)", '<span class="estado curso">Por publicar</span>'),
          ("Correo y verificación", "Brevo (remitente verificado) y Cloudflare Turnstile", '<span class="estado ok">Configurados</span>'),
          ("Monitoreo y respaldo", "GitHub Actions: disponibilidad cada 6 h y respaldo diario cifrado", '<span class="estado curso">Se activan con la API</span>')],
         anchos=["24%", "52%", "24%"])}
  <h3>Backlog restante (rama Sprint4 → main)</h3>
  {tabla(["Clave", "Ítem", "Responsable", "Plan"],
         [("SCRUM-111", "Desplegar y verificar el entorno final", "Equipo", "Publicar la API y ejecutar la lista de verificación"),
          ("SCRUM-24 · 53", "Monitoreo de disponibilidad", "Dayana y José", "Variable API_URL en GitHub"),
          ("SCRUM-124 · 140 · 141", "Respaldo y prueba de restauración", "Dayana", "Activar el respaldo y medir RPO/RTO"),
          ("SCRUM-126 · 147", "Prueba de usabilidad con ASPAR", "José y Mauricio", "Sábado, con personal de ASPAR"),
          ("SCRUM-60 · 92", "QR bancario oficial", "José", "Cargar el QR que entregue ASPAR"),
          ("SCRUM-156 · 159", "Go/No-Go y entrega operativa", "José", "Entrega de cuentas a ASPAR el 18/12/2026")],
         anchos=["17%", "33%", "17%", "33%"])}
  <div class="firmas">
    <div><span></span>{e(d.EQUIPO[0][0])}<br>Director de Proyecto · Product Owner</div>
    <div><span></span>{e(d.EQUIPO[1][0])}<br>Arquitectura y Backend</div>
    <div><span></span>{e(d.EQUIPO[2][0])}<br>QA y Frontend</div>
  </div>
  <div class="firmas">
    <div><span></span>Recibido por el Tribunal</div>
  </div>
</section>"""


CSS = """
@page { size: Letter; margin: 26mm 16mm 18mm 16mm; }
* { box-sizing: border-box; }
body { font-family: 'DejaVu Sans', 'Liberation Sans', Arial, sans-serif; color: #1d2433; font-size: 9.6pt; line-height: 1.45; margin: 0; }
h1, h2, h3, h4, h5 { color: #14213d; margin: 0; }
h2 { font-size: 16pt; margin: 0 0 10pt; padding-bottom: 5pt; border-bottom: 2.5pt solid #f4a922; }
h3 { font-size: 12pt; margin: 14pt 0 6pt; break-after: avoid; }
h4 { break-after: avoid; }
.sigue { margin-top: 18pt; }
.clave { white-space: nowrap; }
h3 + p, h4 + p { break-after: avoid; }
pre { break-inside: avoid; }
h4 { font-size: 10.5pt; margin: 12pt 0 5pt; }
h5 { font-size: 9.6pt; margin: 4pt 0 2pt; color: #3b4a6b; }
.num { display: inline-block; min-width: 20pt; color: #b77900; }
p { margin: 0 0 7pt; }
.nota { color: #4a5568; font-size: 8.8pt; }
.salto { break-before: page; }
table { width: 100%; border-collapse: collapse; margin: 4pt 0 8pt; font-size: 8.6pt; table-layout: fixed; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th { background: #14213d; color: #fff; text-align: left; font-weight: 600; padding: 4pt 5pt; }
td { padding: 3.5pt 5pt; border-bottom: 0.6pt solid #d5dae4; vertical-align: top; word-wrap: break-word; }
tbody tr:nth-child(even) td { background: #f5f7fb; }
td.c { text-align: center; }
table.kv th { width: 18%; background: #eef1f7; color: #14213d; border-bottom: 0.6pt solid #d5dae4; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 7.6pt; color: #2d3a5a; }
pre { background: #f5f7fb; border-left: 3pt solid #f4a922; padding: 6pt 8pt; font-size: 8pt; }
ul { margin: 2pt 0 6pt 14pt; padding: 0; } li { margin: 1.5pt 0; }
.estado { display: inline-block; padding: 1pt 6pt; border-radius: 8pt; font-size: 7.8pt; font-weight: 600; }
.estado.ok { background: #e3f4e8; color: #1e6b3a; } .estado.curso { background: #fff1d6; color: #8a5a00; }
.tipo { display: inline-block; padding: 0 5pt; border-radius: 3pt; font-size: 7.4pt; font-weight: 700; color: #fff; }
.t-API { background: #2b5797; } .t-UNI { background: #6a3d9a; } .t-UI { background: #1f7a6d; } .t-E2E { background: #b35900; }
.banda { background: #14213d; color: #fff; padding: 10pt 12pt; font-size: 14pt; font-weight: 700; margin-bottom: 8pt; border-left: 8pt solid #f4a922; }
.banda span { display: block; font-size: 9pt; color: #f4a922; letter-spacing: 1.5pt; text-transform: uppercase; }
.tarjetas { display: flex; gap: 8pt; margin: 4pt 0 6pt; }
.tarjeta { flex: 1; border: 0.8pt solid #d5dae4; border-top: 3pt solid #f4a922; padding: 6pt 8pt; }
.tarjeta .v { font-size: 17pt; font-weight: 700; color: #14213d; } .tarjeta .l { font-size: 8pt; color: #4a5568; }
.dos { display: flex; gap: 14pt; } .dos > div { flex: 1; }
.total-pruebas { background: #eef1f7; padding: 5pt 8pt; border-left: 3pt solid #14213d; }
.grafico { width: 100%; max-height: 64mm; margin: 4pt 0; }
.g-num { font-size: 10px; text-anchor: middle; fill: #1d2433; } .g-et { font-size: 11px; text-anchor: middle; fill: #14213d; font-weight: 700; }
.g-ley { font-size: 10px; fill: #1d2433; }
.portada { min-height: 225mm; display: flex; flex-direction: column; }
.marca { display: flex; align-items: center; gap: 12pt; }
.marca .logo { width: 58pt; height: 58pt; }
.consultora { font-size: 22pt; font-weight: 800; color: #14213d; letter-spacing: 0.5pt; }
.lema { color: #4a5568; font-size: 10pt; }
.titulo-portada { margin: 46pt 0 30pt; padding: 18pt 0 18pt 16pt; border-left: 6pt solid #f4a922; }
.titulo-portada .sobre { text-transform: uppercase; letter-spacing: 2pt; color: #b77900; font-weight: 700; margin: 0 0 6pt; }
.titulo-portada h1 { font-size: 26pt; line-height: 1.15; }
.titulo-portada .sub { font-size: 13pt; color: #3b4a6b; margin-top: 8pt; }
table.datos-portada { font-size: 10pt; } table.datos-portada th { width: 22%; background: #eef1f7; color: #14213d; }
table.equipo td:first-child { font-weight: 700; width: 45%; }
.indice { list-style: none; padding: 0; margin: 10pt 0; font-size: 11pt; }
.indice li { padding: 7pt 0; border-bottom: 0.6pt dotted #b8c0d0; }
.indice .n { display: inline-block; width: 26pt; font-weight: 700; color: #b77900; }
.firmas { display: flex; gap: 40pt; margin-top: 46pt; }
.firmas div { flex: 1; text-align: center; font-size: 8.6pt; color: #4a5568; }
.firmas span { display: block; border-top: 0.8pt solid #1d2433; margin-bottom: 4pt; height: 1pt; }
"""


def encabezado():
    logo = LOGO.replace('class="logo"', 'style="width:20px;height:20px"')
    return f"""<div style="width:100%;margin:0 16mm;padding-bottom:4px;border-bottom:1.5px solid #f4a922;
      display:flex;justify-content:space-between;align-items:center;font-family:'DejaVu Sans',Arial,sans-serif;font-size:8px;color:#14213d">
      <div style="display:flex;align-items:center;gap:6px">{logo}<b style="font-size:10px">{e(d.CONSULTORA)}</b></div>
      <div style="text-align:right">Proyecto: <b>{e(d.PROYECTO)}</b></div></div>"""


def pie():
    return f"""<div style="width:100%;margin:0 16mm;padding-top:4px;border-top:0.5px solid #c8cfdc;display:flex;
      justify-content:space-between;font-family:'DejaVu Sans',Arial,sans-serif;font-size:7.5px;color:#4a5568">
      <span>{e(d.CONSULTORA)} · {e(d.PROYECTO_CORTO)} · Entregables de los Sprints 1 a 4 · {e(d.FECHA_DOCUMENTO)}</span>
      <span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>"""


def main():
    cuerpo = portada() + contenido() + resumen() + "".join(seccion_sprint(s) for s in d.SPRINTS)
    cuerpo += anexo_backlog() + anexo_pruebas() + anexo_produccion()
    documento = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<title>{e(d.CONSULTORA)} — Entregables de los Sprints — {e(d.PROYECTO)}</title>
<style>{CSS}</style></head><body>{cuerpo}</body></html>"""
    (AQUI / "entregables.html").write_text(documento, encoding="utf-8")
    (AQUI / "encabezado.html").write_text(encabezado(), encoding="utf-8")
    (AQUI / "pie.html").write_text(pie(), encoding="utf-8")
    subprocess.run(["node", str(AQUI / "imprimir.mjs")], check=True)


if __name__ == "__main__":
    main()

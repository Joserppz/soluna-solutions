"""Datos de los entregables de los sprints: Jira (proyecto SCRUM), Git y la ejecución de pruebas.

Fuentes:
- Jira: sprints, historias y tareas con story points, responsable y estado (consulta del 04/12/2026).
- Git: commits por integrante con ``git shortlog -sn --no-merges`` entre las etiquetas de cierre.
- Pruebas: ejecución completa sobre ``main`` (commit f1612ee) el 04/12/2026.

Para actualizar el documento, se cambian estos datos y se corre ``python3 generar.py``.
"""

CONSULTORA = "Soluna Solutions"
PROYECTO = "Sistema Web y de Gestión para ASPAR"
PROYECTO_CORTO = "Sistema web ASPAR"
MATERIA = "Ingeniería de Software"
UNIVERSIDAD = "Universidad Católica Boliviana «San Pablo» — La Paz"
CLIENTE = "Asociación de Parkinson «Mario Lagrava» (ASPAR), La Paz"
FECHA_DOCUMENTO = "4 de diciembre de 2026"
COMMIT = "f1612ee"
REPOSITORIO = "github.com/Joserppz/soluna-solutions"
TABLERO = "fundacion-aspar.atlassian.net · proyecto SCRUM"

# Integrantes que firman el documento (portada)
EQUIPO = [
    ("José Fabián Rodríguez Porco", "Director de Proyecto y Analista de Sistemas"),
    ("Dayana Gretel Rojas Valencia", "Arquitecta de Software y Desarrolladora Backend"),
    ("Fabián Mauricio Condorena Lazarte", "Especialista QA y Desarrollador Frontend"),
]

# Nombres cortos para las tablas (tal como figuran en Jira)
J, M, D = "José", "Mauricio", "Dayana"

HECHO, EN_CURSO = "Finalizado", "En curso"

SPRINTS = [
    {
        "numero": 1,
        "nombre": "Arquitectura, base de datos y acceso seguro",
        "fechas": "19/10/2026 al 01/11/2026 (cerrado el 28/10)",
        "objetivo": (
            "Modelo C4 (niveles 1 a 3) con ADR, esquema PostgreSQL normalizado con migraciones "
            "versionadas y el primer incremento de punta a punta: acceso seguro, roles, bitácora y "
            "fichas de afiliados, con integración continua desde el inicio."
        ),
        "etiqueta": "sprint1-final · v1.0",
        "commits": [(J, 47), (M, 25), (D, 19)],
        "items": [
            ("SCRUM-11", "RF-01 — Inicio de sesión del personal", "Historia", 5, D, HECHO),
            ("SCRUM-12", "RNF-02 — Sesiones, tokens y cierre de sesión", "Historia", 3, D, HECHO),
            ("SCRUM-13", "RF-02 — Fichas de afiliados y anamnesis digital", "Historia", 8, D, HECHO),
            ("SCRUM-123", "RNF-06 — Proteger los datos de los afiliados", "Historia", 5, J, HECHO),
            ("SCRUM-128", "RNF-11 — Estándares de código y documentación técnica", "Historia", 3, D, HECHO),
            ("SCRUM-129", "RF-11 — Gestionar usuarios y roles", "Historia", 5, J, HECHO),
            ("SCRUM-135", "RF-17 — Auditoría de operaciones sensibles", "Historia", 5, D, HECHO),
            ("SCRUM-57", "Revisar aceptación y evidencias del Sprint 1", "Tarea", 3, J, HECHO),
            ("SCRUM-58", "Integración de punta a punta: login y afiliados", "Tarea", 5, M, HECHO),
            ("SCRUM-59", "README, entorno y archivo .env.example", "Tarea", 1, J, HECHO),
            ("SCRUM-61", "CI/CD: pipeline, lint y pruebas automáticas", "Tarea", 3, J, HECHO),
            ("SCRUM-64", "Arquitectura C4, modelo de datos y migraciones", "Tarea", 5, D, HECHO),
            ("SCRUM-65", "Flujo de Git: ramas, commits y Pull Requests", "Tarea", 2, J, HECHO),
            ("SCRUM-122", "Limpieza de incidencias huérfanas del tablero", "Tarea", 1, J, HECHO),
            ("SCRUM-136", "Trazabilidad de requisitos, arquitectura y pruebas", "Tarea", 2, J, HECHO),
            ("SCRUM-155", "Revisar calendario y capacidad de los sprints", "Tarea", 1, J, HECHO),
            ("SCRUM-190", "Modelar los procesos principales con BPMN 2.0", "Tarea", 3, J, HECHO),
            ("SCRUM-191", "Wireframes y flujos de las pantallas principales", "Tarea", 3, M, HECHO),
        ],
        "incremento": [
            "Inicio de sesión del personal con bloqueo tras 5 intentos fallidos y contraseñas con bcrypt.",
            "Sesión en cookies seguras con expiración (30 min) y cierre por inactividad (15 min).",
            "Fichas de afiliados con anamnesis; los datos clínicos solo los ve el personal autorizado.",
            "Usuarios con roles y permisos; bitácora inmutable de operaciones sensibles.",
            "Arquitectura C4, ADR-001 a ADR-010, BPMN, wireframes y migraciones versionadas.",
            "Integración continua: lint, migraciones sobre base vacía, pruebas y cobertura mínima del 70 %.",
        ],
        "retro": {
            "bien": [
                "El CI funcionó desde el primer incremento.",
                "Las decisiones técnicas quedaron escritas en ADR antes de programar.",
                "La protección de datos clínicos se resolvió en el servidor desde el principio.",
            ],
            "mejorar": [
                "Parte de la documentación seguía describiendo React cuando el equipo ya usaba Vue 3.",
                "La planificación inicial tenía más alcance del que cabía en las fechas reales.",
            ],
            "acciones": [
                ("Una sola matriz de trazabilidad requisito → historia → código → prueba", J, "Hecho (SCRUM-136)"),
                ("Redibujar el C4 y el modelo E-R a partir del código vigente", D, "Hecho (SCRUM-64)"),
                ("Generar el contrato OpenAPI desde el código y validarlo en el CI", f"{D} y {M}", "Hecho (ADR-013)"),
            ],
        },
    },
    {
        "numero": 2,
        "nombre": "API REST completa, diseño y Jira",
        "fechas": "01/11/2026 al 16/11/2026",
        "objetivo": (
            "API REST completa por módulos de dominio con contrato OpenAPI, y las pantallas del "
            "equipo de inventario, actividades y asistencia conectadas a ella."
        ),
        "etiqueta": "sprint2-final · v2.0",
        "commits": [(M, 29), (D, 17), (J, 4)],
        "items": [
            ("SCRUM-14", "RF-03 — Registrar y gestionar inventario", "Historia", 8, D, HECHO),
            ("SCRUM-15", "RF-09 — Exportar reportes de inventario", "Historia", 5, D, HECHO),
            ("SCRUM-16", "RF-04 — Publicar y gestionar actividades", "Historia", 5, D, HECHO),
            ("SCRUM-19", "RF-10 — Mostrar el cronograma público actualizado", "Historia", 3, M, HECHO),
            ("SCRUM-25", "RNF-05 — Automatizar pruebas y medir cobertura", "Historia", 5, D, HECHO),
            ("SCRUM-130", "RF-12 — Registrar asistencia a actividades", "Historia", 3, M, HECHO),
            ("SCRUM-131", "RF-13 — Registrar movimientos del inventario", "Historia", 5, D, HECHO),
        ],
        "incremento": [
            "Inventario con entradas, salidas e historial; la Alcaldía en su propia hoja del reporte.",
            "Actividades sabatinas con cupos, asistencia por actividad y resumen mensual.",
            "Cronograma público con la última actividad cargada.",
            "Contrato OpenAPI compartido entre API e interfaz, validado en el CI.",
            "ADR-011 a ADR-014 y matriz de trazabilidad RF-01 a RF-17.",
        ],
        "retro": {
            "bien": [
                "Todos los módulos de la API siguen la misma estructura (router, service, repository).",
                "El contrato OpenAPI evitó que la API y la interfaz se desalinearan.",
            ],
            "mejorar": [
                "Evaluación del 18/11: faltaban el filtro por fechas y los reportes completos.",
                "Varias historias no tenían responsable ni estimación en el tablero.",
                "Algunas pantallas se cerraron sin revisión de otro integrante.",
            ],
            "acciones": [
                ("Filtro por fechas y descarga completa en cada pantalla", "Equipo", "Hecho en el Sprint 4 (ADR-015)"),
                ("Responsable y story points en cada historia y tarea", J, "Hecho en Jira"),
                ("Revisión cruzada de cada pantalla con recorridos E2E", M, "Hecho (121 recorridos)"),
            ],
        },
    },
    {
        "numero": 3,
        "nombre": "Frontend: portal público y multimedia",
        "fechas": "11/11/2026 al 25/11/2026",
        "objetivo": (
            "Portal público y espacio del equipo: galería, contenido institucional, redes, contacto, "
            "preinscripción y cronograma, con rendimiento, accesibilidad y pantallas de 360 a 1920 px "
            "verificados."
        ),
        "etiqueta": "Integrado en la rama Sprint3 (sprint3-final · v3.0)",
        "commits": None,
        "items": [
            ("SCRUM-17", "RF-07 — Editar el contenido institucional", "Historia", 3, D, HECHO),
            ("SCRUM-18", "RF-08 — Enlazar las redes sociales oficiales", "Historia", 1, M, HECHO),
            ("SCRUM-20", "RF-05 — Cargar y publicar fotos y videos", "Historia", 8, D, HECHO),
            ("SCRUM-22", "RNF-01 — Cumplir objetivos de rendimiento", "Historia", 5, M, HECHO),
            ("SCRUM-23", "RNF-03 — Accesibilidad WCAG 2.1 AA", "Historia", 5, M, HECHO),
            ("SCRUM-125", "RNF-08 — Web responsiva y compatibilidad de navegadores", "Historia", 3, M, HECHO),
            ("SCRUM-127", "RNF-10 — Optimizar archivos y controlar la cuota de Cloudinary", "Historia", 3, D, HECHO),
            ("SCRUM-134", "RF-16 — Recibir consultas y preinscripciones", "Historia", 5, M, HECHO),
        ],
        "incremento": [
            "Portal público: inicio, quiénes somos, actividades, galería, apoyo y contacto.",
            "Galería con subida directa a Cloudinary firmada por la API, sin pasar archivos por el servidor.",
            "Contenido institucional editable desde el espacio del equipo, con enlaces a TikTok, Facebook e Instagram.",
            "Formularios de contacto y preinscripción con verificación «no soy un robot» (Turnstile).",
            "Pantallas verificadas de 360 a 1920 px y con criterios de accesibilidad.",
        ],
        "retro": {
            "bien": [
                "El portal y el espacio del equipo comparten los mismos componentes.",
                "Las fotos se suben directo a Cloudinary con firma de la API (ADR-010).",
            ],
            "mejorar": [
                "Se definió tarde la rama de producción y cómo se desplegaba cada parte.",
            ],
            "acciones": [
                ("main como rama de producción y guía de despliegue paso a paso", J, "Hecho (ADR-014)"),
            ],
        },
    },
    {
        "numero": 4,
        "nombre": "Integración, reportes y cierre",
        "fechas": "25/11/2026 al 27/11/2026",
        "objetivo": (
            "Incremento integrado y listo para producción: donaciones con QR bancario y meta pública, "
            "filtro por fechas y reportes en Excel y PDF en cada pantalla (plan de mejora de la "
            "evaluación), diseño final, paquete UML, pruebas unitarias con dobles y 121 recorridos E2E."
        ),
        "etiqueta": "sprint3-final · v3.0 (Pull Request #5 integrado a main)",
        "commits": [(J, 19)],
        "items": [
            ("SCRUM-21", "RF-06 — Donaciones mediante el QR bancario de ASPAR", "Historia", 8, D, HECHO),
            ("SCRUM-132", "RF-14 — Registrar donaciones y resumen mensual", "Historia", 5, D, HECHO),
            ("SCRUM-133", "RF-15 — Meta pública de recaudación", "Historia", 3, M, HECHO),
            ("SCRUM-198", "Plan de mejora — Filtro por fechas y reportes en cada pantalla", "Tarea", 8, J, HECHO),
            ("SCRUM-199", "Reportes en Excel y PDF (se retira el CSV)", "Tarea", 5, J, HECHO),
            ("SCRUM-200", "Diseño final: una descarga por pantalla, calendario y menús flotantes", "Tarea", 5, J, HECHO),
            ("SCRUM-201", "Paquete UML: clases del dominio y diagramas de secuencia", "Tarea", 3, J, HECHO),
            ("SCRUM-202", "Pruebas unitarias de reglas de negocio con dobles de prueba", "Tarea", 3, J, HECHO),
            ("SCRUM-203", "Guía de evaluación, backlog ISO 29148 y registro de sprints", "Tarea", 2, J, HECHO),
            ("SCRUM-62", "Documentar la API y los endpoints implementados", "Tarea", 2, D, HECHO),
            ("SCRUM-110", "Revisión final de UI/UX y diseño responsivo", "Tarea", 3, M, HECHO),
            ("SCRUM-24", "RNF-04 — Supervisar la disponibilidad del servicio", "Historia", 5, D, EN_CURSO),
            ("SCRUM-124", "RNF-07 — Respaldo y recuperación de PostgreSQL", "Historia", 5, D, EN_CURSO),
            ("SCRUM-126", "RNF-09 — Usabilidad del panel y manual del usuario", "Historia", 3, M, EN_CURSO),
            ("SCRUM-60", "Configurar el QR bancario institucional", "Tarea", 2, D, EN_CURSO),
        ],
        "incremento": [
            "Filtro por rango de fechas y «Descargar» en Excel o PDF en las 9 pantallas con listados.",
            "Cada descarga queda en el registro de actividad y en el log con su filtro y sus filas.",
            "Donaciones sin pasarela: QR bancario, registro por canal, resumen mensual y meta pública.",
            "Paquete UML (clases y 4 diagramas de secuencia) y 42 pruebas unitarias con dobles.",
            "Manual de usuario con capturas, monitoreo de disponibilidad y respaldo cifrado preparados.",
            "Base de datos real cargada en Supabase (São Paulo) el 04/12/2026.",
        ],
        "pendiente": [
            ("SCRUM-24", "Monitoreo activo", "Se activa al publicar la API: variable API_URL en GitHub (consulta cada 6 h)"),
            ("SCRUM-124", "Respaldo diario", "Workflow y cifrado listos; se activa con la API en producción"),
            ("SCRUM-126", "Usabilidad con ASPAR", "Manual hecho; falta la sesión con personal de ASPAR (sábado)"),
            ("SCRUM-60", "QR oficial", "La pantalla está lista; falta el QR que entrega el banco de ASPAR"),
        ],
        "retro": {
            "bien": [
                "El plan de mejora de la evaluación quedó completo y cubierto por pruebas de los tres niveles.",
                "El CI detectó a tiempo dos vulnerabilidades en la librería de PDF y se corrigieron antes de integrar.",
                "Se agregaron el paquete UML, las pruebas unitarias con dobles y el manual de usuario.",
            ],
            "mejorar": [
                "La imagen Docker local no se reconstruyó al agregar una dependencia.",
                "La región de la API en la documentación no coincidía con la de la base.",
                "Los commits del cierre se concentraron en una sola persona.",
            ],
            "acciones": [
                ("Reconstruir la imagen (docker compose up --build) al cambiar dependencias", D, "Hecho (README del Backend)"),
                ("Revisar la configuración de despliegue contra los servicios reales", J, "Hecho: API y base en São Paulo"),
                ("Revisión y aprobación cruzada de Pull Requests en el cierre", f"{M} y {D}", "En curso (rama Sprint4)"),
            ],
        },
    },
]

# Pruebas por sprint: (requisito, qué se verifica, archivo, tipo, cantidad)
# Tipo: API = integración contra PostgreSQL 16 · UNI = unitaria con dobles · UI = componente (Vitest) · E2E = Playwright
PRUEBAS = {
    1: [
        ("RF-01", "Login, bloqueo por intentos y mensajes", "test_auth_login.py", "API", 9),
        ("RF-01", "Credenciales, cambio y recuperación de contraseña", "test_auth_credentials.py", "API", 10),
        ("RF-01", "Registro, verificación y aprobación de cuentas", "test_accounts.py", "API", 21),
        ("RNF-02", "Expiración, renovación y cierre de sesión", "test_sessions.py", "API", 9),
        ("RNF-02", "bcrypt, tokens y cookies seguras", "test_security.py", "API", 6),
        ("RF-02", "Alta, edición y consulta de fichas", "test_patients_api.py", "API", 16),
        ("RF-02", "Búsqueda, pestañas y paginación del listado", "test_patients_listing.py", "API", 17),
        ("RF-02", "Reglas del modelo (carnet único, contacto responsable)", "test_patient_model.py", "API", 12),
        ("RNF-06", "Datos clínicos solo con permiso, consentimiento y acceso Activo", "test_patient_privacy.py", "API", 20),
        ("RF-11", "Usuarios: alta, desactivación y restablecimiento", "test_users_api.py", "API", 11),
        ("RF-11", "Roles editables y permisos por rol", "test_roles.py · test_permissions.py", "API", 25),
        ("RF-17", "Bitácora inmutable y visible solo para Administración", "test_audit.py · test_audit_activity.py", "API", 16),
        ("RNF-11", "Migraciones sobre base vacía y checksums", "test_migrations.py", "API", 11),
        ("RNF-11", "Núcleo: errores, logging, middleware y salud", "test_core.py · test_health.py", "API", 28),
        ("RNF-02", "Endurecimiento: cabeceras, CSRF y límites de intentos", "test_hardening.py", "API", 11),
        ("RF-01 · RNF-02", "Pantallas de acceso, sesión y guardias de rutas", "acceso · session · client · guards · useIdleSession", "UI", 62),
        ("RF-02 · RNF-06", "Listado y ficha del afiliado según el rol", "afiliados · fichaAfiliado · patients · validation", "UI", 96),
        ("RF-11 · RF-17", "Cuentas, equipo y permisos, registro de actividad", "cuentas · equipoPermisos · registroActividad · audit · team", "UI", 65),
        ("RF-01 · RF-02 · RF-11 · RF-17", "Recorridos completos con la API real", "acceso · afiliados · ficha-afiliado · cuentas · equipo-permisos · registro-actividad · pantallas-de-acceso", "E2E", 51),
    ],
    2: [
        ("RF-03 · RF-13", "Materiales, entradas, salidas e historial", "test_inventory.py", "API", 15),
        ("RF-04 · RF-10", "Actividades, cupos y cronograma público", "test_schedules.py", "API", 17),
        ("RF-12", "Asistencia por actividad y resumen mensual", "test_attendance.py", "API", 25),
        ("RNF-05", "Paginación común y contrato OpenAPI al día", "test_pagination.py · test_openapi.py", "API", 11),
        ("RF-04", "Resumen del espacio del equipo", "test_dashboard.py", "API", 5),
        ("RF-03 · RF-04 · RF-12", "Pantallas de inventario, actividades y asistencia", "inventario · actividades · asistencia · resumen", "UI", 44),
        ("RNF-05", "Cliente de la API y utilidades", "endpoints · index · ops · format", "UI", 18),
        ("RF-03 · RF-04 · RF-12", "Operación del sábado de punta a punta", "operacion", "E2E", 9),
    ],
    3: [
        ("RF-07 · RF-08", "Contenido institucional y redes sociales", "test_content.py", "API", 15),
        ("RF-05 · RNF-10", "Álbumes, subida firmada y límites de tamaño", "test_media.py", "API", 31),
        ("RF-05", "Adaptadores de Cloudinary, correo, Turnstile y almacenamiento", "test_adapters.py · test_storage_adapter.py", "API", 13),
        ("RF-16", "Consultas y preinscripciones con seguimiento", "test_inquiries.py · test_contacts_evaluations.py", "API", 39),
        ("RF-05 · RF-07 · RF-10", "Galería, contenido y sitio público", "galeria · contenido · sitioPublico", "UI", 34),
        ("RF-16", "Bandeja de solicitudes", "solicitudes", "UI", 8),
        ("RNF-03 · RNF-08", "Componentes, cabecera, widgets y diseño adaptable", "ui · stickyHeader · widgetsExternos · useFitLayout · useToast · scroll", "UI", 36),
        ("RNF-03 · RNF-08", "Accesibilidad y pantallas de 360 a 1920 px", "accesibilidad · pantallas-completas", "E2E", 25),
        ("RF-07 · RF-08 · RF-16", "Portal, sitio y solicitudes de punta a punta", "portal · sitio · solicitudes", "E2E", 20),
    ],
    4: [
        ("RF-06 · RF-14 · RF-15", "QR, registro por canal, resumen y meta pública", "test_donations.py", "API", 31),
        ("RF-09", "Filtro por fechas, Excel y PDF en 9 pantallas", "test_reports.py", "API", 40),
        ("RNF-07", "Respaldo cifrado y scripts de operación", "test_backup.py · test_scripts.py", "API", 19),
        ("RF-02 · RF-03 · RF-12 · RF-14", "Reglas de negocio con dobles (sin base de datos)", "tests/unit (4 archivos)", "UNI", 42),
        ("RF-06 · RF-14 · RF-15", "Pantallas de donaciones y apoyo", "donaciones · apoyo", "UI", 20),
        ("RF-09", "Rango de fechas, calendario y descarga", "reportes · calendario", "UI", 25),
        ("RNF-04", "Proxy del sitio hacia la API y sin modo demo", "proxyApi · sinModoDemo", "UI", 5),
        ("RF-06 · RF-09 · RF-15", "Donaciones, apoyo y reportes de punta a punta", "donaciones · apoyo · reportes", "E2E", 16),
    ],
}

TOTALES_PRUEBAS = {
    "API": (483, "pytest contra PostgreSQL 16"),
    "UNI": (42, "pytest con dobles de prueba, sin base"),
    "UI": (413, "Vitest + Vue Test Utils, 38 archivos"),
    "E2E": (121, "Playwright con la API y la base reales, 16 archivos"),
}
COBERTURA = {"Backend": "97,7 %", "Frontend": "92,7 % de líneas"}

DEFECTOS = [
    ("Sprint 1", "Sesión local con una cuenta bloqueada (SCRUM-88)", "Alta", "Corregido y con prueba"),
    ("Sprint 1", "Login de demostración visible en producción (SCRUM-87)", "Alta", "Corregido: la demo no existe en producción"),
    ("Sprint 4", "fpdf2 2.8.4 con dos vulnerabilidades (detectado por pip-audit en el CI)", "Alta", "Corregido: fpdf2 2.8.9"),
    ("Sprint 4", "Avisos de seguridad en herramientas de desarrollo (cross-spawn, glob)", "Media", "Corregido el 04/12: dependencias actualizadas"),
    ("Sprint 4", "Prueba del PDF intermitente: el lector de las pruebas perdía una página", "Baja", "Corregido el 04/12: lectura por longitud exacta"),
]

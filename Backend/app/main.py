"""API REST del sistema ASPAR (Soluna Solutions) sobre PostgreSQL (Supabase).

Arquitectura modular: cada dominio vive en app/modules/<dominio>/ con su router (HTTP),
service (reglas de negocio), repository (consultas), schemas (DTOs) y models (tablas).
Lo compartido (configuración, base de datos, errores, logs, seguridad) está en app/core/.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.config import settings
from app.core.database import DbSession
from app.core.errors import register_error_handlers
from app.core.logging import RequestContextMiddleware, configure_logging
from app.core.middleware import OriginCheckMiddleware, SecurityHeadersMiddleware
from app.modules.attendance import router as attendance
from app.modules.audit import router as audit
from app.modules.auth import router as auth
from app.modules.auth.cookies import CSRF_HEADER
from app.modules.dashboard import router as dashboard
from app.modules.documents import router as documents
from app.modules.donations import router as donations
from app.modules.evaluations import router as evaluations
from app.modules.inquiries import router as inquiries
from app.modules.institutional import router as institutional
from app.modules.inventory import router as inventory
from app.modules.media import router as media
from app.modules.news import router as news
from app.modules.patients import router as patients
from app.modules.roles import router as roles
from app.modules.schedules import router as schedules
from app.modules.users import router as users

configure_logging(settings.log_level)


def create_app() -> FastAPI:
    # En producción no se publica la documentación interactiva ni el esquema OpenAPI:
    # el contrato vive en docs/api/openapi.json del repositorio.
    docs = (
        {} if not settings.is_prod else {"docs_url": None, "redoc_url": None, "openapi_url": None}
    )
    application = FastAPI(
        title="ASPAR API - Soluna Solutions",
        description=(
            "API RESTful del Sistema Web y de Gestión de la Asociación de Parkinson "
            "Mario Lagrava (ASPAR)"
        ),
        version="1.0.0",
        **docs,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        # El navegador envía las cookies de sesión a la API
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Content-Type", CSRF_HEADER, "X-Request-ID"],
        expose_headers=["X-Request-ID", "Retry-After"],
        max_age=600,
    )
    application.add_middleware(OriginCheckMiddleware)
    application.add_middleware(SecurityHeadersMiddleware, hsts=settings.is_prod)
    # Se agrega al final para envolver a todos: el request_id existe incluso en errores de CORS
    application.add_middleware(RequestContextMiddleware)

    register_error_handlers(application)
    application.include_router(auth.router)
    application.include_router(patients.router)
    application.include_router(documents.router)
    application.include_router(evaluations.router)
    application.include_router(users.router)
    application.include_router(roles.router)
    application.include_router(schedules.router)
    application.include_router(schedules.public_router)
    application.include_router(attendance.router)
    application.include_router(attendance.summary_router)
    application.include_router(attendance.patient_router)
    application.include_router(inventory.router)
    application.include_router(donations.router)
    application.include_router(donations.public_router)
    application.include_router(media.router)
    application.include_router(media.public_router)
    application.include_router(news.router)
    application.include_router(news.public_router)
    application.include_router(institutional.router)
    application.include_router(institutional.public_router)
    application.include_router(inquiries.router)
    application.include_router(inquiries.public_router)
    application.include_router(dashboard.router)
    application.include_router(audit.router)

    @application.get("/api/v1/health", tags=["Sistema"])
    def health() -> dict:
        """Prueba de vida liviana: no consulta la base (la usan Docker y Cloud Run)."""
        return {"status": "ok", "service": "ASPAR API"}

    @application.get("/api/v1/health/db", tags=["Sistema"])
    def health_db(db: DbSession) -> dict:
        """Verifica la conexión con PostgreSQL; si falla responde 503."""
        db.execute(text("select 1"))
        return {"status": "ok", "service": "ASPAR API", "database": "postgresql"}

    return application


app = create_app()

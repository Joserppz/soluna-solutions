"""Noticias del sitio (plan de mejoras para producción, bloque 2).

Una noticia nace en borrador y se publica con su propia acción. Sus fotos y videos
están en un álbum de la galería ligado a ella: en el sitio solo se ven si ese álbum
está publicado, es decir, con los permisos de imagen revisados.
"""

import uuid

from sqlalchemy.orm import Session

from app.core import clock
from app.core.errors import Conflict, NotFound, ValidationError
from app.modules.audit import service as audit_service
from app.modules.auth.dependencies import CurrentUser
from app.modules.news import repository as news_repository
from app.modules.news.models import News
from app.modules.news.schemas import NewsIn, NewsUpdate

NEWS_NOT_FOUND = "Noticia no encontrada."


def _audit(db: Session, current: CurrentUser, news: News, action: str, severity="INFO") -> None:
    audit_service.audit(
        db,
        current,
        category="CONTENIDO",
        severity=severity,
        action=action,
        detail=f"Noticia «{news.title}» ({news.id})",
    )


def get(db: Session, news_id: uuid.UUID) -> News:
    news = news_repository.get(db, news_id)
    if news is None:
        raise NotFound(NEWS_NOT_FOUND)
    return news


def _validate(news: News) -> None:
    if len(news.title.strip()) < 3:
        raise ValidationError("El título de la noticia debe tener al menos 3 caracteres.")


def create(db: Session, data: NewsIn, current: CurrentUser) -> News:
    news = News(title=data.title.strip(), body=data.body.strip(), created_by=current.user.id)
    _validate(news)
    db.add(news)
    db.flush()
    db.refresh(news)
    _audit(db, current, news, "Creación de noticia")
    return news


def update(db: Session, news_id: uuid.UUID, data: NewsUpdate, current: CurrentUser) -> News:
    news = get(db, news_id)
    changes = data.model_dump(exclude_unset=True)
    if "title" in changes and changes["title"] is None:
        raise ValidationError("La noticia necesita un título.")
    for field, value in changes.items():
        setattr(news, field, (value or "").strip())
    _validate(news)
    _audit(db, current, news, "Actualización de noticia")
    db.flush()
    db.refresh(news)
    return news


def publish(db: Session, news_id: uuid.UUID, current: CurrentUser) -> News:
    news = get(db, news_id)
    if news.status == "publicada":
        raise Conflict("La noticia ya está publicada.")
    if not news.body.strip():
        raise ValidationError("Escribe el texto de la noticia antes de publicarla.")
    news.status = "publicada"
    news.published_at = clock.now()
    news.published_by = current.user.id
    _audit(db, current, news, "Publicación de noticia", "WARNING")
    db.flush()
    db.refresh(news)
    return news


def unpublish(db: Session, news_id: uuid.UUID, current: CurrentUser) -> News:
    news = get(db, news_id)
    if news.status != "publicada":
        raise Conflict("La noticia no está publicada.")
    news.status = "borrador"
    _audit(db, current, news, "Noticia quitada del sitio", "WARNING")
    db.flush()
    db.refresh(news)
    return news


def delete(db: Session, news_id: uuid.UUID, current: CurrentUser) -> None:
    """Elimina una noticia en borrador. Su álbum de fotos queda en la galería."""
    news = get(db, news_id)
    if news.status == "publicada":
        raise Conflict("Una noticia publicada no se elimina: quítala del sitio primero.")
    _audit(db, current, news, "Eliminación de noticia", "WARNING")
    db.delete(news)
    db.flush()

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.media.models import MediaAlbum
from app.modules.news.models import News

# Lo que muestra el inicio del sitio: las más recientes
PUBLIC_LIMIT = 12


def list_news(db: Session) -> list[News]:
    """Todas, de la más nueva a la más antigua (por creación)."""
    return list(db.scalars(select(News).order_by(News.created_at.desc(), News.id).limit(500)))


def published(db: Session) -> list[News]:
    query = (
        select(News)
        .where(News.status == "publicada")
        .order_by(News.published_at.desc(), News.id)
        .limit(PUBLIC_LIMIT)
    )
    return list(db.scalars(query))


def get(db: Session, news_id: uuid.UUID) -> News | None:
    return db.get(News, news_id)


def albums_of(db: Session, news_ids: list[uuid.UUID]) -> dict[uuid.UUID, list[MediaAlbum]]:
    """Los álbumes de cada noticia, del más antiguo al más nuevo."""
    found: dict[uuid.UUID, list[MediaAlbum]] = {news_id: [] for news_id in news_ids}
    if not news_ids:
        return found
    query = (
        select(MediaAlbum)
        .where(MediaAlbum.news_id.in_(news_ids))
        .order_by(MediaAlbum.created_at, MediaAlbum.id)
    )
    for album in db.scalars(query):
        found[album.news_id].append(album)
    return found

import uuid

from fastapi import APIRouter, Depends, status

from app.core.database import DbSession
from app.core.schemas import MessageResponse
from app.modules.auth.dependencies import CurrentUser, require_permission
from app.modules.media.models import MediaAlbum
from app.modules.media.schemas import PublicAssetOut
from app.modules.news import repository as news_repository
from app.modules.news import service as news_service
from app.modules.news.models import News
from app.modules.news.schemas import NewsIn, NewsOut, NewsUpdate, PublicNewsOut
from app.modules.users.models import CONTENT_MANAGE

router = APIRouter(prefix="/api/v1/news", tags=["Galería y contenido"])
public_router = APIRouter(prefix="/api/v1/public/news", tags=["Sitio público"])

editors = require_permission(CONTENT_MANAGE)


def _out(news: News, albums: list[MediaAlbum]) -> NewsOut:
    assets = [asset for album in albums for asset in album.assets]
    return NewsOut(
        id=news.id,
        title=news.title,
        body=news.body,
        status=news.status,
        published_at=news.published_at,
        created_at=news.created_at,
        updated_at=news.updated_at,
        album_id=albums[0].id if albums else None,
        photo_count=len(assets),
        photos_published=bool(assets) and all(a.visibility == "publico" for a in albums),
    )


def _one(db: DbSession, news: News) -> NewsOut:
    return _out(news, news_repository.albums_of(db, [news.id])[news.id])


@router.get("", response_model=list[NewsOut], response_model_by_alias=True)
def list_news(db: DbSession, current: CurrentUser = Depends(editors)):
    """Todas las noticias, de la más nueva a la más antigua, con cuántas fotos tienen."""
    items = news_repository.list_news(db)
    albums = news_repository.albums_of(db, [news.id for news in items])
    return [_out(news, albums[news.id]) for news in items]


@router.post(
    "", response_model=NewsOut, response_model_by_alias=True, status_code=status.HTTP_201_CREATED
)
def create_news(payload: NewsIn, db: DbSession, current: CurrentUser = Depends(editors)):
    """Crea una noticia en borrador. Las fotos se agregan a su álbum (POST /media/albums
    con newsId)."""
    return _one(db, news_service.create(db, payload, current))


@router.get("/{news_id}", response_model=NewsOut, response_model_by_alias=True)
def get_news(news_id: uuid.UUID, db: DbSession, current: CurrentUser = Depends(editors)):
    return _one(db, news_service.get(db, news_id))


@router.patch("/{news_id}", response_model=NewsOut, response_model_by_alias=True)
def update_news(
    news_id: uuid.UUID, payload: NewsUpdate, db: DbSession, current: CurrentUser = Depends(editors)
):
    return _one(db, news_service.update(db, news_id, payload, current))


@router.post("/{news_id}/publish", response_model=NewsOut, response_model_by_alias=True)
def publish(news_id: uuid.UUID, db: DbSession, current: CurrentUser = Depends(editors)):
    """Publica la noticia en el sitio. Sus fotos se ven cuando su álbum está publicado."""
    return _one(db, news_service.publish(db, news_id, current))


@router.post("/{news_id}/unpublish", response_model=NewsOut, response_model_by_alias=True)
def unpublish(news_id: uuid.UUID, db: DbSession, current: CurrentUser = Depends(editors)):
    return _one(db, news_service.unpublish(db, news_id, current))


@router.delete("/{news_id}", response_model=MessageResponse)
def delete_news(news_id: uuid.UUID, db: DbSession, current: CurrentUser = Depends(editors)):
    """Elimina una noticia en borrador; su álbum de fotos queda en la galería."""
    news_service.delete(db, news_id, current)
    return MessageResponse(message="Noticia eliminada.")


@public_router.get("", response_model=list[PublicNewsOut], response_model_by_alias=True)
def public_news(db: DbSession):
    """Las noticias publicadas más recientes, con las fotos de sus álbumes publicados."""
    items = news_repository.published(db)
    albums = news_repository.albums_of(db, [news.id for news in items])
    return [
        PublicNewsOut(
            id=news.id,
            title=news.title,
            body=news.body,
            published_at=news.published_at,
            assets=[
                PublicAssetOut(
                    id=asset.id,
                    kind=asset.kind,
                    provider=asset.provider,
                    url=asset.url,
                    thumbnail_url=asset.thumbnail_url,
                    width=asset.width,
                    height=asset.height,
                )
                for album in albums[news.id]
                if album.visibility == "publico"
                for asset in album.assets
            ],
        )
        for news in items
    ]

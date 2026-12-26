"""DTOs de las noticias (camelCase). Texto plano: el sitio lo muestra escapado."""

import datetime as dt
import uuid
from typing import Literal

from pydantic import Field

from app.core.schemas import CamelModel
from app.modules.media.schemas import PublicAssetOut

NewsStatus = Literal["borrador", "publicada"]


class NewsIn(CamelModel):
    title: str = Field(max_length=150)
    body: str = Field(default="", max_length=5000)


class NewsUpdate(CamelModel):
    title: str | None = Field(default=None, max_length=150)
    body: str | None = Field(default=None, max_length=5000)


class NewsOut(CamelModel):
    id: uuid.UUID
    title: str
    body: str
    status: NewsStatus
    published_at: dt.datetime | None
    created_at: dt.datetime
    updated_at: dt.datetime
    # El álbum de sus fotos (si ya tiene), cuántas tiene y si están publicadas
    album_id: uuid.UUID | None
    photo_count: int
    photos_published: bool


class PublicNewsOut(CamelModel):
    id: uuid.UUID
    title: str
    body: str
    published_at: dt.datetime
    # Solo las fotos de álbumes publicados (con los permisos de imagen revisados)
    assets: list[PublicAssetOut]

"""Noticias del sitio: borrador, publicación, fotos en su álbum y lo que ve el sitio."""

from sqlalchemy import select

from app.models import AuditLog, MediaAlbum
from tests.conftest import requires_db

pytestmark = requires_db

URL = "/api/v1/news"
PUBLIC = "/api/v1/public/news"
MEDIA = "/api/v1/media"


def create(client, headers, **changes):
    payload = {"title": "Celebramos fin de año", "body": "Gracias a todas las familias."}
    response = client.post(URL, json=payload | changes, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def test_crear_editar_publicar_y_quitar(client, auth_headers, db_session):
    headers = auth_headers("coordination")
    news = create(client, headers)

    assert news["status"] == "borrador" and news["publishedAt"] is None
    assert (news["albumId"], news["photoCount"]) == (None, 0)
    assert client.get(PUBLIC).json() == []

    edited = client.patch(
        f"{URL}/{news['id']}", json={"title": "  Fin de año en ASPAR  "}, headers=headers
    ).json()
    published = client.post(f"{URL}/{news['id']}/publish", headers=headers)
    public = client.get(PUBLIC).json()

    assert edited["title"] == "Fin de año en ASPAR"
    assert published.status_code == 200, published.text
    assert published.json()["status"] == "publicada"
    assert [n["title"] for n in public] == ["Fin de año en ASPAR"]
    assert public[0]["body"] == "Gracias a todas las familias."

    removed = client.post(f"{URL}/{news['id']}/unpublish", headers=headers)
    assert removed.json()["status"] == "borrador"
    assert client.get(PUBLIC).json() == []
    actions = set(
        db_session.scalars(select(AuditLog.action).where(AuditLog.category == "CONTENIDO"))
    )
    assert {"Creación de noticia", "Publicación de noticia", "Noticia quitada del sitio"} <= actions


def test_validaciones(client, auth_headers):
    headers = auth_headers("coordination")
    short = client.post(URL, json={"title": "Ho"}, headers=headers)
    no_text = create(client, headers, body="")

    publish = client.post(f"{URL}/{no_text['id']}/publish", headers=headers)

    assert short.status_code == 422
    assert publish.status_code == 422
    assert "texto de la noticia" in publish.json()["detail"]


def test_solo_se_elimina_en_borrador(client, auth_headers):
    headers = auth_headers("coordination")
    news = create(client, headers)
    client.post(f"{URL}/{news['id']}/publish", headers=headers)

    blocked = client.delete(f"{URL}/{news['id']}", headers=headers)
    client.post(f"{URL}/{news['id']}/unpublish", headers=headers)
    deleted = client.delete(f"{URL}/{news['id']}", headers=headers)

    assert blocked.status_code == 409
    assert deleted.status_code == 200
    assert client.get(f"{URL}/{news['id']}", headers=headers).status_code == 404


def test_las_fotos_se_ven_solo_con_su_album_publicado(client, auth_headers, db_session):
    headers = auth_headers("coordination")
    news = create(client, headers)
    client.post(f"{URL}/{news['id']}/publish", headers=headers)
    album = client.post(
        f"{MEDIA}/albums",
        json={"title": "Fotos de fin de año", "newsId": news["id"]},
        headers=headers,
    ).json()
    client.post(
        f"{MEDIA}/albums/{album['id']}/videos",
        json={"url": "youtu.be/dQw4w9WgXcQ"},
        headers=headers,
    )

    listed = client.get(URL, headers=headers).json()
    by_news = client.get(f"{MEDIA}/albums", params={"newsId": news["id"]}, headers=headers).json()
    private = client.get(PUBLIC).json()[0]
    client.post(
        f"{MEDIA}/albums/{album['id']}/publish",
        json={"permissionsReviewed": True},
        headers=headers,
    )
    shown = client.get(PUBLIC).json()[0]

    assert album["newsId"] == news["id"]
    assert [a["id"] for a in by_news] == [album["id"]]
    assert listed[0]["albumId"] == album["id"]
    assert listed[0]["photoCount"] == 1 and not listed[0]["photosPublished"]
    assert private["assets"] == []
    assert [a["provider"] for a in shown["assets"]] == ["youtube"]


def test_borrar_la_noticia_deja_el_album_en_la_galeria(client, auth_headers, db_session):
    headers = auth_headers("coordination")
    news = create(client, headers)
    album = client.post(
        f"{MEDIA}/albums",
        json={"title": "Fotos de fin de año", "newsId": news["id"]},
        headers=headers,
    ).json()

    client.delete(f"{URL}/{news['id']}", headers=headers)

    kept = db_session.scalars(select(MediaAlbum).where(MediaAlbum.title == album["title"])).one()
    assert kept.news_id is None


def test_album_de_una_noticia_que_no_existe(client, auth_headers):
    response = client.post(
        f"{MEDIA}/albums",
        json={"title": "Fotos", "newsId": "00000000-0000-0000-0000-000000000000"},
        headers=auth_headers("coordination"),
    )

    assert response.status_code == 404


def test_permisos(client, auth_headers):
    assert client.get(URL, headers=auth_headers("volunteer")).status_code == 403
    assert (
        client.post(
            URL, json={"title": "Hola mundo"}, headers=auth_headers("volunteer")
        ).status_code
        == 403
    )
    assert client.get(PUBLIC).status_code == 200

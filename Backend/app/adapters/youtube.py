"""Videos de la galería en YouTube (ADR-010, plan de mejoras para producción).

El plan gratuito de Cloudinary no alcanza para los videos de ASPAR: se suben al canal
de la asociación como «Oculto» y la galería guarda solo el enlace. Aquí no se llama a
YouTube: se reconoce el identificador del video y se arman sus direcciones.
"""

import re
from urllib.parse import parse_qs, urlparse

# Identificador de un video de YouTube: 11 caracteres
_VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")
_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com"}
_PATH_PREFIXES = ("/shorts/", "/embed/", "/live/", "/v/")


def video_id(url: str) -> str | None:
    """El identificador del video, o None si el enlace no es de un video de YouTube.

    Acepta youtube.com/watch?v=…, youtu.be/…, youtube.com/shorts/…, /embed/… y /live/….
    """
    text = url.strip()
    if "://" not in text:
        text = "https://" + text
    parsed = urlparse(text)
    if parsed.scheme not in ("http", "https"):
        return None
    host = (parsed.hostname or "").lower()
    candidate = None
    if host == "youtu.be":
        candidate = parsed.path.lstrip("/").split("/")[0]
    elif host in _HOSTS:
        if parsed.path == "/watch":
            candidate = (parse_qs(parsed.query).get("v") or [""])[0]
        else:
            for prefix in _PATH_PREFIXES:
                if parsed.path.startswith(prefix):
                    candidate = parsed.path[len(prefix) :].split("/")[0]
    if candidate and _VIDEO_ID.fullmatch(candidate):
        return candidate
    return None


def public_id(video: str) -> str:
    return f"youtube:{video}"


def watch_url(video: str) -> str:
    return f"https://www.youtube.com/watch?v={video}"


def thumbnail_url(video: str) -> str:
    return f"https://i.ytimg.com/vi/{video}/hqdefault.jpg"

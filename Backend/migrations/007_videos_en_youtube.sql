-- =============================================================================
-- ASPAR — Migración 007: los videos de la galería se guardan en YouTube
--
-- El plan gratuito de Cloudinary no alcanza para los videos (1 GB de ancho de banda
-- de video al mes). Los videos nuevos se suben al canal de ASPAR como «Oculto» y la
-- galería guarda solo su enlace; las fotos siguen en Cloudinary. De un video de
-- YouTube no se conoce el tamaño: se registra 0.
-- =============================================================================

alter table public.media_assets
  drop constraint media_assets_provider_check,
  add constraint media_assets_provider_check
    check (provider in ('cloudinary', 'youtube'));

alter table public.media_assets
  drop constraint media_assets_size_bytes_check,
  add constraint media_assets_size_bytes_check
    check (size_bytes > 0 or (provider = 'youtube' and size_bytes = 0));

-- En YouTube solo hay videos
alter table public.media_assets
  add constraint media_assets_youtube_solo_videos
    check (provider <> 'youtube' or kind = 'video');

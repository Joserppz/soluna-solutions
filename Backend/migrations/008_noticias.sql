-- =============================================================================
-- ASPAR — Migración 008: noticias del sitio
--
-- ASPAR publica noticias (avisos, lo que pasó en un encuentro) con fotos y videos.
-- Las fotos de una noticia viven en un álbum de la galería ligado a ella, como las
-- de una actividad: se revisan los permisos de imagen y se publican igual que
-- cualquier álbum. Una noticia nace en borrador.
-- =============================================================================

create table public.news (
  id            uuid primary key default gen_random_uuid(),
  title         text not null check (length(trim(title)) between 3 and 150),
  body          text not null default '' check (length(body) <= 5000),
  status        text not null default 'borrador' check (status in ('borrador', 'publicada')),
  published_at  timestamptz,
  published_by  uuid references public.users (id) on delete set null,
  created_by    uuid references public.users (id) on delete set null,
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now(),
  constraint news_publicada_con_fecha check (status = 'borrador' or published_at is not null)
);

create index news_publicadas_idx on public.news (published_at desc) where status = 'publicada';

create trigger news_updated_at
  before update on public.news
  for each row execute function public.set_updated_at();

-- El álbum de fotos de una noticia (como schedule_id para una actividad)
alter table public.media_albums
  add column news_id uuid references public.news (id) on delete set null;

create index media_albums_news_idx on public.media_albums (news_id) where news_id is not null;

-- Igual que las demás tablas: solo la API entra (ADR-007)
alter table public.news enable row level security;
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'anon') then
    revoke all on public.news from anon, authenticated;
  end if;
end
$$;

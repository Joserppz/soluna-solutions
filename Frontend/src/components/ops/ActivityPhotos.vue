<script setup lang="ts">
/**
 * Fotos del encuentro, dentro de la ventana de la actividad: se suben ahí mismo al
 * álbum de esa actividad. El álbum se crea solo con la primera foto o video, privado;
 * se revisa y se publica desde la galería, como cualquier otro.
 */
import { computed, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'

import type { AlbumOut, ScheduleOut } from '../../api/types'
import { useApi } from '../../composables/useApi'
import { assetCountLabel } from '../../utils/media'
import { dayLabel } from '../../utils/ops'
import AlbumUploader, { type UploadTarget } from '../media/AlbumUploader.vue'
import AppAlert from '../ui/AppAlert.vue'

const props = defineProps<{ schedule: ScheduleOut }>()

const { api } = useApi()
const album = ref<AlbumOut | null>(null)
const loading = ref(true)
const failed = ref(false)

const SHOWN = 6
const count = computed(() => {
  const assets = album.value?.assets ?? []
  const videos = assets.filter((a) => a.kind === 'video').length
  return assetCountLabel(assets.length - videos, videos)
})
const shown = computed(() => (album.value?.assets ?? []).slice(0, SHOWN))
const more = computed(() =>
  Math.max(0, (album.value?.assets.length ?? 0) - SHOWN),
)

/** Nombre del álbum: la actividad y su fecha (hasta 120 caracteres). */
function albumTitle(schedule: ScheduleOut) {
  const day = ` · ${dayLabel(schedule.date)}`
  return schedule.title.slice(0, 120 - day.length).trim() + day
}

async function load(scheduleId: string) {
  loading.value = true
  failed.value = false
  try {
    const [first] = await api.media.albums({ scheduleId })
    const detail = first ? await api.media.album(first.id) : null
    if (props.schedule.id === scheduleId) album.value = detail
  } catch {
    if (props.schedule.id === scheduleId) failed.value = true
  } finally {
    if (props.schedule.id === scheduleId) loading.value = false
  }
}

async function ensureAlbum(): Promise<UploadTarget> {
  if (album.value) return album.value
  album.value = await api.media.createAlbum({
    title: albumTitle(props.schedule),
    scheduleId: props.schedule.id,
  })
  return album.value
}

async function refresh(albumId: string) {
  album.value = await api.media.album(albumId)
}

watch(
  () => props.schedule.id,
  (id) => {
    album.value = null
    void load(id)
  },
  { immediate: true },
)

/** Si una imagen no carga, queda el fondo y no el ícono roto. */
function hideBroken(event: Event) {
  ;(event.target as HTMLElement).style.visibility = 'hidden'
}
</script>

<template>
  <section class="photos" aria-labelledby="fotos-encuentro">
    <header class="photos__head">
      <h3 id="fotos-encuentro">Fotos del encuentro</h3>
      <small v-if="!loading && !failed">{{
        album ? count : 'Todavía no hay fotos'
      }}</small>
    </header>

    <AppAlert v-if="failed" tone="warning">
      No pudimos ver las fotos de esta actividad. Intenta de nuevo en un
      momento.
    </AppAlert>
    <template v-else-if="!loading">
      <ul v-if="shown.length" class="photos__thumbs" aria-label="Fotos subidas">
        <li v-for="asset in shown" :key="asset.id">
          <img
            :src="asset.thumbnailUrl ?? asset.url"
            alt=""
            loading="lazy"
            @error="hideBroken"
          />
          <span v-if="asset.kind === 'video'" aria-hidden="true">▶</span>
        </li>
        <li v-if="more" class="photos__more">+{{ more }}</li>
      </ul>

      <AlbumUploader
        compact
        :album="album"
        :ensure-album="ensureAlbum"
        @changed="refresh"
      />

      <p v-if="album" class="photos__note">
        {{
          album.visibility === 'publico'
            ? 'Publicadas en el sitio.'
            : 'Privadas: se revisan los permisos y se publican desde la galería.'
        }}
        <RouterLink
          :to="{ path: '/equipo/galeria', query: { album: album.id } }"
          >Ir a la galería →</RouterLink
        >
      </p>
    </template>
  </section>
</template>

<style scoped>
.photos {
  display: grid;
  gap: var(--space-3);
  padding-top: var(--space-4);
  border-top: 1px solid var(--color-border);
}

.photos__head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--space-2);
}

.photos__head h3 {
  font-size: var(--text-md);
  font-weight: 600;
}

.photos__head small,
.photos__note {
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}

.photos__note a {
  font-weight: 600;
  color: var(--aspar-guindo);
}

.photos__thumbs {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: var(--space-2);
  margin: 0;
  padding: 0;
  list-style: none;
}

.photos__thumbs li {
  position: relative;
  overflow: hidden;
  aspect-ratio: 1;
  border-radius: var(--radius-sm);
  background: var(--color-surface-sunken);
}

.photos__thumbs img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.photos__thumbs span {
  position: absolute;
  inset: auto auto var(--space-1) var(--space-1);
  color: #fff;
  text-shadow: 0 0 4px rgb(0 0 0 / 60%);
}

.photos__more {
  display: grid;
  place-items: center;
  font-weight: 600;
  color: var(--color-text-muted);
}
</style>

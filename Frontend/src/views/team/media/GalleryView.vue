<script setup lang="ts">
/**
 * Galería (diseño pág. 13): los álbumes (Todos, Publicados, Privados), la subida del
 * álbum elegido y su revisión. Las fotos se comprimen en el navegador y se suben directo
 * a Cloudinary con la firma de la API; los videos se agregan con su enlace de YouTube.
 * Publicar pide revisar los permisos de imagen de quien aparece.
 */
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { isApiError } from '../../../api/errors'
import type { AlbumOut, AlbumSummary } from '../../../api/types'
import AlbumPanel from '../../../components/media/AlbumPanel.vue'
import AlbumUploader from '../../../components/media/AlbumUploader.vue'
import NewAlbumDialog from '../../../components/media/NewAlbumDialog.vue'
import DateRangeFilter from '../../../components/reports/DateRangeFilter.vue'
import ExportMenu, {
  type ExportFormat,
} from '../../../components/reports/ExportMenu.vue'
import AppAlert from '../../../components/ui/AppAlert.vue'
import AppButton from '../../../components/ui/AppButton.vue'
import EmptyState from '../../../components/ui/EmptyState.vue'
import AppTabs, { type TabItem } from '../../../components/ui/AppTabs.vue'
import PageHeader from '../../../components/ui/PageHeader.vue'
import SkeletonBlock from '../../../components/ui/SkeletonBlock.vue'
import StatusBadge from '../../../components/ui/StatusBadge.vue'
import { useApi } from '../../../composables/useApi'
import { useFitLayout } from '../../../composables/useFitLayout'
import { useToast } from '../../../composables/useToast'
import {
  isActive,
  rangeQuery,
  readRange,
  writeRange,
  type DateRangeValue,
} from '../../../utils/dateRange'
type Tab = 'todos' | 'publico' | 'privado'
const TABS: TabItem<Tab>[] = [
  { key: 'todos', label: 'Todos' },
  { key: 'publico', label: 'Publicados' },
  { key: 'privado', label: 'Privados' },
]

const { api, session } = useApi()
const route = useRoute()
const router = useRouter()
const toast = useToast()
const fit = useFitLayout()
const canSearch = computed(() => session.can('patients:read'))

const tab = ref<Tab>(
  ['publico', 'privado'].includes(String(route.query.ver))
    ? (route.query.ver as Tab)
    : 'todos',
)
/** Fecha de creación del álbum (?desde=&hasta=) */
const period = ref<DateRangeValue>(readRange(route.query))
const albums = ref<AlbumSummary[]>([])
const loading = ref(true)
const loadError = ref<string | null>(null)
const selected = ref<AlbumOut | null>(null)
const selectedId = ref<string | null>(
  typeof route.query.album === 'string' ? route.query.album : null,
)
const newOpen = ref(false)

function syncQuery() {
  const query: Record<string, string> = {}
  if (tab.value !== 'todos') query.ver = tab.value
  writeRange(period.value, query)
  if (selectedId.value) query.album = selectedId.value
  void router.replace({ query })
}

/** Estado y fechas: los mismos para la lista y la descarga. */
function albumFilters() {
  return {
    visibility: tab.value === 'todos' ? undefined : tab.value,
    ...rangeQuery(period.value),
  }
}

function exportAlbums(format: ExportFormat) {
  return api.media.exportAlbums({ ...albumFilters(), format })
}

let request = 0
async function loadAlbums() {
  const current = ++request
  loading.value = true
  loadError.value = null
  try {
    const list = await api.media.albums(albumFilters())
    if (current === request) albums.value = list
  } catch (failure) {
    if (current !== request) return
    loadError.value = isApiError(failure)
      ? failure.message
      : 'No pudimos cargar los álbumes. Intenta de nuevo.'
  } finally {
    if (current === request) loading.value = false
  }
}

async function openAlbum(albumId: string) {
  selectedId.value = albumId
  syncQuery()
  try {
    const album = await api.media.album(albumId)
    if (selectedId.value === albumId) selected.value = album
  } catch (failure) {
    if (selectedId.value !== albumId) return
    selectedId.value = null
    selected.value = null
    syncQuery()
    toast.error(
      isApiError(failure) ? failure.message : 'No pudimos abrir el álbum.',
    )
  }
}

function closeAlbum() {
  selectedId.value = null
  selected.value = null
  syncQuery()
}

watch([tab, period], () => {
  syncQuery()
  void loadAlbums()
})

/** El álbum cambió (fotos, etiquetas, descripción o publicación): panel y lista. */
function onChanged(album: AlbumOut) {
  selected.value = album
  void loadAlbums()
}

function onDeleted(albumId: string) {
  albums.value = albums.value.filter((album) => album.id !== albumId)
  closeAlbum()
}

function onCreated(album: AlbumOut) {
  toast.success(`Creamos el álbum «${album.title}». Ya puedes subir fotos.`)
  selected.value = album
  selectedId.value = album.id
  if (tab.value === 'publico') tab.value = 'todos'
  else void loadAlbums()
  syncQuery()
}

function statusOf(album: AlbumSummary): {
  label: string
  tone: 'success' | 'warning' | 'neutral'
} {
  if (album.visibility === 'publico')
    return { label: 'Publicado', tone: 'success' }
  if (album.assetCount) return { label: 'En revisión', tone: 'warning' }
  return { label: 'Sin fotos', tone: 'neutral' }
}

function countLabel(count: number) {
  return `${count} ${count === 1 ? 'archivo' : 'archivos'}`
}

/** Se subieron fotos o un video: se recarga el álbum abierto y la lista. */
async function onUploaded(albumId: string) {
  if (selectedId.value === albumId) await openAlbum(albumId)
  void loadAlbums()
}

onMounted(async () => {
  await loadAlbums()
  if (selectedId.value) await openAlbum(selectedId.value)
})

/** Si una imagen no carga (sin conexión con Cloudinary), queda el fondo y no el ícono roto. */
function hideBroken(event: Event) {
  ;(event.target as HTMLImageElement).style.visibility = 'hidden'
}
</script>

<template>
  <div class="gal" :class="{ 'gal--fit': fit }">
    <PageHeader
      title="Galería"
      subtitle="Fotos y videos de los encuentros. Solo se publica lo que tiene permiso."
    >
      <template #actions>
        <AppButton size="lg" @click="newOpen = true">+ Nuevo álbum</AppButton>
      </template>
    </PageHeader>

    <div class="gal__body" :class="{ 'is-split': selected }">
      <div class="gal__main">
        <section class="card upload" aria-labelledby="subida-titulo">
          <h2 id="subida-titulo" class="visually-hidden">
            Subir fotos y videos
          </h2>
          <AlbumUploader
            :key="selected?.id ?? 'ninguno'"
            :album="selected"
            @changed="onUploaded"
          />
        </section>

        <section class="card albums" aria-labelledby="albumes-titulo">
          <header class="albums__head">
            <h2 id="albumes-titulo" class="card__title">Álbumes</h2>
            <AppTabs
              v-model="tab"
              :items="TABS"
              label="Álbumes por estado"
              id-prefix="albumes"
            />
            <div class="albums__tools">
              <DateRangeFilter v-model="period" label="Fecha de creación" />
              <ExportMenu
                :download="exportAlbums"
                filename="galeria"
                what="álbumes"
                :total="loading ? null : albums.length"
                size="sm"
              />
            </div>
          </header>
          <div
            id="albumes-panel"
            role="tabpanel"
            :aria-labelledby="`albumes-tab-${tab}`"
            class="albums__panel"
          >
            <AppAlert v-if="loadError" tone="error">
              {{ loadError }}
              <AppButton variant="link" size="sm" @click="loadAlbums"
                >Reintentar</AppButton
              >
            </AppAlert>
            <SkeletonBlock
              v-if="loading && !albums.length"
              :lines="2"
              height="6rem"
            />
            <EmptyState
              v-else-if="!albums.length"
              icon="gallery"
              :title="
                isActive(period)
                  ? 'No hay álbumes en esas fechas.'
                  : tab === 'publico'
                    ? 'Todavía no hay álbumes publicados.'
                    : tab === 'privado'
                      ? 'No hay álbumes privados.'
                      : 'Todavía no hay álbumes.'
              "
              :text="
                tab === 'todos' && !isActive(period)
                  ? 'Un álbum junta las fotos y videos de un encuentro.'
                  : undefined
              "
            >
              <template v-if="isActive(period)" #actions>
                <AppButton
                  variant="link"
                  size="sm"
                  @click="period = { from: '', to: '' }"
                >
                  Ver todas las fechas
                </AppButton>
              </template>
              <template v-else-if="tab === 'todos'" #actions>
                <AppButton size="sm" @click="newOpen = true">
                  + Crear el primer álbum
                </AppButton>
              </template>
            </EmptyState>
            <ul v-else class="grid">
              <li v-for="album in albums" :key="album.id">
                <button
                  type="button"
                  class="album-card"
                  :class="{ 'is-selected': album.id === selectedId }"
                  :aria-current="album.id === selectedId || undefined"
                  @click="openAlbum(album.id)"
                >
                  <span class="album-card__cover">
                    <img
                      v-if="album.coverUrl"
                      :src="album.coverUrl"
                      alt=""
                      loading="lazy"
                      @error="hideBroken"
                    />
                    <span v-else aria-hidden="true">Sin fotos</span>
                  </span>
                  <strong>{{ album.title }}</strong>
                  <span class="album-card__meta">
                    <StatusBadge :tone="statusOf(album).tone">{{
                      statusOf(album).label
                    }}</StatusBadge>
                    <small>{{ countLabel(album.assetCount) }}</small>
                  </span>
                </button>
              </li>
            </ul>
          </div>
        </section>
      </div>

      <aside v-if="selected" class="gal__side">
        <AlbumPanel
          v-if="selected"
          :key="selected.id"
          :album="selected"
          :can-search="canSearch"
          @changed="onChanged"
          @deleted="onDeleted"
          @close="closeAlbum"
        />
      </aside>
    </div>

    <NewAlbumDialog v-model:open="newOpen" @created="onCreated" />
  </div>
</template>

<style scoped>
.gal {
  display: grid;
  gap: var(--space-5);
  min-width: 0;
}

.gal :deep(.page-header) {
  margin-bottom: 0;
}

/* Con algo abierto, el panel va al costado; si no, la lista usa todo el ancho */
.gal__body.is-split {
  grid-template-columns: minmax(0, 1fr) minmax(19rem, 24rem);
}

.gal__body {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--space-5);
  align-items: start;
  min-width: 0;
}

.gal__main {
  display: grid;
  gap: var(--space-4);
  min-width: 0;
}

.card {
  display: grid;
  gap: var(--space-3);
  min-width: 0;
  padding: var(--space-4) var(--space-5);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  background: var(--color-surface);
  box-shadow: var(--shadow-sm);
}

.card__title {
  font-family: var(--font-serif);
  font-size: var(--text-xl);
  font-weight: 500;
  color: var(--color-text);
}

.muted {
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}

.albums__tools {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  width: 100%;
}

.albums__tools :deep(.range) {
  flex: 1;
}

.albums__tools :deep(.range__trigger) {
  min-height: 2.5rem;
  font-size: var(--text-sm);
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(14rem, 1fr));
  gap: var(--space-4);
  margin: 0;
  padding: 0;
  list-style: none;
}

.album-card {
  display: grid;
  gap: var(--space-2);
  width: 100%;
  padding: 0;
  border: 0;
  background: transparent;
  color: inherit;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.album-card strong {
  font-family: var(--font-serif);
  font-size: var(--text-lg);
  font-weight: 500;
  color: var(--aspar-verde);
}

.album-card__cover {
  display: grid;
  place-items: center;
  aspect-ratio: 16 / 10;
  overflow: hidden;
  border-radius: var(--radius-lg);
  background: var(--color-surface-sunken);
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}

.album-card__cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.album-card.is-selected .album-card__cover {
  box-shadow: 0 0 0 3px var(--aspar-guindo);
}

.album-card:focus-visible .album-card__cover {
  box-shadow: var(--focus-ring);
}

.album-card__meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2);
}

.album-card__meta small {
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}

.gal__side {
  min-width: 0;
}

@media (max-width: 1100px) {
  .gal__body.is-split {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 640px) {
  .upload :deep(.drop) {
    grid-template-columns: minmax(0, 1fr);
    justify-items: start;
  }

  .upload :deep(.drop__icon) {
    display: none;
  }
}

/* Ventana completa: la página no se desplaza. Si hay muchos álbumes, solo se
   desplaza su lista; el álbum abierto queda al costado */
.gal--fit {
  display: flex;
  flex-direction: column;
  gap: clamp(var(--space-3), 2vh, var(--space-5));
  min-height: 0;
}

.gal--fit :deep(.page-header__title) {
  font-size: clamp(1.9rem, 4.6vh, 3.25rem);
}

.gal--fit .gal__body {
  flex: 1;
  min-height: 0;
  align-items: stretch;
  grid-template-rows: minmax(0, 1fr);
}

.gal--fit .gal__body.is-split {
  grid-template-columns: minmax(0, 1fr) clamp(19rem, 26vw, 24rem);
}

.gal--fit .gal__main {
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.gal--fit .albums {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
}

.gal--fit .albums__panel {
  flex: 1 1 0;
  min-height: 0;
  overflow-y: auto;
  padding-right: 0.25rem;
}

.gal--fit .album-card__cover {
  aspect-ratio: auto;
  height: clamp(6rem, 20vh, 13rem);
}

.gal--fit .gal__side {
  min-height: 0;
  overflow-y: auto;
}

@media (max-height: 820px) {
  .gal--fit :deep(.drop) {
    padding-block: var(--space-2);
  }
}
</style>

<script setup lang="ts">
/**
 * Noticias del sitio (plan de mejoras, bloque 2): la lista, de la más nueva a la más
 * antigua, y la ventana para escribir una, agregarle fotos y publicarla.
 */
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { isApiError } from '../../../api/errors'
import type { NewsOut } from '../../../api/types'
import NewsDialog from '../../../components/content/NewsDialog.vue'
import AppAlert from '../../../components/ui/AppAlert.vue'
import AppButton from '../../../components/ui/AppButton.vue'
import EmptyState from '../../../components/ui/EmptyState.vue'
import PageHeader from '../../../components/ui/PageHeader.vue'
import SkeletonBlock from '../../../components/ui/SkeletonBlock.vue'
import StatusBadge from '../../../components/ui/StatusBadge.vue'
import { useApi } from '../../../composables/useApi'

const { api } = useApi()
const route = useRoute()
const router = useRouter()

const items = ref<NewsOut[]>([])
const loading = ref(true)
const loadError = ref<string | null>(null)
const editing = ref<NewsOut | null>(null)
const dialogOpen = ref(false)

const dateFormat = new Intl.DateTimeFormat('es-BO', {
  day: 'numeric',
  month: 'long',
  year: 'numeric',
  timeZone: 'America/La_Paz',
})

function dateOf(news: NewsOut) {
  return dateFormat.format(new Date(news.publishedAt ?? news.createdAt))
}

function photosLabel(news: NewsOut) {
  if (!news.photoCount) return 'Sin fotos'
  const count = `${news.photoCount} ${news.photoCount === 1 ? 'foto o video' : 'fotos o videos'}`
  return news.photosPublished ? count : `${count} · sin publicar en la galería`
}

async function load() {
  loading.value = true
  loadError.value = null
  try {
    items.value = await api.news.list()
  } catch (failure) {
    loadError.value = isApiError(failure)
      ? failure.message
      : 'No pudimos cargar las noticias. Intenta de nuevo.'
  } finally {
    loading.value = false
  }
}

function open(news: NewsOut | null) {
  editing.value = news
  dialogOpen.value = true
  void router.replace({ query: news ? { noticia: news.id } : {} })
}

function onOpenChange(value: boolean) {
  dialogOpen.value = value
  if (!value) void router.replace({ query: {} })
}

function onSaved(news: NewsOut) {
  const index = items.value.findIndex((item) => item.id === news.id)
  if (index >= 0) items.value.splice(index, 1, news)
  else items.value.unshift(news)
}

function onDeleted(newsId: string) {
  items.value = items.value.filter((item) => item.id !== newsId)
}

onMounted(async () => {
  await load()
  const wanted = route.query.noticia
  const found = items.value.find((item) => item.id === wanted)
  if (found) open(found)
})
</script>

<template>
  <div class="news-page">
    <PageHeader
      title="Noticias"
      subtitle="Avisos y novedades con fotos. Se ven en el inicio del sitio cuando se publican."
    >
      <template #actions>
        <AppButton size="lg" @click="open(null)">+ Nueva noticia</AppButton>
      </template>
    </PageHeader>

    <section class="card" aria-label="Noticias">
      <AppAlert v-if="loadError" tone="error">
        {{ loadError }}
        <AppButton variant="link" size="sm" @click="load">Reintentar</AppButton>
      </AppAlert>
      <SkeletonBlock v-else-if="loading" :lines="3" height="4rem" />
      <EmptyState
        v-else-if="!items.length"
        icon="news"
        title="Todavía no hay noticias."
        text="Escribe la primera: un aviso, o lo que pasó en el último encuentro, con sus fotos."
      />
      <ul v-else class="list">
        <li v-for="news in items" :key="news.id">
          <button type="button" class="row" @click="open(news)">
            <span class="row__main">
              <strong>{{ news.title }}</strong>
              <small>{{ dateOf(news) }} · {{ photosLabel(news) }}</small>
            </span>
            <StatusBadge
              :tone="news.status === 'publicada' ? 'success' : 'neutral'"
            >
              {{ news.status === 'publicada' ? 'Publicada' : 'Borrador' }}
            </StatusBadge>
          </button>
        </li>
      </ul>
    </section>

    <NewsDialog
      :open="dialogOpen"
      :news="editing"
      @update:open="onOpenChange"
      @saved="onSaved"
      @deleted="onDeleted"
    />
  </div>
</template>

<style scoped>
.news-page {
  display: grid;
  gap: var(--space-5);
}

.card {
  padding: var(--space-5);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  background: var(--color-surface);
}

.list {
  display: grid;
  margin: 0;
  padding: 0;
  list-style: none;
}

.list li + li {
  border-top: 1px solid var(--color-border);
}

.row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-4);
  width: 100%;
  padding: var(--space-4) var(--space-2);
  border: 0;
  background: transparent;
  color: inherit;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.row:hover {
  background: var(--color-surface-muted);
}

.row:focus-visible {
  outline: 2px solid var(--aspar-guindo);
  outline-offset: 2px;
}

.row__main {
  display: grid;
  gap: 0.15rem;
  min-width: 0;
}

.row__main strong {
  overflow-wrap: anywhere;
}

.row__main small {
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}
</style>

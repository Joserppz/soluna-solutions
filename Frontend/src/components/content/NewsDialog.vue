<script setup lang="ts">
/**
 * Ventana de una noticia: título y texto a la izquierda; a la derecha, publicarla y sus
 * fotos o videos. Una noticia nace en borrador. Las fotos van a un álbum de la galería
 * ligado a la noticia: se ven en el sitio cuando ese álbum se publica.
 */
import { computed, reactive, ref, watch } from 'vue'

import { isApiError } from '../../api/errors'
import type { NewsOut } from '../../api/types'
import { useApi } from '../../composables/useApi'
import { useToast } from '../../composables/useToast'
import LinkedPhotos from '../media/LinkedPhotos.vue'
import AppAlert from '../ui/AppAlert.vue'
import AppButton from '../ui/AppButton.vue'
import AppModal from '../ui/AppModal.vue'
import FormField from '../ui/FormField.vue'
import StatusBadge from '../ui/StatusBadge.vue'

const props = defineProps<{
  open: boolean
  /** null: una noticia nueva. */
  news: NewsOut | null
}>()
const emit = defineEmits<{
  'update:open': [value: boolean]
  saved: [news: NewsOut]
  deleted: [newsId: string]
}>()

const { api, session } = useApi()
const toast = useToast()

const canPhotos = computed(() => session.can('media:manage'))
/** La noticia que se está editando: la recibida o la recién creada. */
const current = ref<NewsOut | null>(props.news)
const draft = reactive({ title: '', body: '' })
const submitted = ref(false)
const saving = ref(false)
const error = ref<string | null>(null)
const confirmDelete = ref(false)

watch(
  () => [props.open, props.news?.id] as const,
  ([open]) => {
    if (!open) return
    current.value = props.news
    draft.title = props.news?.title ?? ''
    draft.body = props.news?.body ?? ''
    submitted.value = false
    error.value = null
    confirmDelete.value = false
  },
  { immediate: true },
)

const isNew = computed(() => current.value === null)
const published = computed(() => current.value?.status === 'publicada')
const titleError = computed(() =>
  draft.title.trim().length < 3
    ? 'Escribe un título de al menos 3 caracteres.'
    : null,
)
const dirty = computed(
  () =>
    draft.title.trim() !== (current.value?.title ?? '') ||
    draft.body.trim() !== (current.value?.body ?? ''),
)

function fail(failure: unknown, fallback: string) {
  error.value = isApiError(failure) ? failure.message : fallback
}

/** Guarda los cambios; devuelve la noticia guardada o null si algo falló. */
async function save(): Promise<NewsOut | null> {
  submitted.value = true
  if (titleError.value) return null
  if (!dirty.value && current.value) return current.value
  saving.value = true
  error.value = null
  try {
    const body = { title: draft.title.trim(), body: draft.body.trim() }
    const saved = current.value
      ? await api.news.update(current.value.id, body)
      : await api.news.create(body)
    const created = !current.value
    current.value = saved
    emit('saved', saved)
    toast.success(
      created
        ? 'Guardamos la noticia como borrador. Ya puedes agregarle fotos.'
        : 'Guardamos los cambios.',
    )
    return saved
  } catch (failure) {
    fail(failure, 'No pudimos guardar la noticia. Intenta de nuevo.')
    return null
  } finally {
    saving.value = false
  }
}

async function togglePublished() {
  const saved = await save()
  if (!saved) return
  saving.value = true
  try {
    const next = published.value
      ? await api.news.unpublish(saved.id)
      : await api.news.publish(saved.id)
    current.value = next
    emit('saved', next)
    toast.success(
      next.status === 'publicada'
        ? 'La noticia ya se ve en el sitio.'
        : 'Quitamos la noticia del sitio.',
    )
  } catch (failure) {
    fail(failure, 'No pudimos cambiar la publicación. Intenta de nuevo.')
  } finally {
    saving.value = false
  }
}

async function remove() {
  if (!current.value) return
  saving.value = true
  try {
    await api.news.remove(current.value.id)
    toast.success('Eliminamos la noticia.')
    emit('deleted', current.value.id)
    emit('update:open', false)
  } catch (failure) {
    fail(failure, 'No pudimos eliminar la noticia. Intenta de nuevo.')
  } finally {
    saving.value = false
  }
}

/** Las fotos cambiaron: se vuelve a pedir la noticia para su contador. */
async function refresh() {
  if (!current.value) return
  try {
    current.value = await api.news.get(current.value.id)
    emit('saved', current.value)
  } catch {
    /* el contador se actualiza la próxima vez */
  }
}
</script>

<template>
  <AppModal
    :open="open"
    :title="isNew ? 'Nueva noticia' : current!.title"
    size="xl"
    :dismissible="!saving"
    @update:open="emit('update:open', $event)"
  >
    <div class="news">
      <div v-if="!isNew || error" class="news__status">
        <StatusBadge v-if="!isNew" :tone="published ? 'success' : 'neutral'">
          {{ published ? 'Publicada' : 'Borrador' }}
        </StatusBadge>
        <AppAlert v-if="error" tone="error">{{ error }}</AppAlert>
      </div>

      <div class="news__grid">
        <form
          id="editor-noticia"
          class="news__form"
          novalidate
          @submit.prevent="save"
        >
          <FormField
            v-slot="{ id, describedBy, invalid }"
            label="Título"
            required
            :error="submitted ? titleError : undefined"
          >
            <input
              :id="id"
              v-model="draft.title"
              class="input"
              maxlength="150"
              placeholder="Por ejemplo: Celebramos el fin de año"
              :aria-describedby="describedBy"
              :aria-invalid="invalid"
            />
          </FormField>
          <FormField
            v-slot="{ id, describedBy }"
            label="Texto"
            hint="Separa los párrafos con una línea en blanco."
          >
            <textarea
              :id="id"
              v-model="draft.body"
              class="textarea"
              rows="10"
              maxlength="5000"
              :aria-describedby="describedBy"
            />
          </FormField>
        </form>

        <aside class="news__side">
          <p class="muted">
            {{
              published
                ? 'Se ve en «Noticias» del inicio del sitio.'
                : 'Borrador: nadie la ve en el sitio todavía.'
            }}
          </p>
          <template v-if="canPhotos">
            <LinkedPhotos
              v-if="current"
              :owner="{ newsId: current.id }"
              :album-title="`Noticia: ${current.title}`"
              heading="Fotos y videos de la noticia"
              @changed="refresh"
            />
            <p v-else class="muted">
              Guarda la noticia para agregarle fotos y videos.
            </p>
          </template>

          <div v-if="current && !published" class="news__delete">
            <template v-if="confirmDelete">
              <p>¿Eliminar esta noticia? Sus fotos quedan en la galería.</p>
              <AppButton
                variant="danger"
                size="sm"
                :disabled="saving"
                @click="remove"
              >
                Sí, eliminar
              </AppButton>
              <AppButton
                variant="secondary"
                size="sm"
                @click="confirmDelete = false"
              >
                No
              </AppButton>
            </template>
            <button
              v-else
              type="button"
              class="delete-link"
              @click="confirmDelete = true"
            >
              Eliminar la noticia…
            </button>
          </div>
        </aside>
      </div>
    </div>

    <template #actions>
      <AppButton
        variant="secondary"
        :disabled="saving"
        @click="emit('update:open', false)"
      >
        Cerrar
      </AppButton>
      <AppButton
        variant="secondary"
        :disabled="saving || (!dirty && !isNew)"
        type="submit"
        form="editor-noticia"
      >
        Guardar borrador
      </AppButton>
      <AppButton :disabled="saving" @click="togglePublished">
        {{ published ? 'Quitar del sitio' : 'Publicar en el sitio' }}
      </AppButton>
    </template>
  </AppModal>
</template>

<style scoped>
.news {
  display: grid;
  gap: var(--space-4);
}

.news__status {
  display: grid;
  justify-items: start;
  gap: var(--space-3);
}

.news__grid {
  display: grid;
  grid-template-columns: minmax(0, 3fr) minmax(16rem, 2fr);
  gap: var(--space-6);
}

.news__form,
.news__side {
  display: grid;
  align-content: start;
  gap: var(--space-4);
}

.muted {
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}

.news__delete {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--text-sm);
}

.news__delete p {
  flex-basis: 100%;
}

.delete-link {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--aspar-rojo);
  font: inherit;
  font-size: var(--text-sm);
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 0.25em;
  cursor: pointer;
}

@media (max-width: 860px) {
  .news__grid {
    grid-template-columns: 1fr;
  }
}
</style>

<script setup lang="ts">
/**
 * Subida a un álbum: fotos (se comprimen en el navegador y van directo a Cloudinary con
 * la firma de la API) y videos (enlace del canal de YouTube de ASPAR, como «Oculto»).
 * Lo usan la galería, las actividades y las noticias.
 *
 * Con `album` se sube a ese álbum. Con `ensureAlbum`, el álbum se crea al subir la
 * primera foto o video (por ejemplo, el de una actividad que todavía no tiene fotos).
 */
import { computed, ref } from 'vue'

import { isApiError } from '../../api/errors'
import type { UploadSignature } from '../../api/types'
import { useApi } from '../../composables/useApi'
import { useToast } from '../../composables/useToast'
import {
  ACCEPT_ATTRIBUTE,
  MAX_FILES,
  MAX_IMAGE_BYTES,
  UploadError,
  compressImage,
  fileProblem,
  uploadToCloudinary,
  youtubeId,
} from '../../utils/media'
import AppAlert from '../ui/AppAlert.vue'
import AppButton from '../ui/AppButton.vue'
import FormField from '../ui/FormField.vue'

export interface UploadTarget {
  id: string
  title: string
}

const props = withDefaults(
  defineProps<{
    album: UploadTarget | null
    ensureAlbum?: () => Promise<UploadTarget>
    /** Versión angosta, para el costado de otra ventana. */
    compact?: boolean
  }>(),
  { ensureAlbum: undefined, compact: false },
)
const emit = defineEmits<{ changed: [albumId: string] }>()

const { api } = useApi()
const toast = useToast()

const enabled = computed(() => !!props.album || !!props.ensureAlbum)

/* Fotos */
const fileInput = ref<HTMLInputElement | null>(null)
const dragging = ref(false)
const uploading = ref(false)
const uploadTotal = ref(0)
const uploadDone = ref(0)
const uploadProblems = ref<string[]>([])
/** Si la API responde que Cloudinary no está configurado, se dice y no se ofrece subir. */
const uploadUnavailable = ref<string | null>(null)
const progress = computed(() =>
  uploadTotal.value
    ? Math.round((uploadDone.value / uploadTotal.value) * 100)
    : 0,
)

/* Video de YouTube */
const videoLink = ref('')
const videoError = ref<string | null>(null)
const addingVideo = ref(false)

async function target(): Promise<UploadTarget | null> {
  if (props.album) return props.album
  return props.ensureAlbum ? props.ensureAlbum() : null
}

function chooseFiles() {
  fileInput.value?.click()
}

function onPicked(event: Event) {
  const input = event.target as HTMLInputElement
  void upload(Array.from(input.files ?? []))
  input.value = ''
}

function onDrop(event: DragEvent) {
  dragging.value = false
  void upload(Array.from(event.dataTransfer?.files ?? []))
}

async function upload(files: File[]) {
  if (!enabled.value || uploading.value || !files.length) return
  uploadProblems.value = []
  if (files.length > MAX_FILES) {
    uploadProblems.value = [
      `Elegiste ${files.length} archivos: sube hasta ${MAX_FILES} por vez.`,
    ]
    return
  }
  const valid = files.filter((file) => {
    const problem = fileProblem(file)
    if (problem) uploadProblems.value.push(problem)
    return !problem
  })
  if (!valid.length) return

  let album: UploadTarget | null
  let signed: UploadSignature
  try {
    album = await target()
    if (!album) return
    signed = await api.media.uploadSignature(album.id)
  } catch (failure) {
    if (isApiError(failure) && failure.status === 503)
      uploadUnavailable.value = failure.message
    else
      uploadProblems.value.push(
        isApiError(failure)
          ? failure.message
          : 'No pudimos preparar la subida. Intenta de nuevo.',
      )
    return
  }

  uploading.value = true
  uploadTotal.value = valid.length
  uploadDone.value = 0
  let added = 0
  for (const original of valid) {
    const file = await compressImage(original)
    if (file.size > MAX_IMAGE_BYTES) {
      uploadProblems.value.push(
        `«${original.name}» sigue pesando más de ${MAX_IMAGE_BYTES / (1024 * 1024)} MB: prueba con otra foto.`,
      )
      uploadDone.value += 1
      continue
    }
    try {
      const asset = await uploadToCloudinary(file, signed)
      await api.media.addAsset(album.id, asset)
      added += 1
    } catch (failure) {
      uploadProblems.value.push(
        failure instanceof UploadError
          ? failure.message
          : isApiError(failure)
            ? `«${original.name}»: ${failure.message}`
            : `No pudimos registrar «${original.name}».`,
      )
    } finally {
      uploadDone.value += 1
    }
  }
  uploading.value = false
  if (added)
    toast.success(
      added === 1
        ? `Subimos 1 foto a «${album.title}».`
        : `Subimos ${added} fotos a «${album.title}».`,
    )
  emit('changed', album.id)
}

async function addVideo() {
  if (!enabled.value || addingVideo.value) return
  if (!youtubeId(videoLink.value)) {
    videoError.value =
      'Pega el enlace de un video de YouTube, por ejemplo https://youtu.be/…'
    return
  }
  videoError.value = null
  addingVideo.value = true
  try {
    const album = await target()
    if (!album) return
    await api.media.addYoutubeVideo(album.id, { url: videoLink.value.trim() })
    videoLink.value = ''
    toast.success(`Agregamos el video a «${album.title}».`)
    emit('changed', album.id)
  } catch (failure) {
    videoError.value = isApiError(failure)
      ? failure.message
      : 'No pudimos agregar el video. Intenta de nuevo.'
  } finally {
    addingVideo.value = false
  }
}
</script>

<template>
  <div class="uploader" :class="{ 'uploader--compact': compact }">
    <AppAlert v-if="uploadUnavailable" tone="warning">
      {{ uploadUnavailable }} Pide a Administración que configure las claves de
      Cloudinary.
    </AppAlert>
    <div
      v-else
      class="drop"
      :class="{ 'is-dragging': dragging, 'is-disabled': !enabled }"
      @dragover.prevent="dragging = enabled"
      @dragleave="dragging = false"
      @drop.prevent="onDrop"
    >
      <span class="drop__icon" aria-hidden="true">↑</span>
      <div class="drop__text">
        <strong>Arrastra aquí las fotos</strong>
        <small v-if="enabled"
          ><template v-if="album">A «{{ album.title }}» · </template>JPG, PNG o
          WEBP · hasta {{ MAX_FILES }} por vez · se achican solas para ocupar
          menos espacio</small
        >
        <small v-else>Elige un álbum para subirle fotos.</small>
      </div>
      <AppButton
        variant="secondary"
        size="sm"
        :disabled="!enabled || uploading"
        @click="chooseFiles"
      >
        Elegir archivos
      </AppButton>
      <input
        ref="fileInput"
        class="visually-hidden"
        type="file"
        multiple
        :accept="ACCEPT_ATTRIBUTE"
        tabindex="-1"
        aria-label="Elegir fotos"
        @change="onPicked"
      />
    </div>
    <div v-if="uploading || uploadTotal" class="progress-line">
      <p>
        <span v-if="uploading"
          >Subiendo<template v-if="album"> a «{{ album.title }}»</template> ·
          {{ uploadDone }} de {{ uploadTotal }}</span
        >
        <span v-else>Listo: {{ uploadDone }} de {{ uploadTotal }} fotos</span>
        <strong>{{ progress }} %</strong>
      </p>
      <div
        class="progress"
        role="progressbar"
        :aria-valuenow="progress"
        aria-valuemin="0"
        aria-valuemax="100"
        aria-label="Avance de la subida"
      >
        <span :style="{ width: `${progress}%` }" />
      </div>
    </div>
    <AppAlert v-if="uploadProblems.length" tone="error">
      <ul class="problems">
        <li v-for="problem in uploadProblems" :key="problem">
          {{ problem }}
        </li>
      </ul>
    </AppAlert>
    <form
      v-if="enabled"
      class="video"
      aria-label="Agregar un video de YouTube"
      @submit.prevent="addVideo"
    >
      <FormField
        v-slot="{ id, describedBy, invalid }"
        label="Video de YouTube"
        hint="Sube el video al canal de ASPAR como «Oculto» y pega aquí su enlace (Compartir → Copiar enlace)."
        :error="videoError"
      >
        <input
          :id="id"
          v-model="videoLink"
          class="input"
          type="url"
          inputmode="url"
          maxlength="500"
          placeholder="https://youtu.be/…"
          :aria-describedby="describedBy"
          :aria-invalid="invalid"
        />
      </FormField>
      <AppButton
        type="submit"
        variant="secondary"
        size="sm"
        :disabled="!videoLink.trim() || addingVideo"
      >
        Agregar video
      </AppButton>
    </form>
  </div>
</template>

<style scoped>
.uploader {
  display: grid;
  gap: var(--space-4);
}

.drop {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto;
  align-items: center;
  gap: var(--space-4);
  padding: var(--space-4) var(--space-5);
  border: 2px dashed var(--color-border-strong);
  border-radius: var(--radius-md);
  background: var(--color-surface-muted);
}

.drop.is-dragging {
  border-color: var(--aspar-guindo);
  background: var(--rosa-50);
}

.drop.is-disabled .drop__icon {
  opacity: 0.5;
}

.drop__icon {
  display: grid;
  place-items: center;
  width: 2.75rem;
  height: 2.75rem;
  border-radius: 50%;
  background: var(--rosa-100);
  color: var(--aspar-guindo);
  font-weight: 700;
}

.drop__text {
  display: grid;
  gap: 0.1rem;
}

.drop__text small {
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}

.progress-line p {
  display: flex;
  justify-content: space-between;
  gap: var(--space-2);
  margin-bottom: var(--space-1);
  font-size: var(--text-sm);
}

.progress {
  height: 0.45rem;
  overflow: hidden;
  border-radius: var(--radius-pill);
  background: var(--color-surface-sunken);
}

.progress span {
  display: block;
  height: 100%;
  background: var(--aspar-guindo);
  transition: width var(--duration-base) var(--ease-out);
}

.problems {
  margin: 0;
  padding-left: var(--space-4);
}

.video {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: start;
  gap: var(--space-3);
}

/* El botón queda a la altura del campo, no de su etiqueta */
.video > :last-child {
  margin-top: calc(var(--text-md) * 1.5 + var(--space-2));
}

/* Al costado de una ventana: todo en una columna */
.uploader--compact .drop {
  grid-template-columns: minmax(0, 1fr);
  justify-items: start;
  padding: var(--space-3) var(--space-4);
}

.uploader--compact .drop__icon {
  display: none;
}

.uploader--compact .video {
  grid-template-columns: 1fr;
}

.uploader--compact .video > :last-child {
  margin-top: 0;
}

@media (max-width: 520px) {
  .video {
    grid-template-columns: 1fr;
  }

  .video > :last-child {
    margin-top: 0;
  }
}
</style>

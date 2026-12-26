<script setup lang="ts">
/**
 * Fotos y videos publicados (de un álbum o de una noticia): las fotos se abren en
 * grande, los videos de YouTube con su reproductor sin cookies de seguimiento.
 */
import type { PublicAlbum } from '../../api/types'
import { youtubeEmbedUrl, youtubeId } from '../../utils/media'

type Asset = PublicAlbum['assets'][number]

defineProps<{
  assets: Asset[]
  /** Para el texto alternativo: «Foto de «…»». */
  title: string
  label?: string
}>()

/** Reproductor de YouTube del video, o null si no es de YouTube. */
function embedOf(asset: Asset): string | null {
  if (asset.provider !== 'youtube') return null
  const video = youtubeId(asset.url)
  return video ? youtubeEmbedUrl(video) : null
}

/** Si una imagen no carga, queda el fondo y no el ícono roto. */
function hideBroken(event: Event) {
  ;(event.target as HTMLElement).style.visibility = 'hidden'
}
</script>

<template>
  <ul class="grid" :aria-label="label ?? 'Fotos y videos'">
    <li
      v-for="(asset, index) in assets"
      :key="asset.id"
      class="item"
      :class="{ 'item--wide': embedOf(asset) }"
    >
      <iframe
        v-if="embedOf(asset)"
        :src="embedOf(asset)!"
        :title="`Video ${index + 1} de «${title}»`"
        loading="lazy"
        allow="
          accelerometer;
          encrypted-media;
          gyroscope;
          picture-in-picture;
          fullscreen;
        "
        referrerpolicy="strict-origin-when-cross-origin"
        allowfullscreen
      />
      <video
        v-else-if="asset.kind === 'video'"
        :src="asset.url"
        :poster="asset.thumbnailUrl ?? undefined"
        controls
        preload="none"
      />
      <a v-else :href="asset.url" target="_blank" rel="noopener">
        <img
          :src="asset.thumbnailUrl ?? asset.url"
          :alt="`Foto de «${title}»`"
          loading="lazy"
          @error="hideBroken"
        />
      </a>
    </li>
  </ul>
</template>

<style scoped>
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(9rem, 1fr));
  gap: var(--space-3);
  margin: 0;
  padding: 0;
  list-style: none;
}

.item {
  overflow: hidden;
  aspect-ratio: 4 / 3;
  border-radius: var(--radius-md);
  background: var(--color-surface-sunken);
}

/* Un video de YouTube ocupa dos columnas para que se vea bien */
.item--wide {
  grid-column: span 2;
  aspect-ratio: 16 / 9;
}

.item iframe {
  display: block;
  width: 100%;
  height: 100%;
  border: 0;
}

.item a,
.item img,
.item video {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}
</style>

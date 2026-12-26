/**
 * Galería (diseño pág. 13).
 *
 * - Fotos: el navegador las comprime (lado mayor de 2000 px, WEBP) y las sube directo a
 *   Cloudinary con una firma que da la API (la clave secreta nunca llega al navegador).
 *   JPG, PNG o WEBP, hasta 10 por vez.
 * - Videos: se suben al canal de YouTube de ASPAR como «Oculto» y aquí se pega el enlace.
 *   El plan gratuito de Cloudinary no alcanza para videos.
 */
import type { AssetIn, UploadSignature } from '../api/types'

export const ACCEPTED_TYPES = ['image/jpeg', 'image/png', 'image/webp']
export const ACCEPT_ATTRIBUTE = '.jpg,.jpeg,.png,.webp'
export const MAX_FILES = 10
/** Lo que acepta Cloudinary por foto, ya comprimida. */
export const MAX_IMAGE_BYTES = 10 * 1024 * 1024
/** Una foto original de celular puede pesar más: se comprime antes de subirla. */
export const MAX_SOURCE_BYTES = 40 * 1024 * 1024
/** Lado mayor de la foto comprimida: se ve nítida en pantalla y pesa 300–500 KB. */
export const MAX_SIDE = 2000
export const QUALITY = 0.82

const MB = 1024 * 1024

/** Por qué un archivo no se puede subir, o null si sí. */
export function fileProblem(file: File): string | null {
  if (file.type.startsWith('video/'))
    return `«${file.name}» es un video: súbelo a YouTube como «Oculto» y pega aquí su enlace.`
  if (!ACCEPTED_TYPES.includes(file.type))
    return `«${file.name}» no es una foto JPG, PNG ni WEBP.`
  if (file.size > MAX_SOURCE_BYTES)
    return `«${file.name}» pesa más de ${MAX_SOURCE_BYTES / MB} MB.`
  return null
}

/* ----------------------------- Compresión ----------------------------- */

interface Decoded {
  width: number
  height: number
  source: CanvasImageSource
  close(): void
}

/** Lo que usa la compresión; en las pruebas se reemplaza. */
export interface ImageTools {
  decode(file: File): Promise<Decoded>
  encode(
    source: CanvasImageSource,
    width: number,
    height: number,
    type: string,
    quality: number,
  ): Promise<Blob | null>
}

/** Las herramientas del navegador, o null si no las tiene (entonces no se comprime). */
export function browserImageTools(): ImageTools | null {
  if (
    typeof createImageBitmap !== 'function' ||
    typeof document === 'undefined'
  )
    return null
  return {
    async decode(file) {
      // La orientación de la cámara (EXIF) se aplica al dibujar
      const bitmap = await createImageBitmap(file, {
        imageOrientation: 'from-image',
      })
      return {
        width: bitmap.width,
        height: bitmap.height,
        source: bitmap,
        close: () => bitmap.close(),
      }
    },
    encode(source, width, height, type, quality) {
      const canvas = document.createElement('canvas')
      canvas.width = width
      canvas.height = height
      const context = canvas.getContext('2d')
      if (!context) return Promise.resolve(null)
      if (type === 'image/jpeg') {
        // JPG no tiene transparencia: fondo blanco en vez de negro
        context.fillStyle = '#fff'
        context.fillRect(0, 0, width, height)
      }
      context.drawImage(source, 0, 0, width, height)
      return new Promise((resolve) => canvas.toBlob(resolve, type, quality))
    },
  }
}

/** Tamaño final: el lado mayor queda en MAX_SIDE como máximo, sin agrandar. */
export function scaledSize(width: number, height: number) {
  const scale = Math.min(1, MAX_SIDE / Math.max(width, height))
  return {
    width: Math.max(1, Math.round(width * scale)),
    height: Math.max(1, Math.round(height * scale)),
  }
}

function renamed(name: string, type: string) {
  const extension = type === 'image/webp' ? 'webp' : 'jpg'
  const base = name.replace(/\.[^.]+$/, '') || 'foto'
  return `${base}.${extension}`
}

/**
 * Comprime una foto antes de subirla: el lado mayor queda en 2000 px y se guarda en
 * WEBP (o JPG si el navegador no sabe hacer WEBP). Al redibujarla se pierden los datos
 * de la cámara, incluida la ubicación GPS. Si algo falla, o si la foto ya era más
 * liviana, se sube la original.
 */
export async function compressImage(
  file: File,
  tools: ImageTools | null = browserImageTools(),
): Promise<File> {
  if (!tools) return file
  let decoded: Decoded | null = null
  try {
    decoded = await tools.decode(file)
    const size = scaledSize(decoded.width, decoded.height)
    let blob = await tools.encode(
      decoded.source,
      size.width,
      size.height,
      'image/webp',
      QUALITY,
    )
    // Safari antiguo no codifica WEBP y devuelve PNG: se usa JPG
    if (!blob || blob.type !== 'image/webp')
      blob = await tools.encode(
        decoded.source,
        size.width,
        size.height,
        'image/jpeg',
        QUALITY,
      )
    if (!blob || !ACCEPTED_TYPES.includes(blob.type)) return file
    const resized =
      size.width !== decoded.width || size.height !== decoded.height
    if (!resized && blob.size >= file.size) return file
    return new File([blob], renamed(file.name, blob.type), {
      type: blob.type,
      lastModified: file.lastModified,
    })
  } catch {
    return file
  } finally {
    decoded?.close()
  }
}

/* ----------------------------- Cloudinary ----------------------------- */

/** Miniatura de Cloudinary: 400 px de ancho. */
export function thumbnailUrl(url: string): string {
  return url.replace('/upload/', '/upload/w_400/')
}

interface CloudinaryUpload {
  public_id: string
  secure_url: string
  width?: number
  height?: number
  bytes: number
}

export class UploadError extends Error {}

/** Sube una foto a Cloudinary con la firma y devuelve lo que se registra en el álbum. */
export async function uploadToCloudinary(
  file: File,
  signed: UploadSignature,
  fetcher: typeof fetch = fetch,
): Promise<AssetIn> {
  const form = new FormData()
  form.append('file', file)
  form.append('api_key', signed.apiKey)
  form.append('timestamp', String(signed.timestamp))
  form.append('folder', signed.folder)
  form.append('allowed_formats', signed.allowedFormats)
  form.append('signature', signed.signature)
  let response: Response
  try {
    response = await fetcher(signed.uploadUrl, { method: 'POST', body: form })
  } catch {
    throw new UploadError(
      `No pudimos subir «${file.name}»: revisa la conexión e intenta de nuevo.`,
    )
  }
  if (!response.ok)
    throw new UploadError(
      `Cloudinary no aceptó «${file.name}». Intenta de nuevo o prueba con otra foto.`,
    )
  const result = (await response.json()) as CloudinaryUpload
  return {
    publicId: result.public_id,
    url: result.secure_url,
    thumbnailUrl: thumbnailUrl(result.secure_url),
    kind: 'imagen',
    width: result.width ?? null,
    height: result.height ?? null,
    sizeBytes: result.bytes,
  }
}

/* ------------------------------- YouTube ------------------------------- */

const VIDEO_ID = /^[A-Za-z0-9_-]{11}$/
const YOUTUBE_HOSTS = [
  'youtube.com',
  'www.youtube.com',
  'm.youtube.com',
  'music.youtube.com',
]
const PATH_PREFIXES = ['/shorts/', '/embed/', '/live/', '/v/']

/**
 * El identificador de un video de YouTube, o null si el enlace no es de un video.
 * Acepta youtube.com/watch?v=…, youtu.be/…, /shorts/…, /embed/… y /live/… (igual que la API).
 */
export function youtubeId(link: string): string | null {
  let text = link.trim()
  if (!text) return null
  if (!text.includes('://')) text = `https://${text}`
  let url: URL
  try {
    url = new URL(text)
  } catch {
    return null
  }
  if (url.protocol !== 'https:' && url.protocol !== 'http:') return null
  const host = url.hostname.toLowerCase()
  let candidate: string | null = null
  if (host === 'youtu.be') candidate = url.pathname.slice(1).split('/')[0] ?? ''
  else if (YOUTUBE_HOSTS.includes(host)) {
    if (url.pathname === '/watch') candidate = url.searchParams.get('v')
    else {
      const prefix = PATH_PREFIXES.find((p) => url.pathname.startsWith(p))
      if (prefix)
        candidate = url.pathname.slice(prefix.length).split('/')[0] ?? ''
    }
  }
  return candidate && VIDEO_ID.test(candidate) ? candidate : null
}

/**
 * Reproductor de YouTube para incrustar en la página. youtube-nocookie.com no guarda
 * cookies de seguimiento hasta que la persona le da «reproducir».
 */
export function youtubeEmbedUrl(videoId: string): string {
  return `https://www.youtube-nocookie.com/embed/${videoId}?rel=0`
}

/** «24 fotos», «1 video», «3 fotos y 1 video» */
export function assetCountLabel(images: number, videos: number): string {
  const parts: string[] = []
  if (images) parts.push(`${images} ${images === 1 ? 'foto' : 'fotos'}`)
  if (videos) parts.push(`${videos} ${videos === 1 ? 'video' : 'videos'}`)
  return parts.length ? parts.join(' y ') : 'Sin fotos todavía'
}

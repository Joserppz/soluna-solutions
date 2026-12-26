/**
 * Compartir una foto o video de la galería por WhatsApp (solo Administración).
 *
 * En el celular se comparte la foto misma: el menú del teléfono ofrece WhatsApp. Si el
 * navegador no puede compartir archivos (en la computadora, o con un video), se abre
 * WhatsApp con el enlace.
 */
import type { AssetOut } from '../api/types'

export interface ShareTools {
  share?: (data: ShareData) => Promise<void>
  canShare?: (data: ShareData) => boolean
  fetch: typeof fetch
  open: (url: string) => void
}

export function browserShareTools(): ShareTools {
  return {
    share: navigator.share?.bind(navigator),
    canShare: navigator.canShare?.bind(navigator),
    fetch: (...args) => fetch(...args),
    open: (url) => window.open(url, '_blank', 'noopener'),
  }
}

/** Enlace de WhatsApp para enviar el texto a quien se elija. */
export function whatsappLink(text: string): string {
  return `https://wa.me/?text=${encodeURIComponent(text)}`
}

/** Nombre del archivo compartido: «foto-aspar.webp». */
function fileName(type: string): string {
  const extension = type.split('/')[1]?.replace('jpeg', 'jpg') || 'jpg'
  return `foto-aspar.${extension}`
}

/**
 * Comparte la foto (o el enlace, si no se puede) con el nombre del álbum como texto.
 * Devuelve cómo se compartió; «cancelado» si la persona cerró el menú.
 */
export async function shareAsset(
  asset: Pick<AssetOut, 'kind' | 'url'>,
  caption: string,
  tools: ShareTools = browserShareTools(),
): Promise<'archivo' | 'enlace' | 'cancelado'> {
  if (asset.kind === 'imagen' && tools.share && tools.canShare) {
    try {
      const response = await tools.fetch(asset.url)
      if (response.ok) {
        const blob = await response.blob()
        const file = new File([blob], fileName(blob.type), { type: blob.type })
        const data: ShareData = { files: [file], text: caption }
        if (tools.canShare(data)) {
          await tools.share(data)
          return 'archivo'
        }
      }
    } catch (failure) {
      // Cerró el menú de compartir: no se abre nada más
      if ((failure as { name?: string } | null)?.name === 'AbortError')
        return 'cancelado'
    }
  }
  tools.open(whatsappLink(`${caption}\n${asset.url}`))
  return 'enlace'
}

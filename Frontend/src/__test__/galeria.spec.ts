import { DOMWrapper, type VueWrapper } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'

import type {
  AlbumOut,
  AlbumSummary,
  AssetOut,
  PatientSummary,
} from '../api/types'
import { useToast } from '../composables/useToast'
import {
  type ImageTools,
  assetCountLabel,
  compressImage,
  fileProblem,
  scaledSize,
  thumbnailUrl,
  youtubeEmbedUrl,
  youtubeId,
} from '../utils/media'
import { shareAsset, whatsappLink, type ShareTools } from '../utils/share'
import {
  ADMIN_SESSION,
  ALL_PERMISSIONS,
  DASHBOARD,
  VOLUNTEER_SESSION,
  createApiFake,
  mountApp,
  sessionFor,
  settle,
} from './apiFake'

const PATH = '/equipo/galeria'

afterEach(() => {
  document.body.innerHTML = ''
  useToast().clear()
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

const SUMMARIES: AlbumSummary[] = [
  {
    id: 'a-1',
    title: 'Crear con las manos',
    description: 'Taller de arteterapia.',
    visibility: 'privado',
    permissionsReviewed: false,
    scheduleId: null,
    newsId: null,
    assetCount: 2,
    coverUrl: 'https://res.cloudinary.com/demo/image/upload/w_400/dog.jpg',
    createdAt: '2026-10-25T12:00:00Z',
  },
  {
    id: 'a-2',
    title: 'Encontrarnos en movimiento',
    description: '',
    visibility: 'publico',
    permissionsReviewed: true,
    scheduleId: null,
    newsId: null,
    assetCount: 1,
    coverUrl: null,
    createdAt: '2026-10-18T12:00:00Z',
  },
]

function asset(overrides: Partial<AssetOut> = {}): AssetOut {
  return {
    id: 'as-1',
    kind: 'imagen',
    provider: 'cloudinary',
    url: 'https://res.cloudinary.com/demo/image/upload/dog.jpg',
    thumbnailUrl: 'https://res.cloudinary.com/demo/image/upload/w_400/dog.jpg',
    width: 1200,
    height: 800,
    sizeBytes: 250000,
    uploadedAt: '2026-10-25T12:00:00Z',
    tags: [],
    ...overrides,
  }
}

function album(overrides: Partial<AlbumOut> = {}): AlbumOut {
  return {
    ...SUMMARIES[0]!,
    reviewedAt: null,
    assets: [
      asset({
        tags: [
          { patientId: 'p-1', name: 'Elena Quisbert', imageConsent: true },
          { patientId: 'p-2', name: 'Miguel Rojas', imageConsent: false },
        ],
      }),
      asset({ id: 'as-2', tags: [] }),
    ],
    warnings: [{ assetId: 'as-1', patientId: 'p-2', name: 'Miguel Rojas' }],
    ...overrides,
  }
}

function fakeApi(session = { body: ADMIN_SESSION }) {
  return createApiFake({
    'GET /auth/me': session,
    'GET /dashboard/summary': { body: DASHBOARD },
    'GET /media/albums': (call) => {
      const visibility = call.query.get('visibility')
      return {
        body: SUMMARIES.filter(
          (a) => !visibility || a.visibility === visibility,
        ),
      }
    },
    'GET /media/albums/a-1': { body: album() },
  })
}

function body() {
  return new DOMWrapper(document.body)
}

function button(
  text: string,
  root: { findAll(selector: string): DOMWrapper<Element>[] } = body(),
) {
  const found = root
    .findAll('button')
    .find((b) => b.text().replace(/\s+/g, ' ').trim() === text)
  if (!found) throw new Error(`No hay un botón «${text}»`)
  return found
}

function file(name: string, type: string, size = 1000) {
  const f = new File(['x'], name, { type })
  Object.defineProperty(f, 'size', { value: size })
  return f
}

async function pickFiles(wrapper: VueWrapper, files: File[]) {
  const input = wrapper.get('input[type="file"]')
  Object.defineProperty(input.element, 'files', {
    value: files,
    configurable: true,
  })
  await input.trigger('change')
  await settle()
}

describe('Galería', () => {
  it('sin álbumes invita a crear el primero', async () => {
    const fake = fakeApi()
    fake.on('GET /media/albums', { body: [] })
    const { wrapper } = await mountApp(PATH, fake)

    expect(wrapper.get('.empty-state__title').text()).toBe(
      'Todavía no hay álbumes.',
    )
    await button('+ Crear el primer álbum', wrapper).trigger('click')
    await settle()
    expect(
      [...document.querySelectorAll('[role="dialog"] h2')].map((h) =>
        h.textContent?.trim(),
      ),
    ).toContain('Nuevo álbum')
  })

  it('muestra los álbumes con su estado y filtra por publicados o privados', async () => {
    const fake = fakeApi()
    const { wrapper, router } = await mountApp(PATH, fake)

    expect(wrapper.get('h1').text()).toBe('Galería')
    const cards = wrapper.findAll('.album-card')
    expect(cards).toHaveLength(2)
    expect(cards[0]!.text()).toContain('Crear con las manos')
    expect(cards[0]!.text()).toContain('En revisión')
    expect(cards[1]!.text()).toContain('Publicado')
    // Sin álbum elegido no se puede subir
    expect(
      button('Elegir archivos', wrapper).attributes('disabled'),
    ).toBeDefined()

    await wrapper.get('#albumes-tab-publico').trigger('click')
    await settle()
    expect(
      fake.callsTo('GET /media/albums').at(-1)!.query.get('visibility'),
    ).toBe('publico')
    expect(wrapper.findAll('.album-card')).toHaveLength(1)
    expect(router.currentRoute.value.query.ver).toBe('publico')
  })

  it('con alguien sin permiso de imagen avisa y no deja publicar aunque se marque la revisión', async () => {
    const fake = fakeApi()
    const { wrapper } = await mountApp(`${PATH}?album=a-1`, fake)

    const panel = wrapper.get('.album')
    expect(panel.text()).toContain('Revisando')
    expect(panel.text()).toContain('En 1 foto aparece una persona sin permiso')
    expect(panel.findAll('.thumb.is-blocked')).toHaveLength(1)
    await panel.get('.review input').setValue(true)
    expect(
      button('Publicar en el sitio', panel).attributes('disabled'),
    ).toBeDefined()
    expect(panel.text()).toContain(
      'Primero quita o tapa a quien no tiene permiso de imagen.',
    )
  })

  it('publica solo con la revisión marcada cuando no hay avisos', async () => {
    const fake = fakeApi()
    fake.on('GET /media/albums/a-1', { body: album({ warnings: [] }) })
    fake.on('POST /media/albums/a-1/publish', {
      body: album({ warnings: [], visibility: 'publico' }),
    })
    const { wrapper } = await mountApp(`${PATH}?album=a-1`, fake)

    const panel = wrapper.get('.album')
    const publish = button('Publicar en el sitio', panel)
    expect(publish.attributes('disabled')).toBeDefined()
    expect(panel.text()).toContain('Se habilita cuando confirmes los permisos.')
    await panel.get('.review input').setValue(true)
    expect(publish.attributes('disabled')).toBeUndefined()
    await publish.trigger('click')
    await settle()
    expect(fake.callsTo('POST /media/albums/a-1/publish')[0]!.body).toEqual({
      permissionsReviewed: true,
    })
    expect(body().text()).toContain('Ya se ve en el sitio.')
    expect(wrapper.get('.album').text()).toContain('Quitar del sitio')
  })

  it('sube fotos a Cloudinary con la firma y las registra en el álbum', async () => {
    const fake = fakeApi()
    fake.on('POST /media/albums/a-1/upload-signature', {
      body: {
        uploadUrl: 'https://api.aspar.test/api/v1/cloudinary/upload',
        cloudName: 'demo',
        apiKey: 'clave',
        folder: 'aspar/albums/a-1',
        timestamp: 1700000000,
        allowedFormats: 'jpg,jpeg,png,webp',
        signature: 'firma',
      },
    })
    fake.on('POST /cloudinary/upload', {
      body: {
        public_id: 'aspar/albums/a-1/nueva',
        secure_url: 'https://res.cloudinary.com/demo/image/upload/v1/nueva.jpg',
        resource_type: 'image',
        width: 800,
        height: 600,
        bytes: 1000,
      },
    })
    fake.on('POST /media/albums/a-1/assets', { status: 201, body: asset() })
    // El navegador sube directo a Cloudinary (aquí, a la misma API simulada)
    vi.stubGlobal('fetch', fake.fetchMock)
    const { wrapper } = await mountApp(`${PATH}?album=a-1`, fake)

    await pickFiles(wrapper, [
      file('taller.jpg', 'image/jpeg'),
      file('notas.pdf', 'application/pdf'),
    ])

    expect(body().text()).toContain(
      '«notas.pdf» no es una foto JPG, PNG ni WEBP.',
    )
    expect(fake.callsTo('POST /cloudinary/upload')).toHaveLength(1)
    expect(fake.callsTo('POST /media/albums/a-1/assets')[0]!.body).toEqual({
      publicId: 'aspar/albums/a-1/nueva',
      url: 'https://res.cloudinary.com/demo/image/upload/v1/nueva.jpg',
      thumbnailUrl:
        'https://res.cloudinary.com/demo/image/upload/w_400/v1/nueva.jpg',
      kind: 'imagen',
      width: 800,
      height: 600,
      sizeBytes: 1000,
    })
    expect(body().text()).toContain('Subimos 1 foto a «Crear con las manos».')
    expect(wrapper.text()).toContain('Listo: 1 de 1 fotos')
  })

  it('un video no se sube: pide el enlace de YouTube', async () => {
    const fake = fakeApi()
    const { wrapper } = await mountApp(`${PATH}?album=a-1`, fake)

    await pickFiles(wrapper, [file('taller.mp4', 'video/mp4', 50_000_000)])

    expect(wrapper.text()).toContain(
      '«taller.mp4» es un video: súbelo a YouTube como «Oculto» y pega aquí su enlace.',
    )
    expect(
      fake.callsTo('POST /media/albums/a-1/upload-signature'),
    ).toHaveLength(0)
  })

  it('agrega un video de YouTube por su enlace', async () => {
    const fake = fakeApi()
    fake.on('POST /media/albums/a-1/videos', {
      status: 201,
      body: asset({ id: 'as-9', kind: 'video', provider: 'youtube' }),
    })
    const { wrapper } = await mountApp(`${PATH}?album=a-1`, fake)
    const form = wrapper.get('form[aria-label="Agregar un video de YouTube"]')

    await form.get('input').setValue('https://vimeo.com/123')
    await form.trigger('submit')
    await settle()
    expect(form.text()).toContain('Pega el enlace de un video de YouTube')
    expect(fake.callsTo('POST /media/albums/a-1/videos')).toHaveLength(0)

    await form.get('input').setValue(' https://youtu.be/dQw4w9WgXcQ?si=x ')
    await form.trigger('submit')
    await settle()

    expect(fake.callsTo('POST /media/albums/a-1/videos')[0]!.body).toEqual({
      url: 'https://youtu.be/dQw4w9WgXcQ?si=x',
    })
    expect(body().text()).toContain(
      'Agregamos el video a «Crear con las manos».',
    )
    expect((form.get('input').element as HTMLInputElement).value).toBe('')
  })

  it('si la API rechaza el video muestra el motivo', async () => {
    const fake = fakeApi()
    fake.on('POST /media/albums/a-1/videos', {
      status: 409,
      body: { detail: 'Ese video ya está en este álbum.' },
    })
    const { wrapper } = await mountApp(`${PATH}?album=a-1`, fake)
    const form = wrapper.get('form[aria-label="Agregar un video de YouTube"]')

    await form.get('input').setValue('youtu.be/dQw4w9WgXcQ')
    await form.trigger('submit')
    await settle()

    expect(form.text()).toContain('Ese video ya está en este álbum.')
  })

  it('si Cloudinary no está configurado lo dice en lugar de ofrecer la subida', async () => {
    const fake = fakeApi()
    fake.on('POST /media/albums/a-1/upload-signature', {
      status: 503,
      body: {
        detail: 'La subida de fotos y videos no está configurada (Cloudinary).',
      },
    })
    const { wrapper } = await mountApp(`${PATH}?album=a-1`, fake)

    await pickFiles(wrapper, [file('taller.jpg', 'image/jpeg')])
    expect(wrapper.text()).toContain(
      'La subida de fotos y videos no está configurada (Cloudinary).',
    )
    expect(wrapper.find('.drop').exists()).toBe(false)
  })

  it('no sube más de 10 archivos por vez', async () => {
    const fake = fakeApi()
    const { wrapper } = await mountApp(`${PATH}?album=a-1`, fake)

    await pickFiles(
      wrapper,
      Array.from({ length: 11 }, (_, i) => file(`f${i}.jpg`, 'image/jpeg')),
    )
    expect(wrapper.text()).toContain(
      'Elegiste 11 archivos: sube hasta 10 por vez.',
    )
    expect(
      fake.callsTo('POST /media/albums/a-1/upload-signature'),
    ).toHaveLength(0)
  })

  it('crea un álbum nuevo, privado, y lo deja abierto para subir', async () => {
    const fake = fakeApi()
    const created = album({
      id: 'a-9',
      title: 'Teatro de noviembre',
      assets: [],
      warnings: [],
      assetCount: 0,
    })
    fake.on('POST /media/albums', { status: 201, body: created })
    const { wrapper } = await mountApp(PATH, fake)

    await button('+ Nuevo álbum', wrapper).trigger('click')
    await settle()
    await button('Crear álbum').trigger('click')
    await settle()
    expect(body().text()).toContain('Escribe el nombre del álbum')
    await body().get('[role="dialog"] input').setValue('Teatro de noviembre')
    await button('Crear álbum').trigger('click')
    await settle()
    expect(fake.callsTo('POST /media/albums')[0]!.body).toEqual({
      title: 'Teatro de noviembre',
      description: '',
    })
    expect(wrapper.get('.album').text()).toContain('Teatro de noviembre')
    expect(wrapper.get('.album').text()).toContain(
      'Sube fotos o videos para publicarlo.',
    )
  })

  it('etiqueta a una persona de la foto y avisa si no tiene permiso de imagen', async () => {
    const fake = fakeApi()
    const patient = {
      id: 'p-7',
      name: 'Celia Flores',
      imageConsent: false,
    } as PatientSummary
    fake.on('GET /patients', {
      body: { items: [patient], total: 1, limit: 6, offset: 0 },
    })
    fake.on('PUT /media/assets/as-2/tags', {
      body: asset({
        id: 'as-2',
        tags: [{ patientId: 'p-7', name: 'Celia Flores', imageConsent: false }],
      }),
    })
    vi.useFakeTimers({ shouldAdvanceTime: true })
    const { wrapper } = await mountApp(`${PATH}?album=a-1`, fake)

    await wrapper.findAll('.thumb')[1]!.trigger('click')
    await settle()
    await body().get('#buscar-persona').setValue('celia')
    await vi.advanceTimersByTimeAsync(350)
    await settle()
    expect(fake.callsTo('GET /patients')[0]!.query.get('search')).toBe('celia')
    await body().get('.result').trigger('click')
    await settle()
    expect(body().text()).toContain(
      'Celia Flores no tiene permiso de imagen en su ficha.',
    )
    await button('Guardar personas').trigger('click')
    await settle()
    expect(fake.callsTo('PUT /media/assets/as-2/tags')[0]!.body).toEqual({
      patientIds: ['p-7'],
    })
    vi.useRealTimers()
  })

  it('Administración comparte una foto por WhatsApp; no si aparece alguien sin permiso', async () => {
    const fake = fakeApi()
    const open = vi.spyOn(window, 'open').mockReturnValue(null)
    const { wrapper } = await mountApp(`${PATH}?album=a-1`, fake)

    // La foto as-1 tiene a Miguel Rojas, sin permiso de imagen
    await wrapper.findAll('.thumb')[0]!.trigger('click')
    await settle()
    expect(
      button('Compartir por WhatsApp').attributes('disabled'),
    ).toBeDefined()
    await button('Cancelar').trigger('click')
    await settle()

    // La foto as-2 no tiene etiquetas: en la computadora se abre WhatsApp con el enlace
    await wrapper.findAll('.thumb')[1]!.trigger('click')
    await settle()
    await button('Compartir por WhatsApp').trigger('click')
    await settle()
    expect(open).toHaveBeenCalledWith(
      whatsappLink(
        'Crear con las manos\nhttps://res.cloudinary.com/demo/image/upload/dog.jpg',
      ),
      '_blank',
      'noopener',
    )
  })

  it('quien no es de Administración no ve «Compartir por WhatsApp»', async () => {
    const fake = fakeApi({
      body: sessionFor(
        { role: 'coordination', roleName: 'Coordinación' },
        ALL_PERMISSIONS,
      ),
    })
    const { wrapper } = await mountApp(`${PATH}?album=a-1`, fake)

    await wrapper.findAll('.thumb')[1]!.trigger('click')
    await settle()

    expect(body().text()).toContain('Personas en esta foto')
    expect(body().text()).not.toContain('Compartir por WhatsApp')
  })

  it('quita una foto del álbum y elimina un álbum privado, con confirmación', async () => {
    const fake = fakeApi()
    fake.on('DELETE /media/assets/as-2', { body: { message: 'ok' } })
    fake.on('DELETE /media/albums/a-1', { body: { message: 'ok' } })
    const { wrapper } = await mountApp(`${PATH}?album=a-1`, fake)

    await wrapper.findAll('.thumb')[1]!.trigger('click')
    await settle()
    await button('Quitar la foto del álbum…').trigger('click')
    await settle()
    await button('Quitar la foto').trigger('click')
    await settle()
    expect(fake.callsTo('DELETE /media/assets/as-2')).toHaveLength(1)

    await button('Eliminar el álbum…', wrapper.get('.album')).trigger('click')
    await settle()
    await button('Eliminar el álbum').trigger('click')
    await settle()
    expect(fake.callsTo('DELETE /media/albums/a-1')).toHaveLength(1)
    expect(wrapper.find('.album').exists()).toBe(false)
  })

  it('sin permiso de galería no entra a la pantalla', async () => {
    const fake = fakeApi({ body: VOLUNTEER_SESSION })
    const { router } = await mountApp(PATH, fake)
    expect(router.currentRoute.value.name).toBe('resumen')
  })
})

describe('Textos y archivos de la galería', () => {
  it('formatos, tamaños, miniaturas y cantidades', () => {
    expect(fileProblem(file('a.jpg', 'image/jpeg'))).toBeNull()
    expect(fileProblem(file('a.gif', 'image/gif'))).toContain(
      'no es una foto JPG',
    )
    // Una foto de celular de 12 MB se acepta: se comprime antes de subirla
    expect(
      fileProblem(file('a.jpg', 'image/jpeg', 12 * 1024 * 1024)),
    ).toBeNull()
    expect(
      fileProblem(file('a.jpg', 'image/jpeg', 41 * 1024 * 1024)),
    ).toContain('pesa más de 40 MB')
    expect(fileProblem(file('a.mp4', 'video/mp4'))).toContain('YouTube')
    expect(
      thumbnailUrl('https://res.cloudinary.com/d/image/upload/v1/a.jpg'),
    ).toBe('https://res.cloudinary.com/d/image/upload/w_400/v1/a.jpg')
    expect(assetCountLabel(24, 0)).toBe('24 fotos')
    expect(assetCountLabel(3, 1)).toBe('3 fotos y 1 video')
    expect(assetCountLabel(0, 0)).toBe('Sin fotos todavía')
  })
})

describe('Compresión de fotos', () => {
  /** Herramientas falsas: «decodifican» una foto del tamaño dado y codifican blobs. */
  function tools(
    width: number,
    height: number,
    produce: (type: string) => Blob | null,
  ) {
    const close = vi.fn()
    const encode = vi.fn(
      async (_s: unknown, _w: number, _h: number, type: string) =>
        produce(type),
    )
    const fake: ImageTools = {
      decode: async () => ({
        width,
        height,
        source: {} as CanvasImageSource,
        close,
      }),
      encode,
    }
    return { fake, encode, close }
  }

  const blob = (type: string, size: number) =>
    new Blob([new Uint8Array(size)], { type })

  it('el lado mayor queda en 2000 px como máximo, sin agrandar', () => {
    expect(scaledSize(4000, 3000)).toEqual({ width: 2000, height: 1500 })
    expect(scaledSize(3000, 4000)).toEqual({ width: 1500, height: 2000 })
    expect(scaledSize(800, 600)).toEqual({ width: 800, height: 600 })
  })

  it('achica una foto grande y la guarda en WEBP', async () => {
    const { fake, encode, close } = tools(4000, 3000, (type) =>
      blob(type, 400_000),
    )

    const result = await compressImage(
      file('IMG_0001.JPG', 'image/jpeg', 6_000_000),
      fake,
    )

    expect(result.name).toBe('IMG_0001.webp')
    expect(result.type).toBe('image/webp')
    expect(result.size).toBe(400_000)
    expect(encode).toHaveBeenCalledWith(
      expect.anything(),
      2000,
      1500,
      'image/webp',
      0.82,
    )
    expect(close).toHaveBeenCalled()
  })

  it('si el navegador no sabe hacer WEBP usa JPG', async () => {
    const { fake } = tools(4000, 3000, (type) =>
      type === 'image/webp' ? blob('image/png', 900_000) : blob(type, 500_000),
    )

    const result = await compressImage(
      file('foto.png', 'image/png', 6_000_000),
      fake,
    )

    expect(result.name).toBe('foto.jpg')
    expect(result.type).toBe('image/jpeg')
  })

  it('si la foto ya era chica y liviana se sube la original', async () => {
    const original = file('chica.jpg', 'image/jpeg', 50_000)
    const { fake } = tools(800, 600, (type) => blob(type, 80_000))

    expect(await compressImage(original, fake)).toBe(original)
  })

  it('si algo falla, o el navegador no puede comprimir, se sube la original', async () => {
    const original = file('rara.jpg', 'image/jpeg', 3_000_000)
    const broken: ImageTools = {
      decode: async () => {
        throw new Error('formato no soportado')
      },
      encode: async () => null,
    }

    expect(await compressImage(original, broken)).toBe(original)
    expect(await compressImage(original, null)).toBe(original)
  })
})

describe('Enlaces de YouTube', () => {
  it.each([
    'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
    'https://youtube.com/watch?v=dQw4w9WgXcQ&t=42s',
    'https://m.youtube.com/watch?feature=share&v=dQw4w9WgXcQ',
    'https://youtu.be/dQw4w9WgXcQ?si=compartido',
    'youtu.be/dQw4w9WgXcQ',
    'https://www.youtube.com/shorts/dQw4w9WgXcQ',
    'https://www.youtube.com/live/dQw4w9WgXcQ',
    '  https://www.youtube.com/embed/dQw4w9WgXcQ  ',
  ])('reconoce %s', (link) => {
    expect(youtubeId(link)).toBe('dQw4w9WgXcQ')
  })

  it.each([
    '',
    'https://www.youtube.com/',
    'https://www.youtube.com/watch?v=corto',
    'https://www.youtube.com/@asparbolivia',
    'https://evil.com/watch?v=dQw4w9WgXcQ',
    'https://youtube.com.evil.com/watch?v=dQw4w9WgXcQ',
    'javascript:alert(1)//youtu.be/dQw4w9WgXcQ',
  ])('rechaza «%s»', (link) => {
    expect(youtubeId(link)).toBeNull()
  })

  it('el reproductor usa youtube-nocookie', () => {
    expect(youtubeEmbedUrl('dQw4w9WgXcQ')).toBe(
      'https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ?rel=0',
    )
  })
})

describe('Compartir por WhatsApp', () => {
  const photo = {
    kind: 'imagen' as const,
    url: 'https://res.cloudinary.com/demo/image/upload/a.webp',
  }

  function tools(overrides: Partial<ShareTools> = {}) {
    const share = vi.fn<(data: ShareData) => Promise<void>>(async () => {})
    return {
      share,
      shareMock: share,
      canShare: vi.fn(() => true),
      fetch: vi.fn(async () => ({
        ok: true,
        blob: async () => new Blob(['x'], { type: 'image/webp' }),
      })) as unknown as typeof fetch,
      open: vi.fn(),
      ...overrides,
    }
  }

  it('en el celular comparte la foto misma', async () => {
    const fake = tools()

    expect(await shareAsset(photo, 'Taller', fake)).toBe('archivo')
    const data = fake.shareMock.mock.calls[0]![0]
    expect(data.text).toBe('Taller')
    expect(data.files![0]!.name).toBe('foto-aspar.webp')
    expect(fake.open).not.toHaveBeenCalled()
  })

  it('sin compartir archivos, o con un video, abre WhatsApp con el enlace', async () => {
    const noFiles = tools({ canShare: vi.fn(() => false) })
    expect(await shareAsset(photo, 'Taller', noFiles)).toBe('enlace')
    expect(noFiles.open).toHaveBeenCalledWith(
      'https://wa.me/?text=Taller%0Ahttps%3A%2F%2Fres.cloudinary.com%2Fdemo%2Fimage%2Fupload%2Fa.webp',
    )

    const video = tools()
    await shareAsset(
      { kind: 'video', url: 'https://www.youtube.com/watch?v=dQw4w9WgXcQ' },
      'Taller',
      video,
    )
    expect(video.shareMock).not.toHaveBeenCalled()
    expect(video.open).toHaveBeenCalled()
  })

  it('si cierra el menú de compartir no abre nada más', async () => {
    const fake = tools({
      share: vi.fn(async () => {
        throw new DOMException('cancelado', 'AbortError')
      }),
    })

    expect(await shareAsset(photo, 'Taller', fake)).toBe('cancelado')
    expect(fake.open).not.toHaveBeenCalled()
  })
})

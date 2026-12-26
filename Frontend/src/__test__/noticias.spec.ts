import { DOMWrapper } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'

import type { NewsOut } from '../api/types'
import { useToast } from '../composables/useToast'
import {
  ADMIN_SESSION,
  DASHBOARD,
  createApiFake,
  mountApp,
  settle,
  type ApiFake,
} from './apiFake'

const PATH = '/equipo/noticias'

afterEach(() => {
  document.body.innerHTML = ''
  useToast().clear()
  vi.restoreAllMocks()
})

function news(overrides: Partial<NewsOut> = {}): NewsOut {
  return {
    id: 'n-1',
    title: 'Celebramos el fin de año',
    body: 'Gracias a todas las familias.',
    status: 'borrador',
    publishedAt: null,
    createdAt: '2026-12-20T15:00:00Z',
    updatedAt: '2026-12-20T15:00:00Z',
    albumId: null,
    photoCount: 0,
    photosPublished: false,
    ...overrides,
  }
}

function fakeApi(items: NewsOut[] = [news()], session = ADMIN_SESSION) {
  return createApiFake({
    'GET /auth/me': { body: session },
    'GET /dashboard/summary': { body: DASHBOARD },
    'GET /news': { body: items },
    'GET /media/albums': { body: [] },
  })
}

function body() {
  return new DOMWrapper(document.body)
}

function button(text: string) {
  const found = body()
    .findAll('button')
    .find((b) => b.text().replace(/\s+/g, ' ').trim() === text)
  if (!found) throw new Error(`No hay un botón «${text}»`)
  return found
}

function field(label: string) {
  const found = body()
    .findAll('.field')
    .find((f) => f.get('label').text().replace('*', '').trim() === label)
  if (!found) throw new Error(`No hay un campo «${label}»`)
  return found.get('input, textarea')
}

function lastBody(fake: ApiFake, key: string) {
  const calls = fake.callsTo(key)
  return calls[calls.length - 1]!.body
}

describe('Noticias', () => {
  it('lista las noticias con su estado y cuántas fotos tienen', async () => {
    const fake = fakeApi([
      news({
        id: 'n-2',
        title: 'Taller de arte',
        status: 'publicada',
        publishedAt: '2026-12-21T15:00:00Z',
        albumId: 'alb-1',
        photoCount: 3,
        photosPublished: true,
      }),
      news(),
    ])
    const { wrapper } = await mountApp(PATH, fake)

    const rows = wrapper.findAll('.row')
    expect(wrapper.get('h1').text()).toBe('Noticias')
    expect(rows).toHaveLength(2)
    expect(rows[0]!.text()).toContain('Taller de arte')
    expect(rows[0]!.text()).toContain('Publicada')
    expect(rows[0]!.text()).toContain('3 fotos o videos')
    expect(rows[1]!.text()).toContain('Borrador')
    expect(rows[1]!.text()).toContain('Sin fotos')
  })

  it('sin noticias muestra cómo empezar', async () => {
    const { wrapper } = await mountApp(PATH, fakeApi([]))

    expect(wrapper.text()).toContain('Todavía no hay noticias.')
  })

  it('crea una noticia en borrador y luego ofrece agregarle fotos', async () => {
    const fake = fakeApi([])
    const created = news({ id: 'n-9', title: 'Aviso de enero' })
    fake.on('POST /news', { status: 201, body: created })
    const { wrapper } = await mountApp(PATH, fake)

    await button('+ Nueva noticia').trigger('click')
    await settle()
    expect(body().text()).toContain(
      'Guarda la noticia para agregarle fotos y videos.',
    )
    await field('Título').setValue('Aviso de enero')
    await field('Texto').setValue('  Volvemos el 10 de enero.  ')
    await body().get('form#editor-noticia').trigger('submit')
    await settle()

    expect(lastBody(fake, 'POST /news')).toEqual({
      title: 'Aviso de enero',
      body: 'Volvemos el 10 de enero.',
    })
    expect(fake.callsTo('GET /media/albums')[0]!.query.get('newsId')).toBe(
      'n-9',
    )
    expect(body().text()).toContain('Fotos y videos de la noticia')
    expect(wrapper.findAll('.row')).toHaveLength(1)
  })

  it('no guarda sin un título', async () => {
    const fake = fakeApi([])
    await mountApp(PATH, fake)

    await button('+ Nueva noticia').trigger('click')
    await settle()
    await body().get('form#editor-noticia').trigger('submit')
    await settle()

    expect(body().text()).toContain(
      'Escribe un título de al menos 3 caracteres.',
    )
    expect(fake.callsTo('POST /news')).toHaveLength(0)
  })

  it('publica y quita del sitio', async () => {
    const fake = fakeApi()
    const published = news({
      status: 'publicada',
      publishedAt: '2026-12-22T15:00:00Z',
    })
    fake.on('POST /news/n-1/publish', { body: published })
    fake.on('POST /news/n-1/unpublish', { body: news() })
    const { wrapper } = await mountApp(PATH, fake)
    await wrapper.get('.row').trigger('click')
    await settle()

    await button('Publicar en el sitio').trigger('click')
    await settle()
    expect(wrapper.get('.row').text()).toContain('Publicada')
    expect(body().text()).toContain('Se ve en «Noticias» del inicio del sitio.')

    await button('Quitar del sitio').trigger('click')
    await settle()
    expect(fake.callsTo('POST /news/n-1/unpublish')).toHaveLength(1)
    expect(wrapper.get('.row').text()).toContain('Borrador')
  })

  it('elimina un borrador después de confirmarlo', async () => {
    const fake = fakeApi()
    fake.on('DELETE /news/n-1', { body: { message: 'Noticia eliminada.' } })
    const { wrapper } = await mountApp(PATH, fake)
    await wrapper.get('.row').trigger('click')
    await settle()

    await button('Eliminar la noticia…').trigger('click')
    await settle()
    await button('Sí, eliminar').trigger('click')
    await settle()

    expect(fake.callsTo('DELETE /news/n-1')).toHaveLength(1)
    expect(wrapper.text()).toContain('Todavía no hay noticias.')
  })

  it('sin permiso de galería no se ofrecen las fotos', async () => {
    const fake = fakeApi([news()], {
      ...ADMIN_SESSION,
      permissions: ADMIN_SESSION.permissions.filter(
        (permission) => permission !== 'media:manage',
      ),
    })
    const { wrapper } = await mountApp(PATH, fake)
    await wrapper.get('.row').trigger('click')
    await settle()

    expect(body().text()).not.toContain('Fotos y videos de la noticia')
    expect(fake.callsTo('GET /media/albums')).toHaveLength(0)
  })
})

// Imprime entregables.html como PDF con el encabezado de la consultora y del proyecto en cada hoja.
// Lo llama generar.py; usa el Chromium de Playwright.
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname, join } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

const require = createRequire(import.meta.url)
const { chromium } = require('playwright')
const aqui = dirname(fileURLToPath(import.meta.url))

const browser = await chromium.launch()
const page = await browser.newPage()
await page.goto(pathToFileURL(join(aqui, 'entregables.html')).href, { waitUntil: 'load' })
await page.pdf({
  path: join(aqui, 'ENTREGABLES_SPRINTS.pdf'),
  format: 'Letter',
  printBackground: true,
  displayHeaderFooter: true,
  headerTemplate: readFileSync(join(aqui, 'encabezado.html'), 'utf8'),
  footerTemplate: readFileSync(join(aqui, 'pie.html'), 'utf8'),
  margin: { top: '26mm', bottom: '18mm', left: '16mm', right: '16mm' },
})
await browser.close()
console.log('PDF listo: docs/entregables/ENTREGABLES_SPRINTS.pdf')

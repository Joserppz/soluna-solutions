# Plan de mejoras para producción (diciembre 2026)

ASPAR va a usar el sistema de verdad, así que estas mejoras ya no son de la materia: se trabajan de forma continua. En diciembre el personal de ASPAR prueba el sistema; lo más urgente para ellos es el **almacenamiento** de fotos y videos.

## Qué pidió ASPAR

| Pedido | Estado |
| :--- | :--- |
| Videos guardados en YouTube y vistos en la página | ✅ Hecho (bloque 1): por enlace; la subida automática queda para el bloque 3 |
| Más espacio para las fotos | Compresión hecha (bloque 1); R2 en el bloque 3 |
| Subir fotos al publicar la actividad del sábado | ✅ Hecho (bloque 2): «Fotos del encuentro» en la ventana de la actividad |
| Subir fotos al publicar una **noticia** | ✅ Hecho (bloque 2): sección «Noticias» del equipo y del inicio del sitio |
| Compartir esas fotos por WhatsApp, solo administradores | ✅ Hecho (bloque 2): botón en cada foto de la galería |
| Ubicación del lugar (mapa) en la página principal | ✅ Hecho (bloque 2): se activa al escribir la dirección en «Contenido» |
| «Faltan muchos detallitos» | Saldrán de las pruebas de ASPAR |

## Por qué YouTube y Cloudflare R2

El plan gratuito de Cloudinary (25 créditos al mes, 1 GB de ancho de banda de video) no alcanza para lo que ASPAR va a subir. Ningún servicio es gratis y sin límite, así que se reparte:

| Contenido | Dónde | Límite gratuito |
| :--- | :--- | :--- |
| Videos | YouTube, como «Oculto» | Sin límite de espacio |
| Fotos (comprimidas en el navegador a unos 300–500 KB) | Cloudflare R2 | 10 GB, unas 20.000–30.000 fotos; sin costo por verlas |
| Documentos de pacientes | Supabase, como ahora (ADR-005) | Sin cambios |

Las cuentas se preparan con la guía [CUENTAS_YOUTUBE_Y_R2.md](../despliegue/CUENTAS_YOUTUBE_Y_R2.md).

## Bloques

**Pendiente fuera del código** (no bloquea los bloques 1 y 2):
- Canal de YouTube de ASPAR: lo crea otra persona con la guía.
- R2 en la cuenta de Cloudflare que ya existe: activar, crear el bucket, CORS y clave.
- Pedir a ASPAR la dirección exacta del lugar y qué entienden por «noticia».

**Bloque 1: almacenamiento**
1. Comprimir las fotos en el navegador antes de subirlas.
2. Videos por enlace de YouTube, vistos incrustados en la galería.
3. Dejar de subir videos a Cloudinary.

**Bloque 2: actividades, noticias, WhatsApp y mapa**

4. Subir fotos desde la actividad del sábado.
5. Noticias: crear, adjuntar fotos y publicar en el sitio.
6. Botón «Compartir por WhatsApp», solo para administradores.
7. Mapa con la ubicación en la página principal, editable desde «Contenido del sitio».

**Bloque 3: R2 y cierre** (necesita las cuentas)

8. Subir las fotos a R2 y mover las que ya están en Cloudinary.
9. Aviso de espacio usado para el administrador (SCRUM-149, SCRUM-151).
10. Subida automática a YouTube, cuando Google apruebe la revisión.
11. Actualizar ADR-010, la guía de despliegue y el manual.

## Tiempo estimado (con IA)

| | IA programando | Equipo revisando y probando |
| :--- | :--- | :--- |
| Bloque 1 | 1–2 h | 2–3 h |
| Bloque 2 | 3–5 h | 5–7 h |
| Bloque 3 | 2–4 h | 3–5 h |
| Pruebas y documentación | incluidas | 1–2 h |
| **Total** | **6–11 h** | **11–17 h** |

Unos 4 a 7 días si cada bloque se revisa apenas está listo. La revisión de Google para la subida automática puede tardar semanas; mientras tanto se usa la opción de pegar el enlace.

## Buenas prácticas

- **Un cambio pequeño por vez**, en su rama, con su pull request y las pruebas en verde.
- **Alguien del equipo lee y prueba** cada cambio antes de pasarlo a producción.
- **Copia de la base** antes de cada migración.
- **Ninguna clave** en el chat, en WhatsApp ni en el repositorio: solo en Secret Manager.
- **Las cuentas son de ASPAR** (YouTube, Google); el equipo entra como administrador.
- **Privacidad:** solo se suben videos y fotos de personas con permiso de uso de imagen; los videos van como «Oculto».
- **Anotar lo que pide ASPAR** en Jira, para no perder los «detallitos».
- Probar en el celular, porque el personal sube desde ahí.

# Cuentas de YouTube y Cloudflare R2 para la galería

Guía para quien prepare las cuentas. No hace falta programar: al terminar, se entregan los datos de la sección «Qué entregar» a quien mantiene el sistema. El plan completo está en [PLAN_MEJORAS_PRODUCCION.md](../scrum/PLAN_MEJORAS_PRODUCCION.md).

| Servicio | Para qué | Costo |
| :--- | :--- | :--- |
| **YouTube** | Guardar y reproducir los **videos** | Gratis, sin límite de espacio |
| **Cloudflare R2** | Guardar las **fotos** (comprimidas) | Gratis hasta 10 GB (unas 20.000–30.000 fotos); después, 0,015 USD por GB al mes |

> **Nunca** pegues contraseñas, claves ni códigos en el chat, en WhatsApp ni en el repositorio. Las claves secretas se cargan una sola vez en Secret Manager de Google Cloud (paso 3.4 y 4.4).

---

## 1. Antes de empezar: de quién son las cuentas

- La cuenta de Google y el canal de YouTube deben ser **de ASPAR** (un correo de la asociación), no de un estudiante. Si el equipo se va, el canal y los videos se quedan con ASPAR.
- Agrega a quien mantiene el sistema como **administrador** del canal, en vez de compartir la contraseña.
- Activa la **verificación en dos pasos** en todas las cuentas.
- Anota en un lugar seguro de ASPAR quién es el dueño de cada cuenta.

---

## 2. YouTube, fase A: canal de la fundación (30 minutos)

Con esto ya funciona la opción de **pegar el enlace** del video en la galería.

1. Con la cuenta de Google de ASPAR, entra a YouTube → foto de perfil → **Crear un canal**. Nombre: el de la asociación.
2. **Verifica el canal** con un teléfono, en <https://www.youtube.com/verify>. Sin esto, los videos no pueden durar más de 15 minutos.
3. En **YouTube Studio → Configuración → Canal → Configuración avanzada**, elige la audiencia del canal. Si los videos están pensados para niños, marca «Sí, es contenido para niños»: los videos se siguen pudiendo incrustar en la página, pero se desactivan los comentarios.
4. En **YouTube Studio → Configuración → Permisos**, invita a quien mantiene el sistema como **Administrador**.
5. Regla para el personal al subir un video:
   - **Visibilidad: «Oculto»** (no «Público» ni «Privado»). Un video privado no se puede ver en la página.
   - Solo videos de personas que **dieron su permiso de uso de imagen**. Un video oculto lo puede ver cualquiera que tenga el enlace.
   - Deja activada la opción **«Permitir inserción»** (viene activada).

## 3. YouTube, fase B: subida automática desde la página (1–2 horas, más la espera de Google)

Solo hace falta para que el personal suba el video **desde la página de ASPAR** sin abrir YouTube. Mientras no esté lista, se usa la fase A.

### 3.1 Proyecto en Google Cloud

Usa el mismo proyecto de Google Cloud donde corre la API (Cloud Run), o crea uno nuevo llamado `aspar-youtube`.

1. **APIs y servicios → Biblioteca** → busca **YouTube Data API v3** → **Habilitar**.

### 3.2 Pantalla de consentimiento

1. **APIs y servicios → Pantalla de consentimiento de OAuth** (o «Google Auth Platform»).
2. Tipo de usuario: **Externo**. Nombre de la app: «Galería ASPAR». Correo de asistencia: el de ASPAR.
3. Permisos (scopes): agrega `https://www.googleapis.com/auth/youtube.upload`.
4. **Publica la app** («Publicar app» / estado **En producción**). ⚠️ Si se queda en «Prueba», la autorización **vence a los 7 días** y la subida deja de funcionar.
   - Google mostrará la advertencia «Google no verificó esta app» al autorizar. Es normal: solo la cuenta de ASPAR la autoriza una vez. Se elige **Configuración avanzada → Ir a Galería ASPAR**.

### 3.3 Credencial OAuth

1. **APIs y servicios → Credenciales → Crear credenciales → ID de cliente de OAuth**.
2. Tipo: **Aplicación web**. Nombre: `aspar-api`.
3. URI de redireccionamiento autorizado: `https://developers.google.com/oauthplayground`.
4. Guarda el **ID de cliente** y el **secreto del cliente**.

### 3.4 Autorizar la cuenta de ASPAR y guardar las claves

1. Entra a <https://developers.google.com/oauthplayground> → engranaje ⚙️ → marca **Use your own OAuth credentials** y pega el ID y el secreto del cliente.
2. En el paso 1, escribe `https://www.googleapis.com/auth/youtube.upload` → **Authorize APIs** → inicia sesión **con la cuenta de ASPAR dueña del canal**.
3. En el paso 2, **Exchange authorization code for tokens** → copia el **Refresh token**.
4. En **Cloud Shell**, guarda las dos claves secretas en Secret Manager (no las pegues en ningún otro lado):

```bash
printf '%s' '<secreto del cliente>' | gcloud secrets create aspar-youtube-client-secret --data-file=-
```

```bash
printf '%s' '<refresh token>' | gcloud secrets create aspar-youtube-refresh-token --data-file=-
```

5. En el mismo lugar, revoca el acceso de OAuth Playground si quieres: el refresh token sigue funcionando para la API.

### 3.5 Revisión de Google (la parte lenta)

Google deja **privados** los videos que sube una app nueva hasta que la app pasa su revisión de cumplimiento. Un video privado no se ve en la página.

1. Llena el formulario: <https://support.google.com/youtube/contact/yt_api_form> → «YouTube API Services - Audit and Quota Extension Form».
2. Explica el uso: «Una asociación sin fines de lucro sube videos de sus actividades, como ocultos, a su propio canal desde su sistema interno, y los muestra incrustados en su sitio».
3. La respuesta puede tardar **semanas**. Avisa a quien mantiene el sistema cuando llegue la aprobación.

---

## 4. Cloudflare R2: fotos (30–45 minutos)

Usa la **misma cuenta de Cloudflare** donde está el sitio (Cloudflare Pages).

### 4.1 Activar R2

1. Panel de Cloudflare → **R2 Object Storage** → **Activar / Purchase R2 Plan**.
2. Cloudflare pide una **tarjeta o PayPal** aunque se use solo la parte gratuita. No cobra mientras no se pasen de 10 GB.
3. Crea una alerta: **Notificaciones → Agregar → Billing / Usage** para recibir un correo si hay algún cobro.

### 4.2 Crear el bucket

1. **R2 → Create bucket**. Nombre: `aspar-galeria`. Ubicación: automática. Clase: **Standard** (la parte gratuita no cubre «Infrequent Access»).
2. **No** actives el acceso público por `r2.dev`: Cloudflare lo limita y no es para producción. Las fotos se mostrarán a través del mismo sitio de Pages (eso lo configura quien mantiene el sistema).

### 4.3 CORS del bucket

Para que el navegador pueda subir las fotos directo al bucket: **bucket → Settings → CORS Policy → Add**, y pega (cambia la dirección por la del sitio):

```json
[
  {
    "AllowedOrigins": ["https://<tu-proyecto>.pages.dev"],
    "AllowedMethods": ["PUT"],
    "AllowedHeaders": ["content-type"],
    "MaxAgeSeconds": 3600
  }
]
```

### 4.4 Clave de acceso para la API

1. **R2 → Manage R2 API Tokens → Create API token**.
2. Permiso: **Object Read & Write**, solo para el bucket `aspar-galeria`. Sin fecha de vencimiento (o anota cuándo vence).
3. Guarda el **Access Key ID**, el **Secret Access Key** y el **endpoint** (`https://<account-id>.r2.cloudflarestorage.com`). Cloudflare muestra el secreto **una sola vez**.
4. En **Cloud Shell**, guarda el secreto en Secret Manager:

```bash
printf '%s' '<Secret Access Key>' | gcloud secrets create aspar-r2-secret --data-file=-
```

---

## 5. Qué entregar a quien mantiene el sistema

Datos **no secretos** (se pueden mandar por mensaje):

| Dato | Ejemplo |
| :--- | :--- |
| Correo de la cuenta de Google de ASPAR | `galeria@…` |
| Enlace del canal de YouTube | `https://www.youtube.com/@…` |
| ¿Canal verificado? | Sí / No |
| ID de cliente de OAuth (fase B) | `123…apps.googleusercontent.com` |
| Estado de la revisión de Google (fase B) | Enviada el … / Aprobada el … |
| ID de cuenta de Cloudflare | `abc123…` |
| Nombre del bucket | `aspar-galeria` |
| Access Key ID de R2 | `…` |
| Endpoint de R2 | `https://<account-id>.r2.cloudflarestorage.com` |

Datos **secretos**: **no se mandan**. Solo se confirma que quedaron en Secret Manager con estos nombres:

- `aspar-youtube-client-secret`
- `aspar-youtube-refresh-token`
- `aspar-r2-secret`

## 6. Lista para marcar

- [ ] Cuenta de Google de ASPAR con verificación en dos pasos
- [ ] Canal de YouTube creado y verificado
- [ ] Audiencia del canal configurada
- [ ] Quien mantiene el sistema agregado como administrador del canal
- [ ] (Fase B) YouTube Data API v3 habilitada
- [ ] (Fase B) Pantalla de consentimiento **en producción**
- [ ] (Fase B) ID de cliente OAuth creado
- [ ] (Fase B) Refresh token y secreto en Secret Manager
- [ ] (Fase B) Formulario de revisión de Google enviado
- [ ] R2 activado, con alerta de cobro
- [ ] Bucket `aspar-galeria` creado, sin `r2.dev`
- [ ] CORS configurado con la dirección del sitio
- [ ] Token de R2 creado y secreto en Secret Manager
- [ ] Datos de la sección 5 entregados

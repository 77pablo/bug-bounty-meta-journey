# Sesión 02 — Caza real en Meta (superficie: roles/permisos)

**Inicio:** 2026-11-27 · Todo legal, manual, entre 2 cuentas propias (A y B).

## 🎯 Superficie elegida: Roles y permisos de Página / Business
**Por qué:** es la superficie más rica en IDs manipulables (`page_id`, `business_id`,
`asset_id`, `target_user_id`) **y** en lógica de permisos por rol. Combina las 2 clases
que mejor pagan para un novato:
- **IDOR / BOLA** (Broken Object Level Authorization): acceder a un objeto que no es tuyo cambiando su ID.
- **BFLA** (Broken Function Level Authorization): hacer una acción reservada a un rol superior
  llamando al endpoint directo, aunque la UI te esconda el botón. (Categoría "page admin disclosure" ~$5k.)

## 🧪 Montaje (lo hace Pablo, 1 vez)
- [ ] **Cuenta A** (dueña): crear una **Página** nueva. A = admin con control total.
- [ ] **Cuenta B** (limitada): A invita a B a la Página con un **rol reducido**
      (p.ej. solo "Contenido" o "Analista de estadísticas", NO control total).
- [ ] Opcional 2ª Página desde B (que A no administra) → para probar IDOR puro de `page_id`.
- [ ] Burp Suite abierto, navegador integrado, interceptando.

## 🔁 El bucle de prueba (por cada acción sensible)
1. Con **A** (admin), haz la acción sensible en la UI (p.ej. "añadir admin", "ver facturación",
   "editar ajustes de Página"). Burp captura la petición → guárdala.
2. Fíjate en el `doc_id`/`fb_api_req_friendly_name` y en las `variables` (los IDs).
3. Manda esa MISMA petición a **Repeater**, pero cambiando la sesión por la de **B**
   (cookies + `fb_dtsg` de B) → ¿el rol limitado puede ejecutar la acción de admin? = **BFLA**.
4. O deja la sesión de A y cambia el `page_id`/`asset_id` por el de la 2ª Página (de B, que A no administra)
   → ¿te deja actuar/leer sobre algo que no administras? = **IDOR/BOLA**.
5. Lee la respuesta: ¿devolvió datos ajenos o ejecutó la acción? → candidato a bug.
   ¿"permission denied"/vacío? → seguro, documentar y pasar a la siguiente.

## 🎯 Acciones sensibles a probar (checklist)
- [ ] Añadir / quitar un administrador de la Página (desde el rol limitado)
- [ ] Cambiar ajustes de la Página (nombre, usuario, categoría)
- [ ] Ver facturación / métodos de pago / cuenta publicitaria conectada
- [ ] Ver estadísticas completas / exportar audiencia (desde rol que no debería)
- [ ] Leer la lista de admins y sus datos (disclosure)
- [ ] Transferir propiedad / aceptar solicitudes de activos de Business
- [ ] Publicar/eliminar contenido o responder mensajes desde rol sin ese permiso

## 🧬 Patrones REALES decodificados (de bugs ya pagados y parcheados)

> Estos bugs **ya están arreglados** — NO sirve reenviar estos endpoints. Lo que importa
> es el **patrón**: así se ve una petición ganadora, para que reconozcas un análogo nuevo.

### Patrón 1 — BFLA en ajuste de Página (💎 el molde a imitar)
**"Change the profanity filter for any Facebook page"** — Philippe Harewood, $750 (2020).
- **Qué:** cambiar un ajuste de una Página **sin ser admin**.
- **La petición (mutación GraphQL):**
  ```
  POST /api/graphql/
  doc_id = 2775555902540880
  variables = { input: { actor_id: <TU_cuenta>, page_id: <Página_víctima>,
                         profanity_setting: "FILTER_MEDIUM", client_mutation_id: "..." } }
  ```
- **El fallo:** el servidor aceptaba la mutación sin verificar que `actor_id` tuviera rol sobre `page_id`.
- **Para nosotros:** busca CUALQUIER mutación de ajuste de Página (`...MutationInput` con `page_id` + `actor_id`)
  disparada por un admin, y reemíte desde la sesión de B (rol limitado). ¿La aplica? → BFLA.

### Patrón 2 — IDOR de lectura por `pageID` (sin ningún rol)
**"View orders and financial reports lists for any page shop"** — ysamm, $500.
- **La petición:** `POST /api/graphql/`, `doc_id=2036256919799956`, `variables={"pageID":"<víctima>","first":20,...}`.
- **El fallo:** devolvía la lista de reportes sin comprobar que fueras admin de esa `pageID`.
- **Para nosotros:** toda consulta de **lectura** que lleve `pageID`/`businessID` en variables es candidata:
  cambia el ID por el de una Página que no administras y mira si te devuelve datos.

### Patrón 3 — Saltarse el consentimiento al asignar rol
**"Add users to roles without invitation consent"** — Philippe Harewood.
- **La petición:** `POST /media/manager/page_task_permissions/` con
  `{action_type:'ADD_PERSON', page_id, user_id, tasks:[...]}`.
- **El fallo:** asignaba el rol sin que el invitado aceptara.
- **Para nosotros:** fíjate en el flujo de invitar/aceptar roles; ¿se puede forzar el ADD_PERSON o saltarse un paso?

### Lo que nos enseñan juntos
1. Casi todo es `POST /api/graphql/` con `doc_id` + `variables`. Los **IDs viven en `variables`**.
2. El `actor_id` dentro del input es **tu** cuenta → el servidor debería cruzarlo con los permisos sobre `page_id`.
3. **Mutaciones de ajustes** (cambiar algo) = BFLA. **Queries con `pageID`** (leer algo) = IDOR de lectura.
4. Son superficies de **comercio/tienda, roles, ajustes** de Página — ahí es donde Meta ha fallado antes.

## 📚 Catálogo de bugs análogos para estudiar (todos parcheados — inspiración)
Roles/permisos: Brand Collabs on behalf of admins (2024) · Request Review sin rol (2021) ·
Partners Portal priv-esc (2020) · PageAnalyst se hace Moderator de Grupo (2019).
Admin disclosure: reveal page admin ($4,500) · via Reel ($1,000) · via Appointments (2025) · payout details.
Business/comercio: Campaign Planner share-link IDOR ($5,375, 2025) · Data Sources IDOR GraphQL (2023) ·
borrar tarjetas guardadas · ver/cambiar cuenta de pago · leads form details.
> La categoría **comercio/tienda de Página** (orders, financial reports, payment account) ha dado
> varios bugs y suele estar **menos mirada** que el core. Buena primera parada.

## 📋 Registro de pruebas
| # | Acción probada | Endpoint (doc_id / nombre) | ID cambiado | Sesión usada | Resultado | ¿Bug? |
|---|----------------|----------------------------|-------------|--------------|-----------|-------|
|   |                |                            |             |              |           |       |

## 🧠 Recordatorios
- GraphQL de Meta: endpoint `POST /api/graphql/`. Los IDs van en `variables` (a veces base64
  de `app_id:type:numero` — se pueden decodificar para entender; tú tienes el ID de B **legítimamente** porque es tuyo).
- `fb_dtsg` (token CSRF) debe ser el de la sesión que actúa, o la petición se rechaza.
- **URL firmada de CDN accesible ≠ bug** (lección sesión 01). El bug es que el servidor te
  **entregue** datos o **ejecute** una acción sobre algo ajeno sin verificar permisos.
- Si por error accedes a datos reales ajenos: parar, no guardar, avisar en el reporte.
- Nunca publicar capturas con cookies / `fb_dtsg` / tokens.

## 🔑 Asignación de cuentas (FIJA — confirmada por Pablo, Opción 1)
- **A = dueña/admin = Pablo Espinoza (cuenta real)** (navegador normal). Creó la Página "PruebaSeguridadpe" el 2026-11-27. Tiene todos los permisos.
- **B = limitada = Pablo Vega** (`pablodaniel282828@gmail.com`, perfil ~61596717493751) (navegador de Burp). Invitación aceptada el 2026-11-27. Debe tener acceso de Facebook PARCIAL: solo **"Contenido"**. Quedan fuera a propósito: Permisos (roles), Anuncios (facturación), Estadísticas, Mensajes, Eliminación → esos son los objetivos de BFLA.  ⚠️ VERIFICAR nivel de permiso desde el lado admin antes de empezar.
> Daniel Oliver descartado (confusión de correos). B es Pablo Vega.
> Nota: las etiquetas "atacante/víctima" de la sesión 01 NO se arrastran; eran para el test de foto privada.

---

## 🔖 PUNTO DE GUARDADO (2026-11-27, noche) — DÓNDE RETOMAR

**Objetivo vivo:** BFLA / page-takeover en roles de Página (clase que paga hasta $50k).

### Montaje YA HECHO ✅
- Página **"PruebaSeguridadpe"** creada por **Pablo Espinoza** (cuenta real = A/admin, control total).
- **Pablo Vega** (B, `pablodaniel282828@gmail.com`) añadida con **CONTROL PARCIAL**:
  puede todo (Contenido, Mensajes, Comunidad, Anuncios, Estadísticas) **MENOS 3 cosas** →
  **conceder acceso a otros**, **eliminar personas**, **eliminar la página**. Esas 3 = nuestros objetivos BFLA.

### Cableado de navegadores
- **B (Pablo Vega) → navegador de Burp** (su tráfico SÍ se captura). ✅
- **A (Pablo Espinoza) → Brave** (NO proxyficado).
- El navegador de Burp (cuenta de prueba) **no tiene "Agregar cuenta"**, solo "Cerrar sesión".

### ⏭️ EL PRÓXIMO PASO EXACTO (PASO 7-10)
1. En el **navegador de Burp**: cerrar sesión de Vega → **iniciar sesión como Pablo Espinoza** ahí
   (el acceso de Vega NO se pierde, está en el servidor).
2. Como Espinoza (ya capturado por Burp): Config → **Acceso a la página** → clic en Pablo Vega →
   activar **Control total** y guardar, luego quitarlo y guardar (revertir). Esto dispara la
   **mutación de cambiar acceso** 2 veces.
3. Burp → HTTP history → filtro `graphql` → hallar la `POST /api/graphql/` del guardado →
   anotar **doc_id**, **fb_api_req_friendly_name**, **variables** (page_id + id de Vega) →
   clic derecho → Copy to file → `cambiar-acceso.txt`.
4. Sanear: `python herramientas/sanear-peticion.py cambiar-acceso.txt` → pegársela a Claude.
5. Volver a entrar como **Pablo Vega** en el navegador de Burp. Tomar una `graphql` reciente de
   Vega → Repeater → cambiar su `doc_id`+`variables` por los de la mutación de acceso, pidiendo
   subir a **la propia Vega a control total**. Mantener cookies/fb_dtsg de Vega (ya van en la petición).
   Send. **¿El servidor la obedece pese a ser parcial? → page takeover.** 🎯

### Herramientas listas (en `herramientas/`)
- `sanear-peticion.py` — quita cookies/fb_dtsg/jazoest/correos antes de compartir una petición.
- `decodificar-id.py` — entiende los IDs de Meta.

### Si el navegador de Burp da lata con el login-swap
Alternativa: proxyficar Brave a través de Burp (instalar cert de Burp + `--proxy-server=127.0.0.1:8080`).

---

## 🔬 CAPTURA LOGRADA (2026-11-28) — mutación de eliminar admin

**Objetivo #2 (eliminar persona / takeover) — petición identificada:**
- `fb_api_req_friendly_name = ProfilePlusRemoveCoreAppAdminMutation`
- `doc_id = 24066063156313418`
- `variables.input`: `additional_profile_id`=<Página>, `admin_id`=<persona a quitar>, `grant_full_control`, `actor_id`=<Página>, `client_mutation_id`.

**IDs (fijos):**
- Página "PruebaSeguridadpe" = **61596717493751**
- Pablo Vega (B, limitada) = **61596736301901**
- Pablo Espinoza (A, dueña real) = **61555823107244**

**Hallazgo de seguridad:** antes de eliminar, Meta exige **re-autenticación** (`ProfilePlusMarkReauthedMutation`, que lleva la contraseña cifrada `#PWD_BROWSER`). ⚠️ Esa petición NUNCA se guarda ni se comparte.

### Prueba BFLA pendiente (el verdadero test)
Reenviar `ProfilePlusRemoveCoreAppAdminMutation` **desde la sesión de Pablo Vega** (control parcial), con `admin_id`=**61555823107244** (Espinoza, la dueña), para ver si el servidor la obedece.
- Si la ejecuta → **page takeover**. Si da "permission denied" → el rol se valida (seguro). Si pide re-auth → control de re-autenticación activo (anotar).
- Cómo: tomar una `graphql` de la sesión de Vega (c_user=61596736301901) en el navegador de Burp → Send to Repeater → cambiar `doc_id`+`variables`+`friendly_name` por los de esta mutación (admin_id=Espinoza), manteniendo cookies/fb_dtsg de Vega → Send.

---

## 📌 CIERRE PARCIAL (2026-11-28)

**Resultado del test de quitar admin desde Pablo Vega: INCONCLUSO.**
- Meta respondió `noncoercible_variable_value` (código 1675012): rechazó el formato de las variables **antes** de evaluar permisos. No prueba autorización en ningún sentido.
- No se repitió con variaciones (eso sería fuzzing contra producción).

**Historial de administración (fuente oficial):**
- 27-nov 22:39 — se dio control parcial a Pablo Vega (por la invitación).
- 28-nov 01:40 — se eliminó a Pablo Vega de la página **desde la cuenta de Pablo Espinoza, con el botón oficial** (captura legítima de la mutación de quitar admin).
- 28-nov — Pablo Vega re-agregada con control parcial y acepta la invitación.

**Próxima superficie:** conceder acceso (`grant`). Plan: leer la petición **oficial** de conceder acceso (sin reenviarla), comparar parámetros (`grant_full_control`, `admin_id`, `actor_id`) y solo entonces decidir una prueba. Regla: nada de variaciones contra producción; una sola prueba con respuesta clara.

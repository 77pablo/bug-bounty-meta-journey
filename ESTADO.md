# Bug Bounty (Meta) — Ruta de aprendizaje y progreso

> Bitácora pública de mi camino aprendiendo **bug bounty web**, enfocado en el
> programa oficial **Meta Bug Bounty** (bugbounty.meta.com). Todo el trabajo es
> **legal, manual y entre cuentas propias**, dentro de las reglas del programa.
> Última actualización: 2026-11-29.

## 🎯 Objetivo
Aprender a encontrar y reportar vulnerabilidades web reales, de forma **legal y autorizada**,
empezando por labs de práctica y escalando hacia el programa real de Meta.
Parte de mi meta de llegar a ingeniero en ciberseguridad.

## ✅ Elegibilidad (programa Meta)
- [x] Mayor de edad → elegible sin permiso de tutor
- [x] País OK (no bajo sanciones de EE.UU.)
- [x] No vinculado a Meta (empleado/contratista/familiar)

## 🚫 Las 4 reglas de oro (romperlas = baneo o delito — Ley 21.459 Chile / CFAA EE.UU.)
1. **Nunca tocar la cuenta de otra persona.** Solo cuenta propia o cuentas de prueba.
2. **Nada de testing automatizado** sin autorización. Prohibido DoS, spam, ingeniería social, escáner masivo.
3. **No explotar más allá de demostrar el bug.** Si accedes a datos sin querer: parar, avisar, borrar, no compartir.
4. **Un reporte por bug**, por el formulario oficial.

> Respetando esto, el **"safe harbor"** de Meta da autorización legal explícita (incluso bajo CFAA) para testear lo que está en scope.

## 🧰 Herramientas del programa Meta (requieren login propio)
| Herramienta | Para qué |
|---|---|
| Cuentas de prueba / FBDL | Crear cuentas de juguete para testear sin tocar usuarios reales |
| SSRF Validator | Confirmar SSRF (URLs internas) |
| Graph API Explorer | Llamar a la Graph API desde una UI |
| Access Token Debugger | Inspeccionar tokens de acceso (solo los propios) |

## 🗺️ Scope del programa
Facebook · Instagram/Threads · WhatsApp · Messenger · Meta AI (meta.ai) · Muse (muse.ai) ·
Meta Quest · Ray-Ban Meta · código abierto (github.com/facebook, github.com/facebookincubator) · Free Basics.
**Fuera de scope:** fbsbx.com, fbrell.com (sandboxes), ray-ban.com, apps/sitios de terceros.

## 💰 Recompensas (realismo)
- Mínimo: **$500 USD**. Máximos por categoría son para bugs muy difíciles ($300K RCE móvil, $130K account takeover...).
- Realista para empezar: **IDOR / lógica de permisos** ($500–$5K).
- Se paga al **primero** que reporta.

## 📚 Ruta de aprendizaje (fases)
### Fase 1 — Fundamentos en laboratorio legal
Practicar en **PortSwigger Web Security Academy** (gratis, legal, estándar de la industria).
Orden de clases: **IDOR/Access control** → XSS → SSRF → lógica de negocio → auth/2FA.

### Fase 2 — Entorno real de Meta
Registrarse, leer terms/scope, preparar cuentas de prueba.

### Fase 3 — Caza en scope de Meta
Reproducir la clase de bug aprendida entre cuentas propias. Empezar por superficies menos saturadas.

### Fase 4 — Reporte profesional
Redactar reporte claro (impacto, pasos de reproducción, PoC).

## 📈 PROGRESO
- [x] Cuenta en PortSwigger Web Security Academy
- [x] **Lab IDOR 1 resuelto** — "Insecure direct object references" (2026-11-26)
- [x] **Lab IDOR 2 resuelto** — "User ID controlled by request parameter" (2026-11-26)
- [x] Registrado como investigador en bugbounty.meta.com + leídos terms/scope
- [x] Burp Suite instalado y aprendido (intercept, modify, Repeater)
- [x] **Primer test de IDOR real en Meta** (entre cuentas propias) — investigación completa
- [ ] Más labs de Access Control (unpredictable IDs, roles, admin)
- [x] **Superficie: roles de Páginas — CERRADA, sin bug** (SESIÓN 02-03, 2026-11-28). 6 tests, todos seguros:
  1. BFLA grant control total → rechazado (error 1675030)
  2. BFLA quitar admin → error de formato (1675012), no concluyente
  3. Admin disclosure (profile_owner en página ajena) → no filtra persona
  4. IDOR Insights (analytics de otra Página) → estructura sí, datos bloqueados (TofuErrorQueryResult)
  5. IDOR AdminPermissions (__user swap) → 302 forced_account_switch
  6. IDOR Admin History (pageID swap) → admin list vacía, protegido
- [x] **Superficie: Meta AI (meta.ai) — CERRADA, sin bug** (SESIÓN 03, 2026-11-29). 4 tests IDOR, todos seguros:
  1. Leer conversación ajena (conversationId swap) → `null`
  2. Leer imagen/media ajena (mediaId swap) → `null`
  3. Escribir modo conversación ajena (updateConversationMode) → GqlError (el "éxito" previo fue no-op)
  4. Fetch conversación por id → Session expired + `null`
- [x] **5 REPORTES ENVIADOS — Unsafe Deserialization en código abierto** (2026-11-29):
  1. `#122335804958194103` — facebookresearch/audiocraft (torch.load sin weights_only, HuggingFace Hub supply chain)
  2. (pendiente ID) — facebookresearch/segment-anything (torch.load sin weights_only, ~47K stars)
  3. (pendiente ID) — facebookresearch/dinov2 (protección inconsistente: URL sí, local no)
  4. (pendiente ID) — facebookresearch/tribev2 (yaml.UnsafeLoader + HuggingFace Hub supply chain, torch.load fijado pero YAML no)
  5. (pendiente ID) — meta-llama/llama + llama3 (torch.load sin weights_only en Llama.build(), ~65K stars, PyTorch sin fijar)
  - Clases: CWE-502 (pickle vía torch.load) y CWE-502 (YAML vía UnsafeLoader)
  - Referencia: ZDI-26-907/908 (Detectron2) CVSS 7.8
  - Estado: Nuevos — esperando revisión de Meta
  - Límite semanal: 0 restantes, se reinicia la próxima semana
  - **Listos para enviar cuando se reinicie el límite:**
    - AudioDec (yaml.Loader) — reporte-5-audiodec.md ✅
    - fairseq (torch.load weights_only=False explícito, 32K stars, archived) — reporte-7-fairseq.md ✅
    - **NUEVA CLASE → CWE-22 Path Traversal (tarfile.extractall sin filter='data'):**
    - fairseq2 (URL caller-supplied, pipeline de descarga de modelos, 1.1K stars) — reporte-8-fairseq2-tarslip.md ✅
    - sam3/Segment Anything 3 (--archive-url controlable, 12.4K stars) — reporte-9-sam3-tarslip.md ✅
    - **HALLAZGO ÚNICO → Triple Deserialization en mmf (5.6K stars):**
    - mmf: numpy.load(allow_pickle=True) + torch.load(sin weights_only) + pickle.loads directo desde LMDB — reporte-10-mmf-triple-deser.md ✅
  - **Nota:** fairchem y boxer usan `filter="data"` (bien) → inconsistencia en la remediación de Meta
  - **Búsquedas agotadas sin hallazgo:** GitHub Actions injection (pull_request_target en React — bien protegido), SSTI/Jinja2, secrets hardcodeados (AKIA/sk-), Gradio SSRF, verify=False, XML/XXE
  - **Análisis client-side JS** (Facebook/Instagram/Meta AI) — CERRADO sin hallazgos
- [x] **Configuración de investigador actualizada** (2026-11-29):
  - Bug Bounty settings para Test accounts: ON
  - Console request logging en m.facebook.com: ON
  - Invitaciones privadas: 10 máx, todos los tipos y productos marcados

### Nota sobre cuentas de prueba en Meta
- La herramienta vieja (facebook.com/whitehat/accounts) está **deprecada**.
- La nueva (**FBDL**) requiere ser investigador "activo" (≥1 bug válido, invitación a programa privado/evento live, o cupón) → **huevo y gallina** para un novato.
- **No se necesita FBDL para empezar.** Caminos sin FBDL: código abierto en GitHub, o testear entre cuentas propias.

### Labs de Access Control completados
1. ✅ Insecure direct object references (IDOR vía `/download-transcript/N.txt`)
2. ✅ User ID controlled by request parameter (IDOR vía `?id=`)

### Próximos labs (PortSwigger → Access control)
- [ ] User ID controlled by request parameter, with unpredictable user IDs
- [ ] User role controlled by request parameter
- [ ] Unprotected admin functionality
- [ ] URL-based access control can be circumvented

## 🛠️ Herramienta — Burp Suite Community (aprendido ✅)
- Temporary project → navegador integrado (Proxy → "Open browser"), sin config de proxy/cert.
- Intercept on/off; interceptar una petición, verla cruda, **MODIFICAR** un parámetro, y "Forward".
- **Repeater:** reenviar/editar una petición a voluntad y leer la respuesta (status + `<title>`).
- Practicado en `ginandjuice.shop` (sitio vulnerable a propósito de PortSwigger).
- **Idea clave:** lo que el navegador MUESTRA ≠ lo que REALMENTE se envía.

## 🔬 Investigación en Meta — IDOR en foto privada (CERRADA, sin bug)
Hipótesis: ¿puede una cuenta atacante ver una foto privada ("Solo yo") de otra, con su ID?
Montadas 2 cuentas propias (A = atacante, B = víctima). B publicó una foto "Solo yo".

**Probado por 3 capas, todas SEGURAS:**
1. **URL/web** → "Este contenido no está disponible" (bloqueado).
2. **CDN** (`scontent...fbcdn.net`) → la imagen carga por URL firmada, pero **NO es bug**: la URL va firmada (`stp`, `_nc_ohc`, `oh`, `oe`) y solo la tenías por ser el dueño. Meta lo considera intencional.
3. **GraphQL/API** → al denegar, Facebook corta **antes** de pedir los datos; el fbid solo aparecía en el `Referer`, nunca en `variables` de una consulta que trajera la foto.

**Veredicto:** función bien blindada, **sin bug**. Camino descartado con evidencia.

### 💎 Lecciones de oro
- El **95%** de la caza no encuentra nada; descartar con evidencia es trabajo correcto, no fracaso.
- **URL de CDN accesible ≠ bug.** El bug sería hacer que el servidor te **entregue** la URL/datos de contenido ajeno sin verificar permisos (eso fue el caso Frame Studio).
- "Bloqueado en la UI ≠ seguro": hay que verificar también la capa API/GraphQL.
- Saber **cuándo un camino está agotado** y pasar a otra superficie.

## 📦 COLA DE REPORTES PENDIENTES (enviar cuando se reinicie el límite semanal)

**NO enviar fairseq (archived → rechazo seguro). Enviar en este orden:**

| Prioridad | Archivo | Repo | Clase | ¿Por qué en este orden? |
|-----------|---------|------|-------|------------------------|
| 1 | reporte-10-mmf-triple-deser.md | mmf (5.6K stars) | numpy+LMDB+torch (CWE-502) | Vectores únicos que nadie busca |
| 2 | reporte-9-sam3-tarslip.md | sam3 (12K stars) | tarfile CWE-22 | Clase nueva + repo grande |
| 3 | reporte-8-fairseq2-tarslip.md | fairseq2 (1.1K stars) | tarfile CWE-22 | Refuerza argumento CWE-22 |
| 4 | reporte-5-audiodec.md | AudioDec | yaml.Loader (CWE-502) | Vector YAML menos competido |
| ~~5~~ | ~~reporte-7-fairseq.md~~ | ~~fairseq (archived)~~ | ~~torch.load~~ | ~~NO ENVIAR — repo archived~~ |

## ⏭️ PRÓXIMO PASO — TESTING DE PRODUCCIÓN

El dinero real está en bugs de producción ($500–$130K).
Superficie elegida: **Threads (threads.net)** — producto más nuevo de Meta, menos saturado.
Requiere: Burp Suite + 2 cuentas propias logueadas.

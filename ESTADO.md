# Bug Bounty (Meta) — Ruta de aprendizaje y progreso

> Bitácora pública de mi camino aprendiendo **bug bounty web**, enfocado en el
> programa oficial **Meta Bug Bounty** (bugbounty.meta.com). Todo el trabajo es
> **legal, manual y entre cuentas propias**, dentro de las reglas del programa.
> Última actualización: 2026-11-27.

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
- [~] **Nueva superficie: roles de Páginas** — SESIÓN 02 EN CURSO. Montaje hecho (Página "PruebaSeguridadpe", Pablo Vega con control parcial). Toca capturar la mutación de "cambiar acceso" y probar el takeover. **Ver `SESION-02.md` → "PUNTO DE GUARDADO".**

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

## ⏭️ PRÓXIMO PASO
Abrir una **superficie nueva** menos mirada y mapear sus peticiones en Burp buscando IDs
manipulables entre las 2 cuentas propias:
- Business Suite / Ads Manager (permisos de activos de negocio).
- Roles/permisos de Páginas (categoría "page admin disclosure", $5k).
- Privacidad entre funciones (etiquetado, álbumes, historias, versión móvil).
- Meta AI (meta.ai).
Alternativa de práctica: más labs de PortSwigger + Repeater.

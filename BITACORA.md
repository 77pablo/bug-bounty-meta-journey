# BITÁCORA de investigación

Registro detallado, sesión por sesión. Cada entrada documenta qué se investigó,
cómo, el resultado y la lección. Todo legal, manual y entre cuentas propias.

---

## Sesión 01 — 2026-11-26 → 2026-11-27
**Objetivo:** aprender de cero el método de bug bounty web y aplicarlo, legalmente, al programa de Meta.

### 1. Fundamentos — IDOR en laboratorio (PortSwigger Web Security Academy)
Entorno legal y gratuito, hecho para practicar.
- **Lab resuelto:** "Insecure direct object references" → IDOR vía `/download-transcript/2.txt` → cambiando a `1.txt` se obtiene el transcript de otro usuario (con la contraseña de `carlos`). Login como carlos → **SOLVED**.
- **Lab resuelto:** "User ID controlled by request parameter" → IDOR vía `?id=wiener` → `?id=carlos` → se obtiene la API key de carlos → **SOLVED**.
- **Lección:** autenticación ≠ autorización. Un ID que controla el cliente, sin verificación de dueño en el servidor = IDOR.

### 2. Programa de Meta — preparación
- Confirmada elegibilidad (mayor de edad, país OK, no vinculado a Meta).
- Registrado como investigador en bugbounty.meta.com. Leídos terms + scope.
- Herramienta de cuentas de prueba vieja: **deprecada**. La nueva (**FBDL**) requiere ser investigador "activo" (≥1 bug válido) → bloqueada para novatos. Conclusión: no se necesita FBDL para empezar.

### 3. Caso real estudiado
- **Facebook Frame Studio IDOR** (appsecure.security): el parámetro `image_id` no verificaba dueño; cambiándolo se obtenía la URL de CDN del borrador privado de otro usuario. Método: 2 cuentas + Burp. (Detalle en `WRITEUPS-REALES.md`.)

### 4. Herramienta — Burp Suite Community
- Instalado y configurado. Aprendido: navegador integrado, **interceptar** una petición, **modificarla** (`productId=1`→`2`) y **Forward**; **Repeater** (reenviar/editar a voluntad); leer respuestas (status + `<title>`).
- Practicado en `ginandjuice.shop` (sitio vulnerable a propósito de PortSwigger).
- **Idea clave:** lo que el navegador MUESTRA ≠ lo que REALMENTE se envía.

### 5. Investigación real sobre Meta — IDOR en foto privada
Hipótesis: ¿puede una cuenta atacante ver una foto privada ("Solo yo") de otra, con su ID?
- Montadas 2 cuentas propias: **A (atacante)** y **B (víctima)**.
- B publicó una foto con privacidad "Solo yo".
- **Prueba por 3 capas, todas SEGURAS:**
  1. URL/web → "Este contenido no está disponible" (bloqueado).
  2. CDN (`scontent...fbcdn.net`) → la imagen carga por URL firmada, pero **NO es bug**: la URL va firmada (`stp`, `_nc_ohc`, `oh`, `oe`) y solo se tenía por ser el dueño; Meta lo considera intencional.
  3. GraphQL/API → al denegar, Facebook corta **antes** de pedir los datos; el id de la foto solo aparecía en el `Referer`, nunca en `variables` de una consulta que trajera la foto.
- **Veredicto:** función bien blindada, **sin bug**. Camino descartado con evidencia.

### Lecciones de oro de la sesión
- El **95%** de la caza no encuentra nada; descartar con evidencia es trabajo correcto, no fracaso.
- **URL de CDN accesible ≠ bug.** El bug sería hacer que el servidor te **entregue** la URL/datos de contenido ajeno sin verificar permisos (eso fue Frame Studio).
- Saber **cuándo un camino está agotado** y pasar a otra superficie.

### Buenas prácticas de seguridad (recordatorio)
- **Nunca** compartir ni guardar peticiones de autenticación (llevan contraseñas/tokens).
- Antes de publicar cualquier captura, tapar cookies, `fb_dtsg`, tokens y correos.

### Próximo paso (sesión 02)
Abrir una **superficie nueva** menos mirada (Business Suite / roles de Páginas / Meta AI / privacidad entre funciones) y mapear sus peticiones en Burp buscando IDs manipulables entre las 2 cuentas propias.

---

## Sesión 02 — 2026-11-27 (montaje para caza de BFLA/takeover en roles de Página)
**Objetivo:** cazar un BFLA real en la gestión de roles de una Página (clase page-takeover, hasta $50k).

### Lo hecho
1. **Superficie elegida:** roles/permisos de Página (rica en IDs + lógica de permisos). Plan completo en `SESION-02.md`.
2. **Investigación:** modelo de permisos actual de Meta + **3 writeups decodificados** como molde:
   - Profanity filter BFLA ($750), View orders/financial reports IDOR ($500), Add users to roles sin consentimiento.
   - Catálogo de ~20 análogos en `SESION-02.md`.
3. **Herramientas locales:** `herramientas/sanear-peticion.py` y `herramientas/decodificar-id.py` (probadas, funcionan).
4. **Montaje de cuentas:**
   - Página **"PruebaSeguridadpe"** creada por **Pablo Espinoza** (real = A/admin).
   - **Pablo Vega** (B) añadida con **control parcial** = todo menos conceder acceso / eliminar personas / eliminar página → esos 3 son los objetivos BFLA.
   - B en navegador de Burp (capturado), A en Brave.

### Hallazgo de camino
- En la experiencia nueva de Páginas **no se puede dar "solo Contenido" por acceso de Facebook**: o parcial (casi todo) o total.
  El límite real de "parcial" son esas 3 acciones → se convirtieron en objetivos de alto valor (takeover).

### Dónde se paró / próximo paso
- Ver **"PUNTO DE GUARDADO"** al final de `SESION-02.md`: toca hacer el login-swap en el navegador de Burp
  (entrar como Espinoza), capturar la mutación de "cambiar acceso", y reenviarla como Vega para intentar
  subirla a sí misma a control total. Nada probado aún — solo montaje.

### Lección
- Leer bien qué significa cada nivel de permiso en la UI: lo que la interfaz **prohíbe** a un rol es
  justo la lista de **objetivos BFLA** a probar contra el servidor.

### Cierre parcial — 2026-11-28
- Test de quitar admin desde la sesión de Vega: **inconcluso** (error de formato del servidor antes de evaluar permisos).
- Capturada la mutación oficial de quitar admin (ejecutada por la dueña, verificada en el historial de administración).
- Siguiente: analizar la petición oficial de conceder acceso antes de cualquier prueba.

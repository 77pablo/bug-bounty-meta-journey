# Writeups reales de IDOR en Meta (material de estudio)

> Casos reales de bug bounty en Meta, decodificados para principiante.
> Sirven para ver cómo se ve ESTO en la práctica (no en un lab).

---

## CASO 1 — Facebook "Frame Studio": IDOR en borradores de marcos de foto de perfil ⭐
**Fuente:** appsecure.security/blog/unauthorized-access-to-facebook-draft-profile-picture-frames
**Qué es:** Frame Studio deja crear "marcos" para la foto de perfil y guardarlos como **borrador** (privado).
**El bug:** podías ver el borrador privado de **cualquier otro usuario**.

### La mecánica exacta (esto es oro)
La web hacía esta petición al abrir un marco:
```
POST /media_effect/swipeable_frame/image/process_background/?image_id=1343397992677858
Host: www.facebook.com
(cookies de sesión + __user, fb_dtsg, jazoest en el cuerpo)
```
El parámetro **`image_id`** era el "objeto directo". El servidor **NO verificaba** que ese `image_id` fuera tuyo → si lo cambiabas por el `image_id` del borrador de otra persona, la respuesta te devolvía **la URL del CDN del borrador ajeno**. Abrías esa URL en el navegador y veías el marco privado de la víctima.

### Cómo se reproduce (el método de 2 cuentas — IDÉNTICO a los labs)
1. Entras como **Usuario A** (víctima) → creas y guardas un marco como borrador.
2. Entras como **Usuario B** (atacante) → abres Frame Studio.
3. **Interceptas la petición con Burp Suite.**
4. Cambias el `image_id` por el del borrador de A.
5. Copias la URL del CDN que devuelve → la abres → ves el borrador de A. ✅ IDOR.

### Herramienta: **Burp Suite** (interceptar + modificar la petición).
### Lección para principiante:
> "Prueba con dos cuentas. Crea un objeto con A; como B, manda la misma petición con el ID de A y compara la respuesta. Si el servidor te da datos de un objeto que B no posee → falta el control de acceso. Nunca confíes en un ID solo porque el cliente lo mandó."

Es EXACTAMENTE el patrón `?id=wiener → carlos` que ya practiqué, pero sobre `image_id` en una petición real.

---

## CASO 2 — Instagram: ver posts/stories/reels privados y archivados sin seguir (Mayur Fartade, ~$30.000)
**Fuente:** cubierto por SecurityWeek / PortSwigger Daily Swig (el writeup original en Medium/infosecwriteups da 403 a bots).
**Resumen (verificar en la fuente original antes de citar detalles técnicos):** IDOR a nivel de objeto sobre el **ID de media** de Instagram: enviando el ID de un contenido privado en una petición a la API/GraphQL, el servidor devolvía detalles del contenido sin comprobar permisos. Pago reportado: ~$30.000.
**Lección:** el mismo principio (control de acceso a nivel de objeto sobre un `media_id`), pero a gran escala → por eso pagó mucho más.
**TODO:** leer el writeup original completo (abrir en navegador, Medium bloquea fetch automático).

---

## Patrón común de TODOS estos casos
1. La web usa un **ID** en una petición para traer un recurso (`image_id`, `media_id`, `?id=`, `/N.txt`).
2. El servidor **no verifica que el recurso sea tuyo**.
3. Cambias el ID (con Burp) → accedes a lo ajeno.
→ Siempre la misma pregunta: *"este ID es mío... ¿y si pongo el de otro?"*

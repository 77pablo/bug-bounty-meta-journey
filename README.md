# 🛡️ Bug Bounty — Meta | Bitácora de aprendizaje

Registro público de mi camino aprendiendo **investigación de seguridad web**, enfocado
en el programa oficial **[Meta Bug Bounty](https://bugbounty.meta.com)**. Comparto mi
progreso, mis pruebas y mis lecciones — **aprendiendo en público**.

Todo el trabajo aquí es **legal, manual y hecho entre cuentas que controlo**, dentro de
las reglas del programa de Meta.

**Inicio:** 2026-11-26 · **Nivel:** empezando desde cero → meta: ingeniero en ciberseguridad.

## 📂 Contenido
- **[`ESTADO.md`](ESTADO.md)** — estado actual, reglas del programa, scope, ruta de fases y progreso.
- **[`BITACORA.md`](BITACORA.md)** — bitácora detallada sesión por sesión (qué probé, resultado, lección).
- **[`WRITEUPS-REALES.md`](WRITEUPS-REALES.md)** — casos reales de IDOR en Meta, decodificados para estudio.
- **[`evidencias/`](evidencias/)** — capturas de pantalla de hitos (saneadas, sin datos sensibles).

## 🧭 Principios de trabajo (según reglas de Meta)
1. Solo pruebo en **cuentas que controlo** (nunca la de otra persona real).
2. **Nada automatizado** — todo manual.
3. No exploto más allá de demostrar; si accedo a datos ajenos por error: paro, aviso, borro.
4. Un reporte por bug, por el formulario oficial.

## ✅ Progreso rápido
- [x] Fundamentos de IDOR (2 labs de PortSwigger resueltos)
- [x] Burp Suite (intercept, modify, Repeater)
- [x] Registrado en el programa de Meta + reglas y scope estudiados
- [x] Primer test de IDOR real en Meta (investigación completa, sin bug — función segura)
- [ ] Nuevas superficies: Business Suite, roles de Páginas, Meta AI

## 🔒 Nota
Las capturas de peticiones (Burp) con tráfico real **no se publican**: contienen cookies y
tokens de sesión. Su contenido está descrito en texto en la bitácora. Este repo no contiene
ninguna vulnerabilidad sin resolver — documenta aprendizaje y pruebas que resultaron seguras.

---
*Aprendiendo bug bounty en público. Feedback y consejos bienvenidos.* 🚀

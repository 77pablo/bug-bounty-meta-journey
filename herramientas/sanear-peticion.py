#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sanea una petición HTTP cruda (copiada de Burp) para poder compartirla sin filtrar
secretos. Quita cookies, tokens CSRF (fb_dtsg, jazoest, lsd), y correos.

Uso:
    python sanear-peticion.py peticion.txt        # lee de archivo
    (o pega la petición por stdin y Ctrl+Z Enter en Windows)

Lo que REDACTA (reemplaza por [REDACTADO]):
    - Cabecera Cookie
    - Parámetros en el cuerpo: fb_dtsg, jazoest, lsd, __spin_*, __dyn, __csr
    - Correos electrónicos
    - Cabeceras Authorization / x-fb-* con tokens
Lo que CONSERVA (lo que nos interesa analizar):
    - Método, ruta, doc_id, fb_api_req_friendly_name, variables, IDs de objetos
"""
import sys
import re

SECRETOS_CUERPO = [
    "fb_dtsg", "jazoest", "lsd", "__spin_r", "__spin_b", "__spin_t",
    "__dyn", "__csr", "__hs", "__req", "__rev", "__s", "__hsi", "__comet_req",
]


def sanear(texto: str) -> str:
    lineas = texto.splitlines()
    fuera = []
    for ln in lineas:
        bajo = ln.lower()
        # Cabecera Cookie completa
        if bajo.startswith("cookie:"):
            fuera.append("Cookie: [REDACTADO]")
            continue
        # Cabeceras de autorización / tokens
        if bajo.startswith(("authorization:", "x-fb-friendly-name:")) is False and \
           bajo.startswith(("authorization:",)):
            fuera.append(ln.split(":", 1)[0] + ": [REDACTADO]")
            continue
        fuera.append(ln)
    texto = "\n".join(fuera)

    # Parámetros de secreto en cuerpo (formato key=value, url-encoded o JSON)
    for k in SECRETOS_CUERPO:
        texto = re.sub(rf"({re.escape(k)}=)[^&\s\"]+", r"\1[REDACTADO]", texto)
        texto = re.sub(rf"(\"{re.escape(k)}\"\s*:\s*\")[^\"]+", r"\1[REDACTADO]", texto)

    # Correos
    texto = re.sub(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", "[CORREO]", texto)

    return texto


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
            crudo = f.read()
    else:
        print("Pega la petición y termina con Ctrl+Z + Enter (Windows):", file=sys.stderr)
        crudo = sys.stdin.read()
    print(sanear(crudo))


if __name__ == "__main__":
    main()

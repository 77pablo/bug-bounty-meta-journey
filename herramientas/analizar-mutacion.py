#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analiza una petición HTTP cruda de Burp (GraphQL de Meta/Facebook).

Extrae: doc_id, fb_api_req_friendly_name, variables (formateadas), y señala
los campos que parecen IDs manipulables (candidatos a IDOR/BFLA).

Uso:
    python analizar-mutacion.py peticion.txt
    python analizar-mutacion.py peticion-saneada.txt
"""
import sys
import json
import re
from urllib.parse import unquote, parse_qs


def extraer_cuerpo(texto: str) -> str:
    """Separa headers del body (doble newline)."""
    for sep in ("\r\n\r\n", "\n\n"):
        if sep in texto:
            return texto.split(sep, 1)[1]
    return texto


def parsear_params(cuerpo: str) -> dict:
    """Parsea body URL-encoded o JSON."""
    cuerpo = cuerpo.strip()
    if cuerpo.startswith("{"):
        try:
            return json.loads(cuerpo)
        except json.JSONDecodeError:
            pass
    params = {}
    for par in cuerpo.split("&"):
        if "=" not in par:
            continue
        k, v = par.split("=", 1)
        params[unquote(k)] = unquote(v)
    return params


def detectar_ids(obj, camino="", resultados=None):
    """Recorre un dict/list buscando valores que parezcan IDs numéricos de Meta."""
    if resultados is None:
        resultados = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            nuevo = f"{camino}.{k}" if camino else k
            detectar_ids(v, nuevo, resultados)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            detectar_ids(v, f"{camino}[{i}]", resultados)
    elif isinstance(obj, str) and obj.isdigit() and len(obj) >= 8:
        resultados.append((camino, obj))
    elif isinstance(obj, (int, float)) and obj > 10_000_000:
        resultados.append((camino, str(int(obj))))
    return resultados


CAMPOS_SENSIBLES = {
    "actor_id": "Tu cuenta (quien ejecuta)",
    "admin_id": "Admin objetivo (persona a agregar/quitar)",
    "page_id": "Pagina objetivo",
    "additional_profile_id": "Perfil/Pagina adicional",
    "target_user_id": "Usuario objetivo",
    "user_id": "Usuario",
    "business_id": "Business/negocio",
    "asset_id": "Activo (ad account, etc.)",
    "pageID": "Pagina (variante camelCase)",
    "profile_id": "Perfil",
}


def analizar(texto: str):
    cuerpo = extraer_cuerpo(texto)
    params = parsear_params(cuerpo)

    doc_id = params.get("doc_id", "???")
    friendly = params.get("fb_api_req_friendly_name", "???")

    print("=" * 60)
    print(f"  MUTACIÓN: {friendly}")
    print(f"  doc_id:   {doc_id}")
    print("=" * 60)

    variables_raw = params.get("variables", "{}")
    try:
        variables = json.loads(variables_raw) if isinstance(variables_raw, str) else variables_raw
    except json.JSONDecodeError:
        print(f"\n[!] No se pudo parsear variables como JSON:")
        print(f"    {variables_raw[:200]}...")
        return

    print("\n--- VARIABLES (formateadas) ---")
    print(json.dumps(variables, indent=2, ensure_ascii=False))

    ids = detectar_ids(variables)
    if ids:
        print("\n--- IDs DETECTADOS (candidatos a swap) ---")
        for camino, valor in ids:
            etiqueta = ""
            nombre_campo = camino.split(".")[-1]
            if nombre_campo in CAMPOS_SENSIBLES:
                etiqueta = f"  << {CAMPOS_SENSIBLES[nombre_campo]}"
            print(f"  {camino} = {valor}{etiqueta}")

    # Detectar campos booleanos (importante para noncoercible errors)
    bools = []
    def buscar_bools(obj, camino=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                nuevo = f"{camino}.{k}" if camino else k
                if isinstance(v, bool):
                    bools.append((nuevo, v))
                elif isinstance(v, str) and v.lower() in ("true", "false"):
                    bools.append((nuevo, f'"{v}" (STRING, deberia ser bool?)'))
                buscar_bools(v, nuevo)
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                buscar_bools(v, f"{camino}[{i}]")
    buscar_bools(variables)
    if bools:
        print("\n--- CAMPOS BOOLEANOS ---")
        for camino, valor in bools:
            print(f"  {camino} = {valor}")

    # Tipo de test sugerido
    print("\n--- ANÁLISIS BFLA/IDOR ---")
    if "input" in variables and isinstance(variables["input"], dict):
        inp = variables["input"]
        tiene_actor = any(k in inp for k in ("actor_id",))
        tiene_target = any(k in inp for k in ("page_id", "additional_profile_id", "pageID", "admin_id"))
        if tiene_actor and tiene_target:
            print("  TIPO: Mutacion con actor_id + objeto -> candidata a BFLA")
            print("  TEST: Reenviar con sesion de usuario limitado (cookies+fb_dtsg de B)")
            print("        manteniendo los mismos IDs de objeto.")
        elif tiene_target:
            print("  TIPO: Mutacion con objeto sin actor explicito -> candidata a IDOR")
            print("  TEST: Cambiar el ID del objeto por uno que no administras.")
    else:
        tiene_page = any(k in variables for k in ("pageID", "page_id", "businessID"))
        if tiene_page:
            print("  TIPO: Query con pageID/businessID -> candidata a IDOR de lectura")
            print("  TEST: Cambiar el ID por el de una Pagina que no administras.")

    print()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)
    with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
        texto = f.read()
    analizar(texto)


if __name__ == "__main__":
    main()

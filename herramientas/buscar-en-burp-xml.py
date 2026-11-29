#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Busca un patron en las respuestas de un export XML de Burp Suite.
Decodifica base64 automaticamente.

Uso:
    python buscar-en-burp-xml.py archivo.xml "patron_a_buscar"
    python buscar-en-burp-xml.py archivo.xml "61555823107244"
    python buscar-en-burp-xml.py archivo.xml "admin" --requests
"""
import sys
import re
import base64
import xml.etree.ElementTree as ET


def buscar(archivo, patron, en_requests=False):
    tree = ET.parse(archivo)
    root = tree.getroot()
    hits = []

    for i, item in enumerate(root.findall("item")):
        url_el = item.find("url")
        url = url_el.text if url_el is not None and url_el.text else ""

        targets = []
        if en_requests:
            req_el = item.find("request")
            if req_el is not None and req_el.text:
                is_b64 = req_el.get("base64", "false") == "true"
                try:
                    data = base64.b64decode(req_el.text) if is_b64 else req_el.text.encode()
                    targets.append(("REQUEST", data))
                except Exception:
                    pass

        resp_el = item.find("response")
        if resp_el is not None and resp_el.text:
            is_b64 = resp_el.get("base64", "false") == "true"
            try:
                data = base64.b64decode(resp_el.text) if is_b64 else resp_el.text.encode()
                targets.append(("RESPONSE", data))
            except Exception:
                pass

        for label, data in targets:
            try:
                texto = data.decode("utf-8", errors="replace")
            except Exception:
                continue
            matches = list(re.finditer(re.escape(patron), texto, re.IGNORECASE))
            if matches:
                # Extraer friendly_name del request para contexto
                friendly = "?"
                req_el2 = item.find("request")
                if req_el2 is not None and req_el2.text:
                    is_b64_2 = req_el2.get("base64", "false") == "true"
                    try:
                        req_data = base64.b64decode(req_el2.text) if is_b64_2 else req_el2.text.encode()
                        req_txt = req_data.decode("utf-8", errors="replace")
                        m = re.search(r"fb_api_req_friendly_name[=:]([^&\s\"]+)", req_txt)
                        if m:
                            friendly = m.group(1)
                    except Exception:
                        pass

                for match in matches:
                    start = max(0, match.start() - 80)
                    end = min(len(texto), match.end() + 80)
                    contexto = texto[start:end].replace("\n", " ").replace("\r", "")
                    hits.append({
                        "item": i + 1,
                        "url": url[:80],
                        "friendly": friendly,
                        "label": label,
                        "contexto": contexto,
                    })

    if hits:
        print(f"\n[!] ENCONTRADO: '{patron}' aparece en {len(hits)} lugar(es)\n")
        for h in hits:
            print(f"  Item #{h['item']} | {h['label']} | {h['friendly']}")
            print(f"  URL: {h['url']}")
            print(f"  ...{h['contexto']}...")
            print()
    else:
        print(f"\n[OK] '{patron}' NO aparece en ninguna respuesta.")
        if not en_requests:
            print("     (Solo se buscaron respuestas. Usa --requests para incluir requests.)")

    return hits


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(0)
    archivo = sys.argv[1]
    patron = sys.argv[2]
    en_requests = "--requests" in sys.argv
    buscar(archivo, patron, en_requests)


if __name__ == "__main__":
    main()

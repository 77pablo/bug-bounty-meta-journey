#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Decodifica IDs de objetos de Meta/Facebook.

Muchos IDs opacos que ves en las 'variables' de GraphQL son base64 de un string
tipo 'app_id:type:numero' o similar. Decodificarlos ayuda a ENTENDER qué objeto
es (una Página, un activo de Business, un usuario) y a razonar qué podrías cambiar.

NO es un exploit: solo decodifica IDs que tú ya tienes legítimamente (son de tus
propias cuentas). Uso legal, educativo.

Uso:
    python decodificar-id.py <ID_o_base64>
    python decodificar-id.py 1343397992677858
    python decodificar-id.py ZmVlZGJhY2s6MTIz
"""
import sys
import base64
import re


def intentar_base64(valor: str):
    # Padding tolerante
    s = valor.strip()
    s += "=" * (-len(s) % 4)
    for variante in (s, s.replace("-", "+").replace("_", "/")):
        try:
            crudo = base64.b64decode(variante, validate=False)
            txt = crudo.decode("utf-8", errors="replace")
            # ¿Parece texto legible tipo 'tipo:numero'?
            if re.search(r"[A-Za-z]", txt) and ":" in txt:
                return txt
            if txt.isprintable() and any(c.isdigit() for c in txt):
                return txt
        except Exception:
            continue
    return None


def analizar(valor: str):
    print(f"\n== Analizando: {valor}")
    # 1) ¿Es numérico puro? (muchos fbid lo son)
    if valor.isdigit():
        print(f"  - Numérico puro ({len(valor)} dígitos). Probable fbid directo (Página, usuario, media, etc.).")
        print("  - No hay nada que decodificar; es el ID tal cual. Compara su longitud/rango con los IDs de tu otra cuenta.")
        return
    # 2) ¿base64 de algo legible?
    dec = intentar_base64(valor)
    if dec:
        print(f"  - Decodificado (base64): {dec!r}")
        partes = dec.split(":")
        if len(partes) >= 2:
            print(f"    · Partes: {partes}")
            print("    · Formato típico de Meta: 'tipo_de_objeto:...:id_numerico'.")
            print("    · El 'tipo' te dice QUÉ es (feedback, page, business, user, photo...).")
        print("  - Idea: el número final suele ser el objeto. ¿Qué pasa si fuera el de tu otra cuenta?")
    else:
        print("  - No se pudo decodificar como base64 legible. Puede ser un ID opaco cifrado o un cursor.")
        print("    Déjalo tal cual en las variables; céntrate en IDs que SÍ entiendas.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)
    for arg in sys.argv[1:]:
        analizar(arg)
    print()

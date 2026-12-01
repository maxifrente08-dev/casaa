import urllib.request
import re

SOURCE_URL = "https://jr-flix.alwaysdata.net/streams/rqtvpro.php?full"
# ⚠️ CAMBIA ESTO por el nombre exacto de tu archivo en el repositorio (ej: "canales.m3u" o "casaa.m3u")
TARGET_FILE = "2"

def extraer_bloque_dazn(contenido_m3u):
    lineas = contenido_m3u.splitlines()
    bloque = []
    capturando = False

    for linea in lineas:
        linea_limpia = linea.strip()
        if linea_limpia.startswith("#EXTINF"):
            # Si ya estábamos capturando DAZN F1 y aparece otro canal, terminamos
            if capturando:
                break
            # Detecta si la línea pertenece a DAZN F1 (ignora mayúsculas/minúsculas)
            if re.search(r"dazn\s*f1", linea_limpia, re.IGNORECASE):
                capturando = True
                bloque.append(linea)
        elif capturando:
            if linea_limpia != "":
                bloque.append(linea)
            # Cuando llegamos a la URL del stream (http...), guardamos y cerramos el bloque
            if linea_limpia.startswith("http"):
                break

    return bloque

def actualizar_lista():
    print("Descargando fuente actualizada...")
    req = urllib.request.Request(
        SOURCE_URL,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        contenido_origen = resp.read().decode("utf-8", errors="ignore")

    nuevo_bloque = extraer_bloque_dazn(contenido_origen)
    if not nuevo_bloque:
        print("ERROR: No se encontró 'DAZN F1' en el enlace de origen.")
        return

    print("Bloque encontrado:")
    for l in nuevo_bloque:
        print("  ", l)

    with open(TARGET_FILE, "r", encoding="utf-8") as f:
        lineas_destino = f.read().splitlines()

    nuevas_lineas_destino = []
    saltando_viejo = False
    reemplazado = False

    for linea in lineas_destino:
        linea_limpia = linea.strip()
        if linea_limpia.startswith("#EXTINF"):
            if saltando_viejo:
                saltando_viejo = False
            if re.search(r"dazn\s*f1", linea_limpia, re.IGNORECASE) and not reemplazado:
                # Insertamos el bloque nuevo actualizado
                nuevas_lineas_destino.extend(nuevo_bloque)
                saltando_viejo = True
                reemplazado = True
                continue

        if saltando_viejo:
            # Saltamos las líneas viejas de KODIPROP, EXTVLCOPT y la URL anterior
            if linea_limpia.startswith("http"):
                saltando_viejo = False
            continue

        nuevas_lineas_destino.append(linea)

    # Si DAZN F1 no existía todavía en tu archivo, lo agrega al final
    if not reemplazado:
        print("DAZN F1 no estaba en tu archivo. Agregándolo al final...")
        nuevas_lineas_destino.append("")
        nuevas_lineas_destino.extend(nuevo_bloque)

    with open(TARGET_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(nuevas_lineas_destino) + "\n")

    print("¡Archivo actualizado correctamente!")

if __name__ == "__main__":
    actualizar_lista()


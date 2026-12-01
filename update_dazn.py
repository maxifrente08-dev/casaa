import urllib.request
import re

URLS_ORIGEN = [
    "https://raw.githubusercontent.com/antonio-bravo/m3u/main/lista_zicotv.m3u",
    "https://raw.githubusercontent.com/antonio-bravo/m3u/master/lista_zicotv.m3u"
]
TARGET_FILE = "2"

def descargar_lista():
    for url in URLS_ORIGEN:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                return resp.read().decode("utf-8", errors="ignore")
        except Exception:
            continue
    raise RuntimeError("No se pudo descargar lista_zicotv.m3u desde ninguna rama.")

def extraer_nuevo_link(contenido_m3u):
    lineas = contenido_m3u.splitlines()
    capturando = False

    for linea in lineas:
        linea_limpia = linea.strip()
        if linea_limpia.startswith("#EXTINF"):
            if capturando:
                break
            if re.search(r"dazn\s*f1", linea_limpia, re.IGNORECASE):
                capturando = True
        elif capturando:
            if linea_limpia.startswith("http"):
                return linea_limpia
    return None

def actualizar_lista():
    contenido_origen = descargar_lista()
    nuevo_link = extraer_nuevo_link(contenido_origen)

    if not nuevo_link:
        print("No se pudo extraer el link de DAZN F1 del origen.")
        return

    print(f"Nuevo link encontrado: {nuevo_link}")

    with open(TARGET_FILE, "r", encoding="utf-8") as f:
        lineas_destino = f.read().splitlines()

    nuevas_lineas = []
    en_dazn = False
    actualizado = False

    for linea in lineas_destino:
        linea_limpia = linea.strip()
        
        # Detecta dónde empieza DAZN F1 en tu archivo '2'
        if linea_limpia.startswith("#EXTINF") and re.search(r"dazn\s*f1", linea_limpia, re.IGNORECASE):
            en_dazn = True
            nuevas_lineas.append(linea)
            continue

        if en_dazn:
            # Si encuentra la línea del User-Agent u otras opciones tuyas, las conserva intactas
            if linea_limpia.startswith("#EXTVLCOPT") or linea_limpia.startswith("#KODIPROP"):
                nuevas_lineas.append(linea)
                continue
            
            # Al encontrar la línea http anterior, la reemplaza por el nuevo link y cierra el bloque de DAZN
            if linea_limpia.startswith("http"):
                nuevas_lineas.append(nuevo_link)
                en_dazn = False
                actualizado = True
                continue

        nuevas_lineas.append(linea)

    if not actualizado:
        print("Advertencia: No se encontró la estructura de DAZN F1 en tu archivo '2' para actualizar el enlace.")
        return

    with open(TARGET_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(nuevas_lineas) + "\n")

    print("¡Enlace M3U8 de DAZN F1 actualizado con éxito, conservando tu User-Agent!")

if __name__ == "__main__":
    actualizar_lista()

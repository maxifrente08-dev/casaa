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

def extraer_bloque_dazn(contenido_m3u):
    lineas = contenido_m3u.splitlines()
    bloque = []
    capturando = False

    for linea in lineas:
        linea_limpia = linea.strip()
        if linea_limpia.startswith("#EXTINF"):
            if capturando:
                break
            if re.search(r"dazn\s*f1", linea_limpia, re.IGNORECASE):
                capturando = True
                bloque.append(linea)
        elif capturando:
            if linea_limpia != "":
                bloque.append(linea)
            if linea_limpia.startswith("http"):
                break

    return bloque

def actualizar_lista():
    contenido_origen = descargar_lista()
    nuevo_bloque = extraer_bloque_dazn(contenido_origen)

    if not nuevo_bloque:
        print("No se encontró DAZN F1 en lista_zicotv.m3u.")
        return

    with open(TARGET_FILE, "r", encoding="utf-8") as f:
        lineas_destino = f.read().splitlines()

    nuevas_lineas = []
    saltando_viejo = False
    reemplazado = False

    for linea in lineas_destino:
        linea_limpia = linea.strip()
        if linea_limpia.startswith("#EXTINF"):
            if saltando_viejo:
                saltando_viejo = False
            if re.search(r"dazn\s*f1", linea_limpia, re.IGNORECASE) and not reemplazado:
                nuevas_lineas.extend(nuevo_bloque)
                saltando_viejo = True
                reemplazado = True
                continue

        if saltando_viejo:
            if linea_limpia.startswith("http"):
                saltando_viejo = False
            continue

        nuevas_lineas.append(linea)

    if not reemplazado:
        nuevas_lineas.append("")
        nuevas_lineas.extend(nuevo_bloque)

    with open(TARGET_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(nuevas_lineas) + "\n")

    print("¡Canal DAZN F1 actualizado con éxito en el archivo '2'!")

if __name__ == "__main__":
    actualizar_lista()

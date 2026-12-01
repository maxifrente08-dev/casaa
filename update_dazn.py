import urllib.request
import re

SOURCE_URL = "https://pelisjuana.com/TV/formula-1"
TARGET_FILE = "2"

def extraer_nuevo_link():
    print(f"Consultando fuente en: {SOURCE_URL}")
    req = urllib.request.Request(
        SOURCE_URL,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://pelisjuana.com/"
        }
    )
    
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            html_content = resp.read().decode("utf-8", errors="ignore")
            
        # Busca enlaces m3u8 o reproductores embebidos dentro del HTML de Pelisjuana
        # Patrón común para streams directos o iframes en páginas de IPTV/deportes
        matches = re.findall(r'https?://[^\s<>"]+?\.(?:m3u8|ts|php)[^\s<>"]*', html_content)
        
        if matches:
            # Retorna el primer link válido encontrado
            return matches[0]
            
        # Si la página usa iframes o reproductores internos, buscamos URLs dentro de src="..."
        iframes = re.findall(r'<iframe[^>]+src=["\']([^"\']+)["\']', html_content, re.IGNORECASE)
        for iframe in iframes:
            if "http" in iframe:
                # Opcional: podrías seguir el iframe si es necesario, pero intentamos extraer links directos
                print(f"Iframe detectado: {iframe}")
                
        # Alternativa de respaldo: buscar cualquier enlace http que parezca un stream
        links_genericos = re.findall(r'["\'](https?://[^"\']+?\bstream[^"\']*)["\']', html_content, re.IGNORECASE)
        if links_genericos:
            return links_genericos[0]

    except Exception as e:
        print(f"Error al conectar con Pelisjuana: {e}")
        
    return None

def actualizar_lista():
    nuevo_link = extraer_nuevo_link()

    if not nuevo_link:
        print("No se pudo extraer automáticamente un enlace válido de Pelisjuana.")
        return

    print(f"Nuevo link extraído: {nuevo_link}")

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
            # Conserve tu User-Agent u otras opciones intactas
            if linea_limpia.startswith("#EXTVLCOPT") or linea_limpia.startswith("#KODIPROP"):
                nuevas_lineas.append(linea)
                continue
            
            # Reemplaza el link anterior por el nuevo de Pelisjuana y cierra el bloque
            if linea_limpia.startswith("http"):
                nuevas_lineas.append(nuevo_link)
                en_dazn = False
                actualizado = True
                continue

        nuevas_lineas.append(linea)

    if not actualizado:
        print("Advertencia: No se encontró la estructura de DAZN F1 en tu archivo '2'.")
        return

    with open(TARGET_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(nuevas_lineas) + "\n")

    print("¡Enlace de DAZN F1 actualizado con éxito desde Pelisjuana!")

if __name__ == "__main__":
    actualizar_lista()

"""Actualiza las curules del Congreso 2026-2030 desde los directorios oficiales.

Fuentes (evidencia A):
  - Senado:  https://www.senado.gov.co/index.php/el-senado/senadores
  - Cámara:  https://www.camara.gov.co/representantes

Escribe datos/curules.csv y descarga una foto por congresista en sitio/fotos/.
Las filas con origen=manual (por ejemplo, una silla vacía que ya no figura en el
directorio) se conservan tal cual.

Uso:  python herramientas/actualizar_congreso.py [--sin-fotos]
"""
import csv
import html
import io
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CSV = RAIZ / "datos" / "curules.csv"
REF_CNE = RAIZ / "datos" / "referencia_cne_senado.csv"
FOTOS = RAIZ / "sitio" / "fotos"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"
URL_SENADO = "https://www.senado.gov.co/index.php/el-senado/senadores"
URL_CAMARA = "https://www.camara.gov.co/representantes"
COLUMNAS = ["id", "camara", "nombre", "partido", "bancada", "circunscripcion", "foto",
            "foto_url", "perfil_url", "fuente_url", "persona_id", "estado_curul", "origen", "nota"]

# Bancadas para agrupar el hemiciclo. Se asigna la primera que aparezca en el texto del partido.
BANCADAS = [
    ("Pacto Histórico", ["pacto historico", "union patriotica", "polo democratico", "colombia humana", "comunes"]),
    ("Centro Democrático", ["centro democratico"]),
    ("Partido Liberal", ["liberal"]),
    ("Partido Conservador", ["conservador"]),
    ("Partido de la U", ["partido de la u", "de la u ", "la u-", "union por la gente"]),
    ("Cambio Radical", ["cambio radical"]),
    ("Alianza Verde", ["alianza verde", "alianza por colombia", "pacto verde"]),
    ("Salvación Nacional", ["salvacion nacional"]),
    ("Ahora Colombia / MIRA", ["ahora colombia", "mira"]),
    ("Creemos", ["creemos"]),
]

# Congresistas que ya tienen ficha en personas.csv
PERSONAS = {
    "enrique gomez martinez": "enrique-gomez-martinez",
    "martha isabel peralta epieyu": "martha-peralta",
    "luz veronica estrada holguin": "luz-veronica-estrada-holguin",
    "wadith alberto manzur imbett": "wadith-manzur",
}


def sin_tildes(s):
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", sin_tildes(s)).strip("-")


def bancada(partido, circ):
    c = sin_tildes(circ)
    if "citrep" in c or "c.i.t.r.e.p" in c:
        return "Curules de paz (CITREP)"
    if "oposicion" in c:
        return "Estatuto de la Oposición"
    p = " " + sin_tildes(partido) + " "
    mejor = None
    for nombre, claves in BANCADAS:
        for k in claves:
            i = p.find(k)
            if i >= 0 and (mejor is None or i < mejor[0]):
                mejor = (i, nombre)
    if mejor:
        return mejor[1]
    if "indigena" in c or "indigena" in p:
        return "Indígenas"
    if "negritudes" in c or "afro" in c:
        return "Afrodescendientes"
    return "Otros partidos y coaliciones"


def bajar(url, intentos=3):
    for i in range(intentos):
        try:
            req = urllib.request.Request(urllib.parse.quote(url, safe=":/%?=&#"), headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception:
            if i == intentos - 1:
                raise
            time.sleep(2)


def senado():
    t = bajar(URL_SENADO).decode("utf-8", errors="replace")
    vistos, filas = set(), []
    for b in t.split("modazdirectory__result ")[1:]:
        h = re.search(r"<h3>(.*?)</h3>", b, re.S)
        if not h:
            continue
        # El directorio publica "Apellidos Nombres"; el CNE, "Nombres Apellidos".
        nombre_dir = html.unescape(h.group(1)).strip()
        if nombre_dir in vistos:
            continue
        vistos.add(nombre_dir)
        img = re.search(r'<img src="([^"]+)"', b)
        ps = [html.unescape(re.sub("<[^>]+>", "", x)).strip() for x in re.findall(r"<p>(.*?)</p>", b, re.S)]
        partido = ps[0] if ps else ""
        filas.append({"camara": "senado", "nombre": nombre_dir, "partido": partido,
                      "circunscripcion": "Nacional", "foto_url": img.group(1) if img else "",
                      "perfil_url": "", "fuente_url": URL_SENADO})
    return filas


def tokens(s):
    return [w for w in re.findall(r"[a-z]+", sin_tildes(s)) if len(w) > 2 and w not in ("del", "las", "los")]


def emparejar_cne(filas_senado):
    """Pone el nombre completo y la lista del CNE a cada senador del directorio.
    Devuelve las filas del CNE que no están en el directorio (por ejemplo, una silla vacía)."""
    with open(REF_CNE, encoding="utf-8-sig", newline="") as f:
        cne = list(csv.DictReader(f, delimiter=";"))
    pares = []
    for ci, c in enumerate(cne):
        tc = set(tokens(c["nombre"]))
        for di, d in enumerate(filas_senado):
            s = len(tc & set(tokens(d["nombre"])))
            if s >= 2:
                pares.append((s, ci, di))
    usados_c, usados_d = set(), set()
    for s, ci, di in sorted(pares, reverse=True):
        if ci in usados_c or di in usados_d:
            continue
        usados_c.add(ci); usados_d.add(di)
        d, c = filas_senado[di], cne[ci]
        d["nombre"] = c["nombre"]
        d["circunscripcion"] = c["circunscripcion"]
        d["lista"] = c["lista"]
    sin_cne = [d["nombre"] for i, d in enumerate(filas_senado) if i not in usados_d]
    if sin_cne:
        print("  En el directorio del Senado pero no en la lista del CNE:", ", ".join(sin_cne))
    return [c for i, c in enumerate(cne) if i not in usados_c]


def camara():
    t = bajar(URL_CAMARA + "/").decode("utf-8", errors="replace")
    k = "const departamentosInfo = "
    i = t.find(k)
    if i < 0:
        raise SystemExit("La página de la Cámara cambió: no encuentro departamentosInfo")
    datos, _ = json.JSONDecoder().raw_decode(t[i + len(k):])
    filas = []
    for circ, lista in datos.items():
        for r in lista:
            filas.append({"camara": "camara", "nombre": r["Nombre"].strip(), "partido": r["Partido"].strip(),
                          "circunscripcion": circ.title().replace("C.I.T.R.E.P", "CITREP"),
                          "foto_url": r.get("Imagen", ""), "perfil_url": r.get("Perfil", ""),
                          "fuente_url": URL_CAMARA})
    return filas


def foto(fila):
    destino = FOTOS / f"{fila['id']}.jpg"
    if destino.exists() or not fila["foto_url"]:
        return fila["id"], destino.exists()
    try:
        from PIL import Image
        crudo = bajar(fila["foto_url"])
        im = Image.open(io.BytesIO(crudo))
        im = im.convert("RGBA").convert("RGB") if im.mode in ("P", "LA", "RGBA") else im.convert("RGB")
        w, h = im.size
        lado = min(w, h)
        caja = ((w - lado) // 2, 0, (w - lado) // 2 + lado, lado)  # cuadrado desde arriba: conserva la cara
        im.crop(caja).resize((160, 160), Image.LANCZOS).save(destino, "JPEG", quality=82)
        return fila["id"], True
    except Exception as e:
        print(f"  sin foto {fila['id']}: {e}")
        return fila["id"], False


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    manuales = []
    if CSV.exists():
        with open(CSV, encoding="utf-8-sig", newline="") as f:
            manuales = [r for r in csv.DictReader(f, delimiter=";") if r.get("origen") == "manual"]

    sen = senado()
    faltan = emparejar_cne(sen)
    filas = sen + camara()
    ids = set()
    for r in filas:
        base = ("sen-" if r["camara"] == "senado" else "rep-") + slug(r["nombre"])
        r["id"] = base
        n = 2
        while r["id"] in ids:
            r["id"] = f"{base}-{n}"; n += 1
        ids.add(r["id"])
        r["bancada"] = bancada(r.get("lista") or r["partido"], r["circunscripcion"])
        r["persona_id"] = PERSONAS.get(sin_tildes(r["nombre"]), "")
        r["estado_curul"] = "ocupada"
        r["origen"] = "directorio"
        r["nota"] = ""
    for m in manuales:
        if m["id"] not in ids:
            filas.append(m); ids.add(m["id"])
    for c in faltan:
        cid = "sen-" + slug(c["nombre"])
        if cid in ids:
            continue
        print(f"  Elegido según el CNE y ausente del directorio: {c['nombre']} (se marca para revisar)")
        filas.append({"id": cid, "camara": "senado", "nombre": c["nombre"], "partido": c["lista"],
                      "bancada": bancada(c["lista"], c["circunscripcion"]), "circunscripcion": c["circunscripcion"],
                      "foto_url": "", "perfil_url": "", "fuente_url": c["fuente_url"],
                      "persona_id": PERSONAS.get(sin_tildes(c["nombre"]), ""), "estado_curul": "revisar",
                      "origen": "manual", "nota": "Elegido según el CNE; no figura en el directorio del Senado"})

    FOTOS.mkdir(parents=True, exist_ok=True)
    if "--sin-fotos" not in sys.argv:
        with ThreadPoolExecutor(4) as ex:
            ok = dict(ex.map(foto, filas))
    else:
        ok = {r["id"]: (FOTOS / f"{r['id']}.jpg").exists() for r in filas}
    for r in filas:
        r["foto"] = f"fotos/{r['id']}.jpg" if ok.get(r["id"]) else ""

    with open(CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(filas)

    sen = [r for r in filas if r["camara"] == "senado"]
    cam = [r for r in filas if r["camara"] == "camara"]
    print(f"Senado: {len(sen)} curules · Cámara: {len(cam)} curules · con foto: {sum(1 for r in filas if r['foto'])}")
    print(f"Escrito: {CSV.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()

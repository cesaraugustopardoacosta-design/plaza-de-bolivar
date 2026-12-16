"""Edad y municipios con mayor votación de cada curul.

Genera datos/perfiles_congreso.csv a partir de:
  - Fecha de nacimiento: perfil oficial de la Cámara (si la biografía la trae)
    y, si no, Congreso Visible (Universidad de los Andes).
  - Votos por municipio: resultados 2026 (Registraduría) publicados por
    La Silla Vacía en su visor de resultados (archivo elecciones_2026.parquet).

Uso:
  python herramientas/actualizar_perfiles.py --cache CARPETA
La carpeta de caché guarda lo descargado (perfiles HTML y el parquet) para no
volver a bajarlo. Necesita pandas y pyarrow.
"""
import argparse, csv, json, os, re, sys, time, unicodedata, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "datos")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"
CV = "https://congresovisible.uniandes.edu.co"
PARQUET = "https://mhkhobxbojvplxphrpbe.supabase.co/storage/v1/object/public/curules/elecciones_2026.parquet"
SILLA = "https://www.lasillavacia.com/silla-nacional/las-tripas-de-las-elecciones-al-congreso-y-consultas-2026/"
MESES = {m: i + 1 for i, m in enumerate("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split())}
MESES["setiembre"] = 9
STOP = {"de", "del", "la", "las", "los", "y", "jr"}

COLUMNAS = ["id", "fecha_nacimiento", "nacimiento_aprox", "nacimiento_fuente_url", "nacimiento_fuente_medio",
            "nacimiento_nota", "votos_tipo", "votos_lista", "votos_total",
            "mun1", "dep1", "votos1", "pct1", "mun2", "dep2", "votos2", "pct2", "mun3", "dep3", "votos3", "pct3",
            "votos_fuente_url", "votos_fuente_medio", "votos_nota"]


def sin_tildes(s):
    s = unicodedata.normalize("NFD", str(s))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def fichas(s):
    return frozenset(w for w in re.findall(r"[a-z]+", sin_tildes(s)) if w not in STOP and len(w) > 1)


def bajar(url, destino):
    if os.path.exists(destino):
        return open(destino, "rb").read()
    error = None
    for _ in range(3):
        try:
            req = urllib.request.Request(urllib.parse.quote(url, safe=":/%?=&#"), headers={"User-Agent": UA})
            datos = urllib.request.urlopen(req, timeout=120).read()
            open(destino, "wb").write(datos)
            return datos
        except Exception as e:
            error = e
            time.sleep(2)
    raise RuntimeError(f"No se pudo bajar {url}: {error}")


def texto(html):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    import html as h
    return re.sub(r"\s+", " ", h.unescape(s))


def fecha_bio(html):
    """Fecha de nacimiento escrita en la biografía oficial ("Nació en ..., el 14 de mayo de 1983")."""
    t = texto(html)
    i = t.find("Votos")
    bio = sin_tildes(t[i:i + 1500] if i >= 0 else "")
    m = re.search(r"naci[oó]\D{0,120}?(\d{1,2})\s*(?:de\s+)?(" + "|".join(MESES) + r")\s*(?:de|del)?\s*(19\d\d|20\d\d)", bio)
    if not m:
        return None
    return f"{m.group(3)}-{MESES[m.group(2)]:02d}-{int(m.group(1)):02d}"


def congreso_visible(cache):
    """Devuelve la lista de congresistas 2026-2030 de Congreso Visible con su fecha de nacimiento."""
    gente = []
    for corp, camara in ((1, "camara"), (2, "senado")):
        html = bajar(f"{CV}/congresistas/?rows=500&search=&page=1&corporacion={corp}&",
                     os.path.join(cache, f"cv_lista{corp}.html")).decode("utf-8", "replace")
        for slug, num in sorted(set(re.findall(r"/congresistas/perfil/([^\"?#/]+)/(\d+)", html))):
            gente.append({"slug": slug, "num": num, "camara": camara,
                          "url": f"{CV}/congresistas/perfil/{slug}/{num}/"})

    def leer(p):
        html = bajar(p["url"], os.path.join(cache, f"cv_{p['slug']}_{p['num']}.html")).decode("utf-8", "replace")
        m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
        d = json.loads(m.group(1))["props"]["pageProps"]["data"]
        p["nombre"] = f"{d['nombres']} {d['apellidos']}"
        p["nac"] = d.get("fechaNacimiento") or ""
        return p

    with ThreadPoolExecutor(4) as ex:
        return list(ex.map(leer, gente))


def emparejar(nombre, candidatos, clave):
    """Mejor coincidencia por palabras del nombre; exige ≥2 palabras y que no haya empate."""
    st = fichas(nombre)
    puntos = sorted(((len(st & c[clave]), i) for i, c in enumerate(candidatos)), reverse=True)
    if not puntos or puntos[0][0] < 2 or (len(puntos) > 1 and puntos[0][0] == puntos[1][0]):
        return None
    return candidatos[puntos[0][1]]


def votos(cache, curules):
    import pandas as pd
    ruta = os.path.join(cache, "elecciones_2026.parquet")
    bajar(PARQUET, ruta)
    d = pd.read_parquet(ruta)
    d = d[d.unidad == "Votos"].copy()
    d["descripcion"] = d["descripcion"].astype(object).where(d["descripcion"].notna(), None)
    cand = (d[d.descripcion.notna()]
            .groupby(["eleccion", "descripcion", "descripcion_secundaria"], dropna=False)
            .agg(valor_numerico=("valor_numerico", "sum"),
                 dep=("departamento", lambda x: x.dropna().mode().iat[0] if x.notna().any() else ""))
            .reset_index())
    cand["fichas"] = cand.descripcion.map(fichas)
    cand = cand.to_dict("records")
    salida = {}
    for c in curules:
        circ = sin_tildes(c["circunscripcion"])
        if c["camara"] == "camara":
            # Circunscripciones sin votos por municipio en la fuente: se dice, no se inventa.
            if "citrep" in sin_tildes(c["bancada"]) or "paz" in circ:
                salida[c["id"]] = {"tipo": "sin_datos", "nota": "Curul de paz (CITREP): la fuente no desagrega estos votos por municipio."}
                continue
            if "exterior" in circ or "internacional" in circ:
                salida[c["id"]] = {"tipo": "sin_datos", "nota": "Elegido por los colombianos en el exterior: sus votos no son de municipios colombianos."}
                continue
            if any(p in circ for p in ("negritud", "afro", "indigena", "oposicion")):
                salida[c["id"]] = {"tipo": "sin_datos", "nota": "Circunscripción especial: la fuente no trae estos votos."}
                continue
        elecciones = ["Senado"] if c["camara"] == "senado" else ["Camara"]
        st = fichas(c["nombre"])
        lista_c = [x for x in cand if x["eleccion"] in elecciones]
        if c["camara"] == "camara":
            # Solo candidatos de la misma circunscripción (departamento).
            lista_c = [x for x in lista_c if fichas(x["dep"]) & fichas(c["circunscripcion"])]
        orden = sorted(lista_c, key=lambda x: (len(x["fichas"] & st), x["valor_numerico"]), reverse=True)
        if not orden or len(orden[0]["fichas"] & st) < 2:
            continue
        a, b = orden[0], orden[1] if len(orden) > 1 else None
        if b and len(b["fichas"] & st) == len(a["fichas"] & st) and b["valor_numerico"] * 5 > a["valor_numerico"]:
            continue  # empate: mejor no adivinar
        filas = d[(d.eleccion == a["eleccion"]) & (d.descripcion == a["descripcion"])
                  & (d.descripcion_secundaria == a["descripcion_secundaria"])]
        tipo, nota = "candidato", ""
        if float(filas.valor_numerico.sum()) == 0:
            # Lista cerrada: no hay voto por persona; se usa el voto de la lista en su circunscripción.
            deps = set(filas.departamento.dropna())
            lista = d[(d.eleccion == a["eleccion"]) & (d.descripcion_secundaria == a["descripcion_secundaria"])
                      & d.descripcion.isna()]
            if a["eleccion"] != "Senado" and deps:
                lista = lista[lista.departamento.isin(deps)]
            if float(lista.valor_numerico.sum()) == 0:
                continue
            filas, tipo = lista, "lista"
            nota = "Lista cerrada: no hay voto por persona. Se muestran los municipios donde más votó la lista."
        total = float(filas.valor_numerico.sum())
        g = (filas.dropna(subset=["municipio"]).groupby(["municipio", "departamento"]).valor_numerico.sum()
             .sort_values(ascending=False).head(3))
        top = [(m, dep, int(v), round(100 * float(v) / total, 1)) for (m, dep), v in g.items() if v > 0]
        salida[c["id"]] = {"tipo": tipo, "lista": a["descripcion_secundaria"], "total": int(total),
                           "top": top, "nota": nota}
    return salida


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True, help="Carpeta para lo descargado")
    args = ap.parse_args()
    os.makedirs(args.cache, exist_ok=True)
    curules = list(csv.DictReader(open(os.path.join(DATOS, "curules.csv"), encoding="utf-8-sig"), delimiter=";"))

    # 1. Fechas de nacimiento
    cv = congreso_visible(args.cache)
    for p in cv:
        p["fichas"] = fichas(p["nombre"])
    filas = {}
    revisar = []
    for c in curules:
        f = {k: "" for k in COLUMNAS}
        f["id"] = c["id"]
        p = emparejar(c["nombre"], [x for x in cv if x["camara"] == c["camara"]], "fichas")
        nac_cv = p["nac"] if p and "1930" < (p["nac"] or "") < "2008" else ""
        nac_bio = ""
        if c["camara"] == "camara" and c.get("perfil_url"):
            try:
                html = bajar(c["perfil_url"], os.path.join(args.cache, f"cam_{c['id']}.html")).decode("utf-8", "replace")
                nac_bio = fecha_bio(html) or ""
            except RuntimeError:
                pass
        if nac_bio:
            f.update(fecha_nacimiento=nac_bio, nacimiento_fuente_url=c["perfil_url"],
                     nacimiento_fuente_medio="Perfil oficial, Cámara de Representantes")
            if nac_cv and nac_cv != nac_bio:
                f["nacimiento_nota"] = f"Congreso Visible registra {nac_cv}."
                revisar.append(c["id"])
        elif nac_cv:
            f.update(fecha_nacimiento=nac_cv, nacimiento_fuente_url=p["url"],
                     nacimiento_fuente_medio="Congreso Visible (Universidad de los Andes)")
            if nac_cv.endswith("-01-01"):
                f["nacimiento_aprox"] = "si"
                f["nacimiento_nota"] = "La fuente da el 1 de enero; puede que solo se conozca el año."
        else:
            revisar.append(c["id"])
        filas[c["id"]] = f

    # 2. Municipios con mayor votación
    v = votos(args.cache, curules)
    for cid, x in v.items():
        f = filas[cid]
        if x["tipo"] == "sin_datos":
            f.update(votos_tipo="sin_datos", votos_nota=x["nota"])
            continue
        if len(x["top"]) == 1 and x["top"][0][3] >= 99.9:
            x["nota"] = (x["nota"] + " " if x["nota"] else "") + "Su circunscripción es un solo municipio."
        f.update(votos_tipo=x["tipo"], votos_lista=x["lista"], votos_total=x["total"],
                 votos_fuente_url=SILLA, votos_fuente_medio="Registraduría (resultados 2026), vía La Silla Vacía",
                 votos_nota=x["nota"])
        for i, (m, dep, n, pct) in enumerate(x["top"], 1):
            f[f"mun{i}"], f[f"dep{i}"], f[f"votos{i}"], f[f"pct{i}"] = m, dep, n, pct
    por_id = {c["id"]: c for c in curules}
    for f in filas.values():
        if not f["votos_tipo"]:
            f["votos_tipo"] = "sin_datos"
            circ = sin_tildes(por_id[f["id"]]["circunscripcion"])
            if "oposicion" in circ:
                f["votos_nota"] = "Curul del Estatuto de la Oposición: no compitió en las listas de marzo."
            elif "indigena" in circ:
                f["votos_nota"] = "Circunscripción especial indígena: la fuente no trae estos votos."
            else:
                f["votos_nota"] = "No se encontró su votación en la fuente."

    with open(os.path.join(DATOS, "perfiles_congreso.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNAS, delimiter=";")
        w.writeheader()
        for c in curules:
            w.writerow(filas[c["id"]])
    con_fecha = sum(1 for f in filas.values() if f["fecha_nacimiento"])
    tipos = {}
    for f in filas.values():
        tipos[f["votos_tipo"]] = tipos.get(f["votos_tipo"], 0) + 1
    print(f"Fechas: {con_fecha} de {len(filas)}. Votos: {tipos}. Fechas en desacuerdo o faltantes: {len(revisar)}")
    for r in revisar:
        print("  revisar fecha:", r, filas[r]["nacimiento_nota"] or "sin fecha")
    for f in filas.values():
        if f["votos_tipo"] == "sin_datos":
            print("  sin votos:", f["id"])


if __name__ == "__main__":
    main()

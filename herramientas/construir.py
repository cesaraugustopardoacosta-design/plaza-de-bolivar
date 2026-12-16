"""Valida los CSV de datos/ y genera sitio/datos.js para el visor.

Uso:
    python herramientas/construir.py                 # incluye pendientes (uso local)
    python herramientas/construir.py --solo-aprobados  # para publicar

Si encuentra errores, los lista y no genera nada.
"""
import csv
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
SALIDA = RAIZ / "sitio" / "datos.js"

INSTITUCIONES = {"ejecutivo", "congreso", "externo"}
NIVELES = {"presidente", "gabinete", "presidencia", "viceministerio", "entidad",
           "fuerza_publica", "diplomatico", "senado", "camara", ""}
TIPOS = {
    "designacion_anunciada": "entra", "nombramiento": "entra", "posesion": "entra",
    "encargo": "entra", "asume_curul": "entra",
    "renuncia": "sale", "salida": "sale", "fin_encargo": "sale",
    "insubsistencia": "sale", "renuncia_curul": "sale", "perdida_investidura_firme": "sale",
    "silla_vacia": "proceso", "captura": "proceso", "llamado_juicio": "proceso",
    "perdida_investidura_1a": "proceso", "suspension": "proceso", "otro": "proceso",
}
NATURALEZAS = {"", "rotacion", "proceso_abierto", "sancion_en_firme"}
ESTADOS = {"pendiente", "aprobado", "rechazado"}
TIPOS_VINCULO = {"excongresista", "congresista_electo", "candidato_congreso", "utl",
                 "familiar", "socio_profesional", "cofundador_partido", "apoyo_campana",
                 "colaborador_cercano", "operador_politico"}
ESTADOS_CURUL = {"ocupada", "silla_vacia", "revisar"}
FECHA = re.compile(r"^\d{4}-\d{2}(-\d{2})?$")


def sin_tildes(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s or "")
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn").lower().strip()


def leer(nombre):
    with open(DATOS / nombre, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    solo_aprobados = "--solo-aprobados" in sys.argv
    errores = []

    personas = leer("personas.csv")
    eventos = leer("eventos.csv")
    vinculos = leer("vinculos.csv")

    ids = Counter(p["id"] for p in personas)
    for pid, n in ids.items():
        if n > 1:
            errores.append(f"personas: id repetido '{pid}'")
    for p in personas:
        if p["institucion"] not in INSTITUCIONES:
            errores.append(f"personas {p['id']}: institucion '{p['institucion']}'")
        if p["nivel"] not in NIVELES:
            errores.append(f"personas {p['id']}: nivel '{p['nivel']}'")
    por_id = {p["id"]: p for p in personas}

    for e in eventos:
        ref = f"eventos {e['id']}"
        if e["persona_id"] not in por_id:
            errores.append(f"{ref}: persona '{e['persona_id']}' no existe")
        if e["tipo"] not in TIPOS:
            errores.append(f"{ref}: tipo '{e['tipo']}'")
        elif TIPOS[e["tipo"]] != e["direccion"]:
            errores.append(f"{ref}: el tipo '{e['tipo']}' va con direccion '{TIPOS[e['tipo']]}'")
        if e["naturaleza"] not in NATURALEZAS:
            errores.append(f"{ref}: naturaleza '{e['naturaleza']}'")
        if e["direccion"] == "sale" and not e["naturaleza"]:
            errores.append(f"{ref}: una salida necesita naturaleza (rotacion o sancion_en_firme)")
        if e["tipo"] in ("captura", "llamado_juicio", "perdida_investidura_1a", "silla_vacia", "suspension") \
                and e["naturaleza"] == "sancion_en_firme":
            errores.append(f"{ref}: '{e['tipo']}' no puede ser sancion_en_firme")
        if not FECHA.match(e["fecha"]):
            errores.append(f"{ref}: fecha '{e['fecha']}' (usar AAAA-MM-DD o AAAA-MM)")
        if not e["fuente_url"].startswith("http"):
            errores.append(f"{ref}: falta fuente_url")
        if e["estado"] not in ESTADOS:
            errores.append(f"{ref}: estado '{e['estado']}'")
        if e["institucion"] not in ("ejecutivo", "congreso"):
            errores.append(f"{ref}: institucion '{e['institucion']}'")

    for v in vinculos:
        ref = f"vinculos {v['id']}"
        if v["persona_a"] not in por_id:
            errores.append(f"{ref}: persona_a '{v['persona_a']}' no existe")
        if v["persona_b"] != "@congreso" and v["persona_b"] not in por_id:
            errores.append(f"{ref}: persona_b '{v['persona_b']}' no existe")
        if v["tipo"] not in TIPOS_VINCULO:
            errores.append(f"{ref}: tipo '{v['tipo']}'")
        if v["es_puente"] not in ("si", "no"):
            errores.append(f"{ref}: es_puente '{v['es_puente']}'")
        if v["evidencia"] not in ("A", "B"):
            errores.append(f"{ref}: evidencia '{v['evidencia']}' (solo A o B, no hay rumores)")
        if not v["fuente_url"].startswith("http"):
            errores.append(f"{ref}: falta fuente_url")
        if v["estado"] not in ESTADOS:
            errores.append(f"{ref}: estado '{v['estado']}'")

    curules = leer("curules.csv") if (DATOS / "curules.csv").exists() else []
    for pid, n in Counter(c["id"] for c in curules).items():
        if n > 1:
            errores.append(f"curules: id repetido '{pid}'")
    for c in curules:
        ref = f"curules {c['id']}"
        if c["camara"] not in ("senado", "camara"):
            errores.append(f"{ref}: camara '{c['camara']}'")
        if c["estado_curul"] not in ESTADOS_CURUL:
            errores.append(f"{ref}: estado_curul '{c['estado_curul']}'")
        if not c["fuente_url"].startswith("http"):
            errores.append(f"{ref}: falta fuente_url")
        if c["persona_id"] and c["persona_id"] not in por_id:
            errores.append(f"{ref}: persona '{c['persona_id']}' no existe")
        if c["foto"] and not (RAIZ / "sitio" / c["foto"]).exists():
            errores.append(f"{ref}: no existe la foto {c['foto']}")

    posturas = leer("posturas.csv") if (DATOS / "posturas.csv").exists() else []
    for r in posturas:
        if r["postura"] not in ("gobierno", "independiente", "oposicion"):
            errores.append(f"posturas {r['id']}: postura '{r['postura']}'")
        if not r["fuente_url"].startswith("http"):
            errores.append(f"posturas {r['id']}: falta fuente_url")
    sin_postura = Counter()
    for c in curules:
        texto = sin_tildes(c["partido"]) + " | " + sin_tildes(c["circunscripcion"])
        regla = next((r for r in posturas if re.search(r["patron"], sin_tildes(c["partido"]))
                      or (r["id"].startswith("estatuto") and "oposicion" in sin_tildes(c["circunscripcion"]))), None)
        c["postura"] = regla["postura"] if regla else ""
        c["postura_id"] = regla["id"] if regla else ""
        if not regla:
            sin_postura[c["partido"]] += 1

    # Fotos de personas (Gobierno): datos/fotos_personas.csv
    if (DATOS / "fotos_personas.csv").exists():
        for f in leer("fotos_personas.csv"):
            ref = f"fotos_personas {f['persona_id']}"
            if f["persona_id"] not in por_id:
                errores.append(f"{ref}: persona inexistente")
                continue
            if not f["fuente_url"].startswith("http") or not f["credito"]:
                errores.append(f"{ref}: falta fuente o crédito")
            if not (RAIZ / "sitio" / f["foto"]).exists():
                errores.append(f"{ref}: no existe sitio/{f['foto']}")
            por_id[f["persona_id"]]["foto"] = {k: f[k] for k in ("foto", "fuente_url", "credito", "licencia")}

    # Edad y municipios con mayor votación (herramientas/actualizar_perfiles.py)
    perfiles = {}
    if (DATOS / "perfiles_congreso.csv").exists():
        ids_curules = {c["id"] for c in curules}
        for p in leer("perfiles_congreso.csv"):
            ref = f"perfiles_congreso {p['id']}"
            if p["id"] not in ids_curules:
                errores.append(f"{ref}: no existe en curules.csv")
            if p["fecha_nacimiento"]:
                if not re.fullmatch(r"(19|20)\d\d-\d\d-\d\d", p["fecha_nacimiento"]):
                    errores.append(f"{ref}: fecha_nacimiento '{p['fecha_nacimiento']}'")
                if not p["nacimiento_fuente_url"].startswith("http"):
                    errores.append(f"{ref}: fecha sin fuente")
            if p["votos_tipo"] not in ("candidato", "lista", "sin_datos"):
                errores.append(f"{ref}: votos_tipo '{p['votos_tipo']}'")
            if p["votos_tipo"] != "sin_datos" and not p["votos_fuente_url"].startswith("http"):
                errores.append(f"{ref}: votos sin fuente")
            mun = [{"municipio": p[f"mun{i}"], "departamento": p[f"dep{i}"],
                    "votos": int(p[f"votos{i}"]), "pct": float(p[f"pct{i}"])}
                   for i in (1, 2, 3) if p[f"mun{i}"]]
            perfiles[p["id"]] = {
                "nacimiento": p["fecha_nacimiento"], "nacimiento_aprox": p["nacimiento_aprox"] == "si",
                "nacimiento_fuente_url": p["nacimiento_fuente_url"],
                "nacimiento_fuente_medio": p["nacimiento_fuente_medio"], "nacimiento_nota": p["nacimiento_nota"],
                "votos_tipo": p["votos_tipo"], "votos_lista": p["votos_lista"],
                "votos_total": int(p["votos_total"] or 0), "municipios": mun,
                "votos_fuente_url": p["votos_fuente_url"], "votos_fuente_medio": p["votos_fuente_medio"],
                "votos_nota": p["votos_nota"],
            }

    if errores:
        print(f"{len(errores)} error(es). No se generó nada:\n")
        for err in errores:
            print("  -", err)
        sys.exit(1)

    def vale(fila):
        if fila["estado"] == "rechazado":
            return False
        return fila["estado"] == "aprobado" or not solo_aprobados

    eventos = [e for e in eventos if vale(e)]
    vinculos = [v for v in vinculos if vale(v)]
    eventos.sort(key=lambda e: (e["fecha"], e["id"]), reverse=True)

    paquete = {
        "generado": date.today().isoformat(),
        "solo_aprobados": solo_aprobados,
        "personas": personas,
        "eventos": eventos,
        "vinculos": vinculos,
        "posturas": posturas,
        "curules": [{k: c[k] for k in ("id", "camara", "nombre", "partido", "bancada", "circunscripcion",
                                       "foto", "perfil_url", "fuente_url", "persona_id", "estado_curul", "nota",
                                       "postura", "postura_id")} | {"perfil": perfiles.get(c["id"])}
                    for c in curules],
    }
    SALIDA.write_text(
        "// Generado por herramientas/construir.py. No editar a mano.\n"
        "window.PLAZA = " + json.dumps(paquete, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )

    dirs = Counter(e["direccion"] for e in eventos)
    pend = sum(1 for f in eventos + vinculos if f["estado"] == "pendiente")
    print(f"OK: {len(personas)} personas, {len(eventos)} eventos "
          f"(entra {dirs['entra']}, sale {dirs['sale']}, proceso {dirs['proceso']}), "
          f"{len(vinculos)} vínculos ({sum(v['es_puente'] == 'si' for v in vinculos)} puentes).")
    print(f"Curules: {sum(c['camara'] == 'senado' for c in curules)} en el Senado, "
          f"{sum(c['camara'] == 'camara' for c in curules)} en la Cámara, "
          f"{sum(bool(c['foto']) for c in curules)} con foto.")
    pc = Counter(c["postura"] or "sin declaración" for c in curules)
    print("Posturas: " + ", ".join(f"{k} {v}" for k, v in pc.most_common()))
    if sin_postura:
        print("  Sin postura asignada: " + "; ".join(f"{k} ({v})" for k, v in sin_postura.most_common()))
    print(f"Pendientes de revisión: {pend}")
    print(f"Escrito: {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()

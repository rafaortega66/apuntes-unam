#!/usr/bin/env python3
"""Vistas de lectura de SIB para el examen final.

- Por clase: mejora cada clase-NN.html (barra de lectura, índice, .txt desplegable,
  recuadros «Como está en tus apuntes», teoría abierta). Es idempotente.
- Por tema: genera por-tema.html + tema-1.html … tema-6.html reutilizando las secciones.
- Solo listas: genera listas.html con todos los recuadros.
- Repaso: genera repaso.html (por parcial) desde fuente/SIB-repaso.html.

Fuentes: las páginas de clase, decimo/SIB/SIB-Apuntes/*.txt y
decimo/SIB/SIB-Resumenes/fuente/SIB-precision.html.  Uso: python3 scripts/build_sib_lector.py
"""
import glob
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "materias", "seguridad-informatica-basica")
APUNTES = os.path.join(ROOT, "decimo", "SIB", "SIB-Apuntes")
PRECISION = os.path.join(ROOT, "decimo", "SIB", "SIB-Resumenes", "fuente", "SIB-precision.html")
REPASO = os.path.join(ROOT, "decimo", "SIB", "SIB-Resumenes", "fuente", "SIB-repaso.html")
V = "20261128f"

FECHAS = {1: "27 ago", 2: "1 sep", 3: "3 sep", 4: "8 sep", 5: "10 sep", 6: "17 sep", 7: "22 sep",
          8: "24 sep", 9: "29 sep", 10: "1 oct", 11: "6 oct", 12: "8 oct", 13: "13 oct",
          14: "15 oct", 15: "22 oct", 16: "27 oct", 17: "3 nov", 18: "5 nov", 19: "10 nov",
          20: "12 nov", 21: "17 nov", 22: "19 nov"}

# Orden de las páginas en la vista por clase (las actividades van en su fecha).
ORDEN = [f"clase-{n:02d}" for n in range(1, 15)] + ["actividad-01", "clase-15", "clase-16", "actividad-02"] + \
        [f"clase-{n:02d}" for n in range(17, 23)]

TEMAS = [
    (1, "Fundamentos teóricos", "Clases 1–5", [
        ("1.1 Concepto, ciclo de vida, auditorías y principios",
         "repaso-perdidas-riesgo-esquema ciclo-ptca-pdca auditorias hallazgos modelo-de-contexto principios"),
        ("1.2 Normatividad",
         "c3-normas-estandares c3-tcsec c3-itsec c3-ctcpec c3-common-criteria c3-bs7799 c3-27002-2022 c3-hipaa-nist-cobit c3-ejemplos"),
        ("1.3 Esquema de seguridad y perfiles de protección",
         "c4-esquema-seguridad c4-metodologia-pp c4-amenaza-estructura c4-ejemplos"),
        ("1.4 Servicios de seguridad",
         "c4-servicios-seguridad c5-6-servicios c5-control-acceso c5-mecanismos c5-bolero c5-integridad c5-norepudio-disp"),
    ]),
    (2, "Amenazas y vulnerabilidades", "Clases 6–10", [
        ("2.1 Amenazas",
         "c6-transicion c6-precision-amenazas c6-definiciones c6-cinco-fuentes c6-clasificaciones"),
        ("2.2 Vulnerabilidades: definición, tipos y cómo identificarlas",
         "c7-vulnerabilidad c7-clasificaciones c7-organizacional c7-actividad"),
        ("2.2 Amenaza contra vulnerabilidad (práctica)",
         "c8-repaso c8-ejercicio-celular c8-vulnerabilidades-humanas c8-ejercicio20 c8-casos-reales c9-recapitulacion c9-video c9-escudo"),
        ("2.2 Análisis y escaneo de vulnerabilidades, CVE, NVD y CVSS",
         "c10-verificacion c10-tipos-analisis c10-escaneo c10-cve-cvss c10-ciberterrorismo"),
    ]),
    (3, "Ataques, técnicas de intrusión y mecanismos", "Clases 10, 12–14", [
        ("3.1 Ataques: definición, clasificación y etapas",
         "c10-ataques c12-intencion c12-lugar c12-evidencia c12-etapas c12-saludintegral"),
        ("3.2 Atacantes",
         "c13-atacantes c13-ubicacion c13-tipos c13-equipos"),
        ("3.3–3.6 Técnicas de intrusión",
         "c13-intrusion c14-malware c14-fisicos c14-accion a01-temas"),
        ("3.7 Mecanismos de seguridad",
         "c14-mecanismos c14-clasificaciones c14-ejercicio"),
    ]),
    (4, "Políticas de seguridad y planes de contingencia", "Clases 15–18", [
        ("4.1 Políticas: definición, actualización, objetivos y principios",
         "c15-definicion c15-actualizacion c15-alcance c15-sanciones c15-principios"),
        ("4.1 Cómo se redactan y desarrollan",
         "c16-repaso c16-redaccion c16-grupo c16-rubros c16-ejercicio c17-fases c18-retro"),
        ("4.1.4 Modelos de seguridad",
         "c17-modelos c17-acceso c17-flujo c17-integridad a02-definiciones a02-acceso a02-flujo a02-integridad"),
        ("4.2 Planes de contingencia",
         "c17-contingencia c18-ventajas c18-subplanes c18-cinco c18-ejercicio"),
    ]),
    (5, "Análisis y gestión de riesgos", "Clases 19–20", [
        ("5.1 Terminología y recopilación de información",
         "c19-preguntas c19-recopilar c19-residual"),
        ("5.2–5.4 Cuantitativo, cualitativo y los 8 pasos",
         "c19-metodos c19-pasos c19-periodicidad"),
        ("5.5 Costos, gestión, técnicas y matriz de riesgos",
         "c20-repaso c20-costos c20-criticos c20-tecnicas c20-matriz c20-ejercicio"),
    ]),
    (6, "Auditoría y ética informática", "Clase 21", [
        ("Auditoría informática", "c21-auditoria-informatica-que c21-los-ocho-pasos"),
        ("6.5 Ética informática, códigos y principios",
         "c21-etica-informatica-y c21-codigos-deontologicos-leyes c21-principios-de-la"),
    ]),
]

AVISOS_TEMA = {
    6: "La Clase 22 (19 nov) anunció la <strong>LFPDPPP</strong> y no hay audio, apuntes ni material de ella. "
       "Tampoco hay en el sitio nada visto sobre delito informático ni legislaciones (6.1–6.4): pide esa clase a alguien del grupo.",
}


def leer(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def escribir(path, s):
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)


def texto(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def bloques_details(s):
    """Devuelve (inicio, fin, id, html) de cada <details class="section-block sec…"> de primer nivel."""
    out = []
    pos = 0
    abre = re.compile(r'<details class="section-block sec[^"]*" id="([^"]+)"[^>]*>')
    while True:
        m = abre.search(s, pos)
        if not m:
            return out
        nivel = 0
        for t in re.finditer(r"<details\b|</details>", s[m.start():]):
            nivel += 1 if t.group(0) != "</details>" else -1
            if nivel == 0:
                fin = m.start() + t.end()
                break
        else:
            raise ValueError("details sin cerrar: " + m.group(1))
        out.append((m.start(), fin, m.group(1), s[m.start():fin]))
        pos = fin


def tipo(sec_id):
    for suf in ("examen", "prueba", "contexto", "pendiente", "estado", "apuntes", "referencias", "nota", "puntosclave"):
        if sec_id.endswith("-" + suf):
            return suf
    return "teoria"


def titulo(bloque):
    m = re.search(r"<summary[^>]*>(.*?)</summary>", bloque, re.S)
    t = re.sub(r'<span class="chip[^"]*">.*?</span>', "", m.group(1), flags=re.S) if m else ""
    return texto(t)


def sin_numero(t):
    return re.sub(r"^\d+ · ", "", t)


def cargar_precision():
    return dict((k, v.strip()) for k, v in
                re.findall(r'<template data-sec="([^"]+)">(.*?)</template>', leer(PRECISION), re.S))


def caja(contenido):
    return ('\n<!--lx:caja--><div class="lx-caja"><div class="lx-caja-t">📌 Como está en tus apuntes (lo que presentó en clase)</div>\n'
            + contenido + "\n</div><!--/lx:caja-->")


def limpiar(s):
    s = re.sub(r"\n?<!--lx:(\w+)-->.*?<!--/lx:\1-->", "", s, flags=re.S)
    return s


def txt_de(n):
    r = glob.glob(os.path.join(APUNTES, f"SIB-Apuntes-Clase{n:02d}-*.txt"))
    return r[0] if r else None


def nombre(pagina):
    k, n = pagina.split("-")
    return f"Clase {n}" if k == "clase" else f"Actividad {int(n)}"


def vistas(activa):
    items = [("clase", "index.html#por-clase", "Por clase"), ("tema", "por-tema.html", "Por tema"),
             ("repaso", "repaso.html", "Repaso"), ("listas", "listas.html", "Solo listas")]
    enlaces = ""
    for k, h, t in items:
        on = ' class="on"' if k == activa else ""
        enlaces += f'<a href="{h}"{on}>{t}</a>'
    return f'<div class="lx-vistas">{enlaces}</div>'


def barra(activa):
    return (f'<div class="lx-barra">{vistas(activa)}<div class="lx-tools">'
            '<button type="button" data-lx="abrir">Abrir todo</button>'
            '<button type="button" data-lx="cerrar">Cerrar todo</button>'
            '<button type="button" data-lx="menos" aria-label="Letra más chica">A−</button>'
            '<button type="button" data-lx="mas" aria-label="Letra más grande">A+</button></div></div>')


def pie(pagina, orden, rotulo):
    i = orden.index(pagina)
    prev_ = f'<a href="{orden[i-1]}.html">← {rotulo(orden[i-1])}</a>' if i else "<span></span>"
    next_ = f'<a href="{orden[i+1]}.html">{rotulo(orden[i+1])} →</a>' if i + 1 < len(orden) else "<span></span>"
    return (f'<div class="lx-pie">{prev_}<button type="button" data-lx="leida" data-pagina="{pagina}">'
            f'Marcar como estudiada</button>{next_}</div>')


def cabeza(s):
    if "assets/lector.css" not in s:
        s = s.replace("</head>", f'<link rel="stylesheet" href="../../assets/lector.css?v={V}">\n'
                                 f'<script src="../../assets/lector.js?v={V}" defer></script>\n</head>', 1)
    return s.replace("<body>", '<body class="lector">', 1)


def mejorar_clase(pagina, precision):
    path = os.path.join(DIR, pagina + ".html")
    s = cabeza(limpiar(leer(path)))
    bloques = bloques_details(s)
    if not bloques:
        return
    # De atrás hacia adelante para no mover posiciones.
    for ini, fin, sid, b in reversed(bloques):
        t = tipo(sid)
        abre = re.match(r"<details[^>]*>", b).group(0)
        nuevo = abre.replace(" open>", ">")
        if t == "teoria" or sid.endswith("-indicaciones"):
            nuevo = nuevo[:-1] + " open>"
        b = nuevo + b[len(abre):]
        if sid in precision:
            k = b.index("</summary>") + len("</summary>")
            b = b[:k] + caja(precision[sid]) + b[k:]
        s = s[:ini] + b + s[fin:]

    teoria = [(sid, titulo(b)) for _, _, sid, b in bloques if tipo(sid) == "teoria"]
    indice = ""
    if teoria:
        li = "".join(f'<li><a href="#{i}">{html.escape(sin_numero(t))}</a></li>' for i, t in teoria)
        indice = f'<nav class="lx-indice"><strong>En esta clase</strong><ol>{li}</ol></nav>'
    apuntes = ""
    if pagina.startswith("clase-"):
        n = int(pagina[-2:])
        f = txt_de(n)
        if f:
            rel = "../../decimo/SIB/SIB-Apuntes/" + os.path.basename(f)
            apuntes = (f'<details class="section-block sec lx-txt" id="c{n}-apuntes"><summary><span class="stitle">'
                       '✍️ Mis apuntes de esta clase (.txt)</span></summary>\n'
                       f'<pre>{html.escape(leer(f).strip())}</pre>\n<p><a href="{rel}" target="_blank">Abrir el archivo .txt</a></p>\n</details>')
        else:
            apuntes = '<p class="lx-sin">✍️ No hay .txt tuyo de esta clase.</p>'
    arriba = f"\n<!--lx:arriba-->{barra('clase')}\n{indice}\n{apuntes}<!--/lx:arriba-->"
    primero = bloques_details(s)[0][0]
    s = s[:primero].rstrip() + arriba + "\n\n" + s[primero:]
    abajo = f"<!--lx:abajo-->{pie(pagina, ORDEN, nombre)}<!--/lx:abajo-->"
    k = s.rindex("</div>", 0, s.rindex("</body>"))
    s = s[:k].rstrip("\n") + "\n" + abajo + "\n" + s[k:]
    escribir(path, s)


def secciones():
    """id -> (pagina, html de la sección ya con su recuadro)."""
    todo = {}
    for pagina in ORDEN:
        for _, _, sid, b in bloques_details(leer(os.path.join(DIR, pagina + ".html"))):
            todo[sid] = (pagina, b)
    return todo


def fuente(pagina):
    if pagina.startswith("clase-"):
        return f"{nombre(pagina)} · {FECHAS[int(pagina[-2:])]}"
    return nombre(pagina)


def copia(sid, pagina, b):
    def con_fuente(m):
        interior = re.sub(r"(<span class=.stitle.>)[0-9]+ · ", r"\1", m.group(2))
        return f'<summary{m.group(1)}>{interior}<span class="lx-fuente">{fuente(pagina)}</span></summary>'

    b = re.sub(r"<summary([^>]*)>(.*?)</summary>", con_fuente, b, count=1, flags=re.S)
    return b + f'\n<p class="lx-ver"><a href="{pagina}.html#{sid}">Ver en la {nombre(pagina).lower()} →</a></p>'


def plantilla(titulo_pag, h2, prof, cuerpo, volver=("index.html", "← Seguridad Informática Básica")):
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="formato" content="no-aplica">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{titulo_pag}</title>
<link rel="stylesheet" href="../../assets/style.css?v=20261110a">
<link rel="stylesheet" href="../../assets/lector.css?v={V}">
<script src="../../assets/app.js?v=20261103a" defer></script>
<script src="../../assets/lector.js?v={V}" defer></script>
</head>
<body class="lector">
<div class="wrap">
<a class="back" href="{volver[0]}">{volver[1]}</a>
<div class="detail-head" style="border-color:#E8735C"><h2>{h2}</h2>
  <p class="prof">{prof}</p>
</div>
{cuerpo}
</div>
</body>
</html>
'''


def construir_temas():
    todo = secciones()
    usadas = set()
    paginas = [f"tema-{t[0]}" for t in TEMAS]
    rot = lambda p: f"Tema {p[-1]}"
    for num, nom, clases, grupos in TEMAS:
        cuerpo = [barra("tema")]
        if num in AVISOS_TEMA:
            cuerpo.append(f'<p class="lx-aviso">⚠️ {AVISOS_TEMA[num]}</p>')
        cuerpo.append('<nav class="lx-indice"><strong>Subtemas</strong><ol>' + "".join(
            f'<li><a href="#s{i}">{g}</a></li>' for i, (g, _) in enumerate(grupos)) + "</ol></nav>")
        paginas_tema = []
        for i, (g, ids) in enumerate(grupos):
            cuerpo.append(f'<h3 class="lx-sub" id="s{i}">{g}</h3>')
            for sid in ids.split():
                if sid not in todo:
                    raise SystemExit(f"No existe la sección {sid} (tema {num})")
                p, b = todo[sid]
                usadas.add(sid)
                if p not in paginas_tema:
                    paginas_tema.append(p)
                cuerpo.append(copia(sid, p, b))
        extra = []
        if num == 1:
            for sid, (p, b) in todo.items():
                if p == "clase-02":
                    usadas.add(sid)
                    extra.append(copia(sid, p, b.replace(" open>", ">", 1)))
            cuerpo.append('<h3 class="lx-sub">Complemento: ejercicio de normas del Equipo 4 (Clase 02)</h3>' + "".join(extra))
        qa = []
        for p in paginas_tema:
            for suf in ("examen", "prueba"):
                for sid, (pp, b) in todo.items():
                    if pp == p and tipo(sid) == suf:
                        b = b.replace(" open>", ">", 1).replace(f' id="{sid}"', f' id="t{num}-{sid}"')
                        qa.append(copia(f"{sid}", p, b))
        if qa:
            cuerpo.append('<h3 class="lx-sub">Para comprobar que lo sabes</h3>'
                          '<p class="lx-sin">Va por clase, así que puede traer preguntas de un tema vecino.</p>' + "".join(qa))
        cuerpo.append(pie(f"tema-{num}", paginas, rot))
        escribir(os.path.join(DIR, f"tema-{num}.html"), plantilla(
            f"SIB · Tema {num}", f"Tema {num} · {nom}", f"{clases} · todo lo visto, ordenado por subtema.",
            "\n".join(cuerpo), ("por-tema.html", "← Todos los temas")))
    faltan = [s for s, (p, _) in todo.items() if tipo(s) == "teoria" and s not in usadas
              and p != "clase-22" and not s.endswith("-indicaciones")]
    if faltan:
        print("AVISO, secciones sin tema:", faltan)


def tarjetas_tema():
    todo = secciones()
    out = []
    for num, nom, clases, grupos in TEMAS:
        subs = "".join(f'<li><a href="tema-{num}.html#s{i}">{g}</a></li>' for i, (g, _) in enumerate(grupos))
        out.append(f'<div class="lx-tema" data-lx-pagina="tema-{num}"><a class="clase-link" href="tema-{num}.html">'
                   f'<span class="cl-n">Tema {num}</span><span class="cl-t">{clases}</span>'
                   f'<span class="cl-d">{nom}</span></a><ul>{subs}</ul></div>')
    return "\n".join(out)


def construir_indices(precision):
    escribir(os.path.join(DIR, "por-tema.html"), plantilla(
        "SIB · Por tema", "Por tema", "Los 6 temas del curso. Cada uno junta lo de todas sus clases.",
        barra("tema") + "\n" + tarjetas_tema()))

    todo = secciones()
    cuerpo = [barra("listas"),
              '<p class="lx-aviso">Definiciones, clasificaciones y pasos tal como están en tus .txt. '
              'Las clases 1–6 y 9 no tienen .txt: ahí van los puntos clave de la página, sacados del audio.</p>']
    for num, nom, _, grupos in TEMAS:
        cuerpo.append(f'<h3 class="lx-sub">Tema {num} · {nom}</h3>')
        hechas = set()
        for _, ids in grupos:
            for sid in ids.split():
                p = todo[sid][0]
                n = int(p[-2:])
                if p.startswith("clase-") and not txt_de(n) and p not in hechas:
                    hechas.add(p)
                    m = re.search(r'<div class="puntos-clave">(.*?)</div>', leer(os.path.join(DIR, p + ".html")), re.S)
                    m = m or re.search(r'<details[^>]*id="[^"]*puntosclave"[^>]*>.*?</summary>(.*?)</details>',
                                       leer(os.path.join(DIR, p + ".html")), re.S)
                    if m:
                        interior = re.sub(r"<h4>.*?</h4>", "", m.group(1), flags=re.S)
                        cuerpo.append(f'<details class="section-block sec" open><summary><span class="stitle">Puntos clave</span>'
                                      f'<span class="lx-fuente">{fuente(p)}</span></summary>{interior}</details>')
                if sid in precision:
                    t = sin_numero(titulo(todo[sid][1]))
                    cuerpo.append(f'<details class="section-block sec" open><summary><span class="stitle">{html.escape(t)}</span>'
                                  f'<span class="lx-fuente">{fuente(p)}</span></summary><div class="lx-caja">{precision[sid]}</div></details>')
    escribir(os.path.join(DIR, "listas.html"), plantilla(
        "SIB · Solo listas", "Solo listas", "Lo que hay que saberse de memoria, en orden de temario.", "\n".join(cuerpo)))

    # Vista «Por tema» de la portada de la materia.
    path = os.path.join(DIR, "index.html")
    s = leer(path)
    ini = s.index('<div class="v-tema">')
    fin = s.index('<div class="v-clase">')
    s = (s[:ini] + '<div class="v-tema">\n<p class="empty" style="padding:8px 0 16px">Los 6 temas, con todo lo visto. '
         'Comprimido por parcial: <a href="repaso.html">Repaso</a>. Puras definiciones y pasos: <a href="listas.html">Solo listas</a>.</p>\n'
         + tarjetas_tema() + "\n</div>\n\n" + s[fin:])
    if "assets/lector.css" not in s:
        s = s.replace("</head>", f'<link rel="stylesheet" href="../../assets/lector.css?v={V}">\n'
                                 f'<script src="../../assets/lector.js?v={V}" defer></script>\n</head>', 1)
    escribir(path, s)


def construir_repaso(precision):
    cuerpo = re.sub(r"\{\{caja:([\w-]+)\}\}",
                    lambda m: f'<div class="lx-caja">{precision[m.group(1)]}</div>', leer(REPASO).strip())
    escribir(os.path.join(DIR, "repaso.html"), plantilla(
        "SIB · Repaso", "Repaso para el final", "Todo el curso comprimido, para contestar de memoria.",
        barra("repaso") + "\n" + cuerpo
        + f'\n<script src="../../assets/rapida.js?v={V}" defer></script>'))


def main():
    precision = cargar_precision()
    ids = set()
    for pagina in ORDEN:
        mejorar_clase(pagina, precision)
        ids |= {b[2] for b in bloques_details(leer(os.path.join(DIR, pagina + ".html")))}
    huerfanos = set(precision) - ids
    if huerfanos:
        raise SystemExit(f"Recuadros sin sección: {sorted(huerfanos)}")
    construir_temas()
    construir_indices(precision)
    construir_repaso(precision)
    print(f"OK: {len(ORDEN)} clases, {len(TEMAS)} temas, {len(precision)} recuadros")


if __name__ == "__main__":
    main()

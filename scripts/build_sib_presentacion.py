#!/usr/bin/env python3
"""Presentación de estudio de SIB, todo el curso (fondo blanco, texto negro): una idea por diapositiva,
diagramas y, tras cada tema, preguntas y respuestas. Contenido: vista Repaso del sitio
(SIB-repaso.html + SIB-precision.html). Genera el PDF con Chrome sin ventana."""
import re
import subprocess
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "decimo/SIB/SIB-Resumenes/SIB-presentacion-curso.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
@page { size: 1280px 720px; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Helvetica, Arial, sans-serif; color: #000; background: #fff; }
section { width: 1280px; height: 720px; padding: 46px 64px 40px; position: relative;
  overflow: hidden; page-break-after: always; display: flex; flex-direction: column; }
section:last-child { page-break-after: auto; }
.tema { font-size: 19px; letter-spacing: .06em; text-transform: uppercase; color: #555; }
h1 { font-size: 44px; line-height: 1.15; margin: 8px 0 26px; }
.cuerpo { flex: 1; min-height: 0; display: flex; flex-direction: column; justify-content: center; gap: 22px; }
ul, ol { padding-left: 40px; }
li { font-size: 33px; line-height: 1.35; margin-bottom: 16px; }
p { font-size: 31px; line-height: 1.4; }
.grande { font-size: 52px; text-align: center; font-weight: bold; }
.truco { border: 3px solid #000; border-radius: 14px; padding: 16px 24px; font-size: 27px; line-height: 1.4; }
table { border-collapse: collapse; width: 100%; }
td, th { border: 2px solid #000; padding: 13px 18px; font-size: 27px; line-height: 1.3; text-align: left; vertical-align: top; }
th { background: #eee; }
.cajas { display: grid; gap: 20px; }
.c2 { grid-template-columns: 1fr 1fr; } .c3 { grid-template-columns: 1fr 1fr 1fr; }
.caja { border: 3px solid #000; border-radius: 16px; padding: 22px; font-size: 27px; line-height: 1.35; }
.caja b { display: block; font-size: 31px; margin-bottom: 8px; }
.preg { background: #000; color: #fff; display: inline-block; padding: 3px 14px; border-radius: 8px; }
svg { width: 100%; height: auto; display: block; }
svg text { font-family: Helvetica, Arial, sans-serif; fill: #000; }
.chico li { font-size: 32px; margin-bottom: 12px; } .chico p { font-size: 29px; margin-top: 8px; }
.ajuste { display: flex; flex-direction: column; gap: 22px; }
.ajuste > svg { max-height: 540px; }
.denso li { font-size: 29px; margin-bottom: 12px; } .denso p { font-size: 29px; }
.col2 ul, .col2 ol { columns: 2; column-gap: 56px; } .col2 li { font-size: 29px; break-inside: avoid; }
.matriz td, .matriz th { text-align: center; font-size: 25px; padding: 16px 8px; }
.compacta td, .compacta th { font-size: 24px; padding: 9px 14px; }
.indice { columns: 2; column-gap: 70px; }
.indice a { display: flex; justify-content: space-between; gap: 16px; color: #000; text-decoration: none;
  font-size: 25px; line-height: 1.3; padding: 5px 0; border-bottom: 1px solid #ccc; break-inside: avoid; }
/* tintas: azul = definiciones, verde = listas y pasos, rojo = ojo */
.az, .az b, .az td, .az li { color: #0b46c4; }
.ve { color: #0a7a2f; } li.ve::marker { color: #0a7a2f; } .ve b { color: #0a7a2f; }
.ro, .ro b, .ro td, .ro li { color: #c40000; } li.ro::marker { color: #c40000; }
li.az::marker { color: #0b46c4; }
svg.pasos rect[rx] { stroke: #0a7a2f; } svg.pasos text.t { fill: #0a7a2f; }
.leyenda { display: flex; justify-content: center; gap: 16px 34px; flex-wrap: wrap; font-size: 27px; font-weight: bold; }
.num { position: absolute; right: 28px; bottom: 18px; font-size: 16px; color: #777; }
"""

diapos = []


def d(tema, titulo, *cuerpo):
    diapos.append(f'<div class="tema">{tema}</div><h1>{titulo}</h1><div class="cuerpo">{"".join(cuerpo)}</div>')


def ul(*xs, tag="ul", extra=""):
    return f"<{tag}{extra}>" + "".join(f"<li>{x}</li>" for x in xs) + f"</{tag}>"


def ol(*xs, desde=1):
    return ul(*xs, tag="ol", extra=f' start="{desde}"')


def truco(x):
    return f'<div class="truco"><b>Truco:</b> {x}</div>'


def p(x, clase=""):
    return f'<p class="{clase}">{x}</p>'


def tabla(cab, *filas):
    f = lambda t, xs: "<tr>" + "".join(f"<{t}>{x}</{t}>" for x in xs) + "</tr>"
    return "<table>" + f("th", cab) + "".join(f("td", x) for x in filas) + "</table>"


def cajas(n, *xs):
    return f'<div class="cajas c{n}">' + "".join(f'<div class="caja"><b>{t}</b>{c}</div>' for t, c in xs) + "</div>"


def repaso(tema, pares):
    """Diapositiva de preguntas y, enseguida, la de respuestas."""
    d(tema, '<span class="preg">Sin mirar atrás</span>', ol(*[q for q, _ in pares]),
      p("Contesta en voz alta o en papel antes de pasar la página."))
    d(tema, "Respuestas", tabla(["Pregunta", "Respuesta"], *[(q, a) for q, a in pares]))


# ---------- dibujos ----------
def svg(w, h, dentro):
    return (f'<svg viewBox="0 0 {w} {h}"><defs><marker id="f" viewBox="0 0 10 10" refX="9" refY="5" '
            'markerWidth="13" markerHeight="13" markerUnits="userSpaceOnUse" orient="auto">'
            f'<path d="M0 0L10 5L0 10z" fill="#000"/></marker></defs>{dentro}</svg>')


def caja_svg(x, y, w, h, *lineas, tam=25):
    cx, cy = x + w / 2, y + h / 2 - (len(lineas) - 1) * (tam * .62)
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="#000" stroke-width="3"/>'
    for i, t in enumerate(lineas):
        peso = "bold" if i == 0 else "normal"
        s += (f'<text class="{"t" if i == 0 else ""}" x="{cx}" y="{cy + i * tam * 1.24 + tam * .35}" text-anchor="middle" '
              f'font-size="{tam if i == 0 else tam - 5}" font-weight="{peso}">{t}</text>')
    return s


def flecha(x1, y1, x2, y2, rotulo="", lx=None, ly=None, grosor=2.2):
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="{grosor}" marker-end="url(#f)"/>'
    if rotulo:
        lx = (x1 + x2) / 2 if lx is None else lx
        ly = (y1 + y2) / 2 if ly is None else ly
        a = len(rotulo) * 10.2 + 14
        s += (f'<rect x="{lx - a / 2}" y="{ly - 14}" width="{a}" height="28" fill="#fff"/>'
              f'<text x="{lx}" y="{ly + 7}" text-anchor="middle" font-size="20">{rotulo}</text>')
    return s


def contexto(solo_cadena=False):
    G = 5
    s = ""
    if not solo_cadena:
        s += flecha(480, 41, 180, 138, "implementan", 305, 91)
        s += flecha(700, 41, 1010, 248, "protegen", 868, 153)
        s += flecha(590, 72, 590, 248, "quieren bajar", 590, 150)
        s += flecha(520, 72, 232, 358, "identifican", 315, 276)
        s += flecha(110, 202, 110, 358, "pueden tener")
        s += flecha(260, 180, 478, 262, "reducen", 322, 203)
        s += flecha(590, 450, 590, 314, "aumentan")
        s += flecha(682, 450, 938, 314, "dañan")
        s += flecha(1030, 450, 1030, 314, "quieren dañar")
    # la cadena del ataque, en grueso
    s += flecha(920, 481, 702, 481, "provocan", grosor=G)
    s += flecha(480, 481, 262, 410, "explotan", grosor=G)
    s += flecha(260, 374, 478, 298, "ocasionan", grosor=G)
    s += flecha(700, 281, 918, 281, "recaen en", grosor=G)
    if not solo_cadena:
        s += caja_svg(480, 10, 220, 62, "Propietarios")
        s += caja_svg(40, 140, 220, 62, "Mecanismos")
    s += caja_svg(40, 360, 220, 62, "Vulnerabilidades", tam=23)
    s += caja_svg(480, 250, 220, 62, "Riesgos")
    s += caja_svg(920, 250, 220, 62, "Bienes")
    s += caja_svg(480, 450, 220, 62, "Amenazas")
    s += caja_svg(920, 450, 220, 62, "Agentes", "amenazantes", tam=23)
    return svg(1180, 522, s)


def pdca():
    s = caja_svg(440, 6, 300, 100, "1 · Plan", "Planeación", tam=30)
    s += caja_svg(810, 200, 300, 100, "2 · Do", "Protección", tam=30)
    s += caja_svg(440, 394, 300, 100, "3 · Check", "Detección", tam=30)
    s += caja_svg(70, 200, 300, 100, "4 · Act", "Reacción", tam=30)
    for a in [(750, 66, 940, 192), (940, 308, 752, 440), (428, 440, 240, 308), (240, 192, 428, 66)]:
        s += flecha(*a, grosor=4)
    s += '<text x="590" y="262" text-anchor="middle" font-size="34" font-weight="bold">ciclo continuo</text>'
    return svg(1180, 500, s)


def escalera(pasos, w=1150, alto=76):
    """Cajas de izquierda a derecha unidas por flechas."""
    n = len(pasos)
    hueco = 46
    a = (w - hueco * (n - 1)) / n
    s = ""
    for i, lineas in enumerate(pasos):
        x = i * (a + hueco)
        s += caja_svg(x + 2, 10, a - 4, alto * 2, *lineas, tam=24)
        if i < n - 1:
            s += flecha(x + a, 10 + alto, x + a + hueco - 2, 10 + alto, grosor=4)
    return svg(w, alto * 2 + 20, s)


def cvss():
    def barra(y, nombre, tramos):
        s = f'<text x="0" y="{y + 52}" font-size="30" font-weight="bold">{nombre}</text>'
        x = 180
        for ancho, color, a, b in tramos:
            s += (f'<rect x="{x}" y="{y}" width="{ancho}" height="94" fill="{color}" stroke="#000" stroke-width="3"/>'
                  f'<text x="{x + ancho / 2}" y="{y + 42}" text-anchor="middle" font-size="27" font-weight="bold">{a}</text>'
                  f'<text x="{x + ancho / 2}" y="{y + 74}" text-anchor="middle" font-size="23">{b}</text>')
            x += ancho
        return s
    s = barra(10, "v2", [(380, "#b9e4b0", "Bajo", "verde"), (300, "#ffe96b", "Mediano", "amarillo"),
                         (290, "#ff9a90", "Alto", "rojo")])
    s += barra(150, "v3 y v4", [(380, "#b9e4b0", "Bajo", "0.1 – 3.9"), (300, "#ffe96b", "Mediano", "4.0 – 6.9"),
                                (180, "#ffc27a", "Alto", "7.0 – 8.9"), (110, "#ff9a90", "Crítico", "9.0 – 10")])
    return svg(1150, 252, s)


# ---------- contenido ----------
diapos.append(
    '<div class="cuerpo" style="text-align:center"><p class="grande" style="font-size:64px">Seguridad Informática Básica</p>'
    '<p>Todo el curso para el final · 53 secciones, las mismas del Repaso del sitio</p>'
    '<p style="margin-top:30px">Lee, tapa y contesta. Las páginas con fondo negro en el título son para ponerte a prueba.</p>'
    '<div class="leyenda" style="margin-top:34px"><span style="color:#0b46c4">AZUL: definiciones</span>'
    '<span style="color:#0a7a2f">VERDE: listas, clasificaciones y pasos</span>'
    '<span style="color:#c40000">ROJO: ojo, no confundir, fórmulas</span><span>NEGRO: lo demás</span></div>'
    '<p style="font-size:24px;margin-top:24px">De la Clase 22 (ley de protección de datos) no hay material.</p></div>')


def parte(titulo, rango):
    diapos.append(f'<div class="cuerpo" style="text-align:center"><p class="grande" style="font-size:60px">{titulo}</p>'
                  f'<p>{rango}</p></div>')


parte("Parte 1 · Fundamentos a CVSS", "Secciones 1 a 16 (primer parcial)")

T = "1 · Las 3 preguntas"
d(T, "El esquema de seguridad empieza con 3 preguntas",
  cajas(3, ("¿Qué se quiere proteger?", "Identificar los <u>bienes</u> y jerarquizarlos."),
        ("¿De qué?", "Identificar <u>amenazas</u> y <u>vulnerabilidades</u>."),
        ("¿Cómo?", "Identificar <u>mecanismos</u> de seguridad.")),
  truco("<b>Qué</b> → bienes · <b>De qué</b> → A y V (amenazas y vulnerabilidades) · <b>Cómo</b> → mecanismos."))
repaso(T, [("¿Qué se quiere proteger?", "Los bienes, y jerarquizarlos"),
           ("¿De qué se quiere proteger?", "Amenazas y vulnerabilidades"),
           ("¿Cómo se quiere proteger?", "Con mecanismos de seguridad")])

T = "2 · PDCA / PTCA (Deming)"
d(T, "Las 4 fases", pdca())
d(T, "Qué se hace en cada fase",
  tabla(["Fase", "En seguridad", "Qué se hace"],
        ("Plan", "Planeación", "Jerarquizar bienes, definir la política y cómo proteger"),
        ("Do", "Protección", "Llevar a cabo el plan"),
        ("Check", "Detección", "Monitorear y reportar"),
        ("Act", "Reacción", "Analizar, decidir y cambiar; vuelve a empezar")),
  p("<b>Ojo:</b> es continuo; no se hace solo para las auditorías."))
repaso(T, [("Las 4 fases en inglés", "Plan, Do, Check, Act"),
           ("Sus nombres en seguridad", "Planeación, Protección, Detección, Reacción"),
           ("¿En qué fase se monitorea?", "Check (Detección)"),
           ("¿Solo se aplica cuando hay auditoría?", "No: es un ciclo continuo")])

T = "3 · Auditorías"
d(T, "Mínimo 2 al año, en 3 niveles",
  escalera([("1.º · Interna", "La propia", "organización"),
            ("2.º · Externa", "Evalúa, no", "certifica (ensayo)"),
            ("3.º · Externa", "Certificadora:", "sí da certificado")], alto=80))
d(T, "Los 3 hallazgos, de leve a grave",
  tabla(["Hallazgo", "Qué significa"],
        ("<b>Oportunidad de mejora</b>", "El proceso funciona; es una sugerencia que la organización decide si aplica"),
        ("<b>Observación</b>", "Algo se hace mal, pero no afecta la viabilidad del proceso"),
        ("<b>No conformidad</b>", "Incumplimiento; exige plan correctivo. Sin resolver puede costar la certificación")),
  truco("Piensa en un sello rojo: <b>NO conforme</b> (no se dice «inconformidad»)."))
repaso(T, [("¿Cuántas auditorías al año como mínimo?", "2"),
           ("¿Qué nivel emite el certificado?", "El 3.º, externo"),
           ("Sugerencia sobre algo que ya funciona", "Oportunidad de mejora"),
           ("Se hace mal, pero el proceso sigue viable", "Observación"),
           ("Incumplimiento que exige plan correctivo", "No conformidad")])

T = "4 · Contexto de la seguridad"
d(T, "Como un robo en tu casa",
  tabla(["Elemento", "En tu casa", "Qué hace"],
        ("Agente amenazante", "Un ladrón", "Provoca la amenaza"),
        ("Amenaza", "Que te roben", "Explota la vulnerabilidad"),
        ("Vulnerabilidad", "Chapa rota", "Ocasiona el riesgo"),
        ("Riesgo", "Quedarte sin tele", "Recae en el bien"),
        ("Bien", "La tele", "Es lo que se protege"),
        ("Propietario", "Tú", "Protege bienes e implementa mecanismos"),
        ("Mecanismo", "Chapa nueva", "Reduce vulnerabilidades y riesgos")))
d(T, "Paso 1: la cadena del ataque", contexto(solo_cadena=True))
d(T, "Paso 2: el diagrama completo (salió en el parcial)", contexto())
d(T, "El diagrama en frases",
  '<div class="chico">', ol("Los <b>agentes</b> provocan <b>amenazas</b> que explotan <b>vulnerabilidades</b> que ocasionan <b>riesgos</b> que recaen en <b>bienes</b>.",
     "Los agentes quieren dañar los bienes.",
     "Las amenazas aumentan los riesgos y dañan los bienes.",
     "Los <b>propietarios</b> protegen bienes y quieren bajar riesgos.",
     "Implementan <b>mecanismos</b> que reducen riesgos y que pueden tener vulnerabilidades.",
     "Los propietarios identifican las vulnerabilidades."),
  p("En clase, además: los mecanismos previenen, disminuyen o detectan vulnerabilidades."), "</div>")
repaso(T, [("Los 7 elementos", "Propietarios, bienes, mecanismos, vulnerabilidades, agentes, amenazas, riesgos"),
           ("La cadena del ataque", "Agentes → amenazas → vulnerabilidades → riesgos → bienes"),
           ("3 cosas que hacen las amenazas", "Explotan vulnerabilidades, aumentan riesgos, dañan bienes"),
           ("¿Quién implementa los mecanismos?", "Los propietarios")])

T = "5 · Conclusiones y principios"
d(T, "Las 4",
  cajas(2, ("100 %", "Nunca hay seguridad al 100 %."),
        ("Inversión", "La seguridad es una inversión, no un gasto."),
        ("Humano", "El eslabón más débil es el ser humano."),
        ("Ciclo", "La seguridad es dinámica: un ciclo continuo.")),
  truco("Cuatro palabras: <b>100 · inversión · humano · ciclo</b>."))
repaso(T, [("Las 4 conclusiones", "No hay 100 %; inversión, no gasto; eslabón débil: ser humano; ciclo continuo")])

T = "6 · Normatividad"
d(T, "Definición",
  p("Conjunto de <b>leyes o reglamentos</b> que rigen <b>conductas y procedimientos</b> según los criterios y lineamientos de una <b>organización</b>.", "grande"),
  truco("10 normas en 3 grupos: <b>4 criterios de evaluación</b> · <b>3 británica e ISO</b> · <b>3 de otros usos</b>."))
d(T, "Grupo 1: criterios de evaluación",
  tabla(["Norma", "De dónde", "Dato para reconocerla"],
        ("<b>TCSEC</b>", "EE. UU., 1983", "Libro Naranja; divisiones D, C, B, A"),
        ("<b>ITSEC</b>", "Europa, 1990–91", "Funcionalidad f1–f10; garantía E0–E6"),
        ("<b>CTCPEC</b>", "Canadá, 1988", "La C es de Canadá; niveles T0 a T7 (en un reporte de clase: hasta T-6)"),
        ("<b>Criterios Comunes</b> (CCITSE, ISO/IEC 15408)", "Internacional", "Unifica; EAL1–EAL7; TOE, PP y ST")))
d(T, "Grupo 2: de la británica a la ISO",
  escalera([("BS 7799", "Británica, 1995", "dos partes"),
            ("ISO/IEC 17799", "Internacional: 10", "dominios, luego 11"),
            ("ISO/IEC 27000", "27001: qué hacer", "27002: cómo")], alto=80),
  p("27001: requisitos del SGSI. 27002: buenas prácticas. 17799 pasó de 10 dominios (2000) a 11 (2005)."))
d(T, "Grupo 3: otros usos",
  cajas(3, ("HIPAA", "EE. UU., 1996.<br>Datos médicos."),
        ("NIST", "Instituto de estándares y tecnología de EE. UU."),
        ("COBIT", "Marco transversal; sirve para matrices de riesgo.")))
repaso(T, [("¿Cuál es el Libro Naranja?", "TCSEC"),
           ("¿Cuál usa EAL1–EAL7?", "Criterios Comunes (ISO/IEC 15408)"),
           ("¿27001 o 27002 dice cómo hacerlo?", "27002 (27001 dice qué hacer)"),
           ("¿Cuál protege datos médicos?", "HIPAA"),
           ("¿Europa y Canadá?", "ITSEC y CTCPEC")])

T = "7 · Esquema de seguridad"
d(T, "Del entorno a la implementación",
  escalera([("Entorno",), ("Hipótesis,", "amenazas, riesgos", "y políticas"), ("Objetivos",),
            ("Requeri-", "mientos"), ("Implemen-", "tación")], alto=80),
  ul("<b>Entorno:</b> sistemas físicos y lógicos, hardware, software, tipos de usuario.",
     "<b>Objetivos:</b> se redactan con verbo.",
     "<b>Requerimientos:</b> funcionales y de garantía, del objeto y del entorno; del catálogo de Criterios Comunes."))
repaso(T, [("Orden del esquema", "Entorno → análisis y políticas → objetivos → requerimientos → implementación"),
           ("Dos clases de requerimientos", "Funcionales y de garantía"),
           ("¿De qué catálogo se toman?", "Criterios Comunes, ISO 15408")])

T = "8 · Perfiles de protección"
d(T, "Las 11 partes, en 4 bloques",
  cajas(2, ("Describir (1–3)", "Introducción · Descripción del objeto (TOE) · Entorno de seguridad"),
        ("Analizar (4–6)", "Hipótesis · Amenazas · Políticas de la organización"),
        ("Decidir (7–9)", "Objetivos · Requerimientos · Justificación"),
        ("Construir (10–11)", "Definición de la arquitectura · Implementación")),
  truco("<b>Describir → analizar → decidir → construir</b>: 3, 3, 3 y 2. Los bloques son una ayuda de memoria."),
  )
d(T, "Detalles de algunas partes",
  ul("<b>Introducción:</b> resumen ejecutivo, explicación del problema y síntesis de información.",
     "<b>Arquitectura:</b> se eligen mecanismos y herramientas.",
     "<b>Implementación:</b> la instalación."))
repaso(T, [("Partes 1 a 3", "Introducción, descripción del TOE, entorno"),
           ("Partes 4 a 6", "Hipótesis, amenazas, políticas"),
           ("Partes 7 a 9", "Objetivos, requerimientos, justificación"),
           ("Partes 10 y 11", "Arquitectura e implementación")])

T = "9 · Servicios de seguridad"
d(T, "Los 6: contestan cómo proteger el bien",
  cajas(3, ("Confidencialidad", "En secreto, solo para autorizados."),
        ("Integridad", "No se modifica sin autorización."),
        ("Disponibilidad", "Se accede cuando se necesita."),
        ("Autenticación", "Que es quien dice ser."),
        ("Control de acceso", "Solo pasa lo permitido."),
        ("No repudio", "No se puede negar lo hecho.")),
  truco("Primera fila: la tríada <b>C-I-D</b>. Segunda: <b>2 A + No repudio</b> (autenticación, acceso)."))
d(T, "Detalles que preguntan",
  ul("Buscan <b>evitar ataques</b> y usan uno o más mecanismos.",
     "<b>Autenticación:</b> algo que se sabe, que se tiene o que se es.",
     "<b>Control de acceso</b> requiere autenticar antes.",
     "<b>OSI 7498</b> considera 5 (da por hecha la disponibilidad); los estándares de seguridad, 6."))
repaso(T, [("Los 6 servicios", "Confidencialidad, integridad, disponibilidad, autenticación, control de acceso, no repudio"),
           ("3 formas de autenticar", "Algo que se sabe, se tiene o se es"),
           ("¿Cuál no cuenta OSI 7498?", "Disponibilidad")])

T = "10 · Amenazas"
d(T, "Definición y 5 orígenes",
  p("Actividad, evento, circunstancia o fenómeno que <b>intenta provocar algún daño</b>."),
  p("¿Qué malo puede pasar?", "grande"),
  cajas(3, ("Factor humano", ""), ("Hardware", ""), ("Red", ""), ("Software", ""), ("Desastres naturales", "")))
d(T, "3 clasificaciones",
  tabla(["Por…", "Tipos"],
        ("<b>el flujo del bien</b>", "Intercepción (confidencialidad) · interrupción o destrucción (disponibilidad) · modificación (integridad) · suplantación o falsificación"),
        ("<b>el objetivo</b>", "Intencionadas (85–95 %) · no intencionadas"),
        ("<b>el lugar</b>", "Internas (85–95 %) · externas")),
  truco("El 85–95 % es de las <b>intencionadas</b> y de las <b>internas</b>."))
repaso(T, [("Los 5 orígenes", "Humano, hardware, red, software, desastres naturales"),
           ("Las 3 clasificaciones", "Por flujo, por objetivo y por lugar"),
           ("La intercepción afecta a…", "Confidencialidad"),
           ("La modificación afecta a…", "Integridad")])

T = "11 · Riesgo"
d(T, "Definición y fórmula",
  p("Daño potencial que puede surgir por un proceso presente o futuro; posibilidad de que un peligro se materialice."),
  p("Riesgo = Ocurrencia × Consecuencia", "grande"))
repaso(T, [("¿Qué es el riesgo?", "Daño potencial; posibilidad de que un peligro se materialice"),
           ("Fórmula", "Ocurrencia × Consecuencia")])

T = "12 · Vulnerabilidad"
d(T, "Definición",
  p("<b>Debilidad</b> en procedimientos de seguridad, diseño, implementación o control interno que <b>podría ser explotada</b> (accidental o intencionalmente) y resulta en una <b>brecha</b> o violación de la política de seguridad."),
  p("El punto débil: el «talón de Aquiles».", "grande"),
  p("Hay riesgo cuando una amenaza tiene una vulnerabilidad correspondiente."))
d(T, "5 reglas",
  ol("Las amenazas <b>no</b> son vulnerabilidades.", "Las amenazas explotan vulnerabilidades.",
     "Una amenaza puede explotar una o varias vulnerabilidades.",
     "Una vulnerabilidad puede ser explotada por una o varias amenazas.",
     "Las vulnerabilidades son <b>omisiones</b>: algo que falta o no se tomó en cuenta."))
repaso(T, [("Definición en corto", "Debilidad que podría ser explotada y causar una brecha"),
           ("¿Es lo mismo que una amenaza?", "No: la amenaza la explota"),
           ("¿Por qué son omisiones?", "Es algo que falta o no se tomó en cuenta")])

T = "13 · Tipos de vulnerabilidad"
d(T, "Los 6 tipos",
  cajas(3, ("Humana", ""), ("Red", ""), ("Natural", ""), ("Hardware", ""), ("Software", ""), ("Física", "")),
  truco("Son los <b>5 orígenes de las amenazas + física</b>."))
d(T, "4 preguntas para identificarlas",
  ol("¿Qué hizo o hace falta?", "¿Qué no se ha hecho, implementado o considerado?",
     "¿Qué es lo que no se tiene?", "¿Qué es lo que se omitió?"))
repaso(T, [("Los 6 tipos", "Humana, red, natural, hardware, software, física"),
           ("Idea común de las 4 preguntas", "Buscar lo que falta o se omitió")])

T = "14 · Análisis de vulnerabilidades"
d(T, "Los 5 tipos",
  tabla(["Tipo", "Qué hace"],
        ("<b>Estático</b>", "Examina sin ejecutar"),
        ("<b>Dinámico</b>", "Observa durante la ejecución"),
        ("<b>Composición (SCA)</b>", "Identifica componentes y sus vulnerabilidades conocidas"),
        ("<b>Basado en red</b>", "Examina hosts, puertos, servicios y versiones"),
        ("<b>Revisión de configuración</b>", "Busca parámetros inseguros frente a un estándar")),
  p("Niveles de confianza: <b>alto, medio y bajo</b>. Se asignan a hardware, software, procesos y personas."))
repaso(T, [("Los 5 tipos", "Estático, dinámico, SCA, red, configuración"),
           ("¿Cuál no ejecuta el sistema?", "Estático"),
           ("¿Cuál revisa puertos y servicios?", "Basado en red"),
           ("Niveles de confianza", "Alto, medio, bajo")])

T = "15 · Escaneo"
d(T, "Escaneo de vulnerabilidades",
  ul("Proceso <b>automatizado o semiautomatizado</b> para identificar vulnerabilidades y condiciones inseguras.",
     "Sobre hosts, redes, sistemas operativos, servicios, aplicaciones o configuraciones.",
     "Dos tipos: <b>autenticado</b> y <b>no autenticado</b>.",
     "Puede dar <b>falsos positivos y negativos</b>: se validan."))
d(T, "DAST, SAST y SCA",
  cajas(3, ("DAST (dinámico)", "Analiza aplicaciones <u>en ejecución</u>."),
        ("SAST (estático)", "Analiza el <u>código fuente</u>."),
        ("SCA (composición)", "Analiza <u>bibliotecas y dependencias</u>.")),
  truco("La primera letra lo dice: <b>D</b>inámico, <b>S</b>tatic (estático), <b>C</b> de composición en S<b>C</b>A."))
repaso(T, [("Los 2 tipos de escaneo", "Autenticado y no autenticado"),
           ("¿Por qué validar resultados?", "Hay falsos positivos y negativos"),
           ("¿Cuál analiza el código fuente?", "SAST"),
           ("¿Cuál analiza dependencias?", "SCA")])

T = "16 · CVE, NVD y CVSS"
d(T, "Quién hace qué",
  cajas(3, ("CVE", "<u>Identifica y cataloga</u> vulnerabilidades públicas.<br>Formato: CVE-AAAA-NNNN."),
        ("NVD", "Base de datos del <u>NIST</u>: agrega información y evaluación."),
        ("CVSS", "<u>Puntúa la severidad</u>: de 0.0 a 10.0, con un vector.")),
  p("<b>Ojo:</b> severidad no es lo mismo que riesgo; depende del entorno de cada organización."))
d(T, "Escalas de CVSS", cvss(), p("El 0.0 no entra en las categorías: no hay vulnerabilidad."))
repaso(T, [("¿Qué hace CVE y qué hace CVSS?", "CVE identifica; CVSS puntúa la severidad"),
           ("¿De quién es la NVD?", "Del NIST"),
           ("Niveles de v2", "Bajo, mediano, alto"),
           ("Niveles de v3 y v4", "Bajo, mediano, alto, crítico"),
           ("Rango de crítico", "9.0 a 10.0")])


def cols(x, clase="col2"):
    return f'<div class="{clase}">{x}</div>'


def escenario(pasos, alto=70):
    return escalera(pasos, alto=alto)


def controles():
    s = flecha(210, 250, 328, 250, "explota")
    s += flecha(530, 250, 658, 250, grosor=4)
    s += flecha(860, 250, 968, 250, "causa")
    s += flecha(760, 112, 760, 208, "baja la probabilidad", 760, 160)
    s += flecha(430, 388, 430, 292, "protege", 430, 340)
    s += flecha(760, 388, 760, 292, "descubre", 760, 340)
    s += flecha(658, 440, 534, 440, "activa")
    s += flecha(1070, 388, 1070, 292, "disminuye", 1070, 340)
    for x, t in [(10, "Amenaza"), (330, "Vulnerabilidad"), (660, "Ataque"), (970, "Impacto")]:
        s += caja_svg(x, 215, 200, 72, t, tam=23)
    s += caja_svg(630, 20, 260, 90, "Disuasivo", "convence de no hacerlo")
    s += caja_svg(330, 392, 200, 96, "Preventivo", "y reduce impacto")
    s += caja_svg(660, 392, 200, 96, "Detector")
    s += caja_svg(970, 392, 200, 96, "Correctivo", "ya ocurrido")
    return svg(1180, 500, s)


def matriz():
    filas = [("5 Muy probable", 5), ("4 Probable", 4), ("3 Posible", 3), ("2 No es posible", 2), ("1 Improbable", 1)]
    s = ('<table class="matriz"><tr><th>Probabilidad \\ Impacto</th><th>1 Insignificante</th><th>2 Menor</th>'
         '<th>3 Moderado</th><th>4 Importante</th><th>5 Catastrófico</th></tr>')
    for nombre, prob in filas:
        s += f"<tr><th>{nombre}</th>"
        for imp in range(1, 6):
            v = prob * imp
            color = "#b9e4b0" if v <= 5 else "#ffe96b" if v <= 12 else "#ff9a90"
            s += f'<td style="background:{color}">{v}</td>'
        s += "</tr>"
    return s + "</table>"


parte("Parte 2 · Ataques a planes de contingencia", "Secciones 17 a 39 (segundo parcial)")

T = "17 · Ataque"
d(T, "De la amenaza al ataque",
  escalera([("Amenaza", "intenta dañar:", "puede pasar"), ("Ataque", "ya sucedió o", "está sucediendo")], alto=80),
  ul("<b>Ataque:</b> la culminación de una amenaza; generó o genera daño o pérdida.",
     "Ataques lógicos = ciberataques. Lógico ↔ físico.",
     "Nunca minimizarlo (hace que se repita). Recuperarse cuesta más que prevenir."))
repaso(T, [("¿Qué es un ataque?", "La culminación de una amenaza: daño que ya ocurrió o está ocurriendo"),
           ("¿Qué cuesta más?", "Recuperarse")])

T = "18 · Clasificación de los ataques"
d(T, "4 criterios",
  tabla(["Criterio", "Tipos"],
        ("a) Objetivo o intención", "Intencionado · no intencionado"),
        ("b) Lugar", "Internos · externos"),
        ("c) Lo evidentes que son", "Pasivos (observación, lectura, escucha) · activos"),
        ("d) Flujo del bien", "Modificación · interrupción · intercepción · suplantación o falsificación")))
d(T, "d) Por el flujo del bien",
  tabla(["Ataque", "Qué pasa", "Afecta"],
        ("<b>Intercepción</b>", "Alguien no autorizado observa, lee o escucha el bien en su traslado", "Confidencialidad"),
        ("<b>Interrupción</b>", "El bien deja de estar disponible o no llega", "Disponibilidad"),
        ("<b>Modificación</b>", "Un tercero lo altera en tránsito y lo entrega modificado", "Integridad"),
        ("<b>Suplantación</b>", "Alguien se hace pasar por el emisor legítimo", "—")))
repaso(T, [("Los 4 criterios", "Intención, lugar, evidencia, flujo del bien"),
           ("Un ataque de solo escucha es…", "Pasivo"),
           ("La interrupción afecta a…", "Disponibilidad")])

T = "19 · Etapas de un ataque"
d(T, "Intencionado: 3 etapas",
  escalera([("Preparación", "ANTES"), ("Activación", "DURANTE"), ("Ejecución", "DESPUÉS")], alto=70),
  ul("<b>Preparación:</b> objetivos, personas, hora y lugar, planes alternativos, dinero y otros recursos, qué se gana o pierde.",
     "<b>Activación:</b> actividades que disparan el ataque y causan pérdida.",
     "<b>Ejecución:</b> se observan los resultados."))
d(T, "No intencionado: solo 2", escalera([("Activación",), ("Ejecución",)], alto=70),
  p("No hay preparación, porque no se planeó."))
repaso(T, [("Las 3 etapas", "Preparación, activación, ejecución"),
           ("¿En cuál se observan los resultados?", "Ejecución (después)"),
           ("¿Cuál falta si no es intencionado?", "Preparación")])

T = "20 · Atacantes"
d(T, "Quién ataca",
  p("<b>Atacante o perpetrador:</b> entidad maliciosa o sujeto que causa o ha causado algún daño."),
  p("También: ciberdelincuente, tercera entidad maliciosa, atacante informático, agente atacante, delincuente informático."),
  cajas(2, ("Internos (insiders)", "Desde dentro de la organización."), ("Externos (outsiders)", "Desde fuera.")))
d(T, "Sujeto contra acción",
  tabla(["Atacante (sujeto)", "Ataque (acción)"], ("Spammer", "Spam"), ("Spoofer", "Spoofing"),
        ("Ingeniero social", "Ingeniería social"), ("Phisher", "Phishing"), ("Hacker", "Hacking"),
        ("Cracker", "—"), ("Hacktivista", "Hacktivismo")))
repaso(T, [("Los 2 tipos de atacante", "Internos y externos"),
           ("¿Phisher es el sujeto o la acción?", "El sujeto; la acción es phishing")])

T = "21 · Técnicas de intrusión"
d(T, "5 grupos y cómo se mitigan",
  p("Métodos para acceder, modificar o dañar sistemas sin autorización."),
  cols(tabla(["Grupo", "Técnicas", "Mitigación"],
        ("<b>Redes</b>", "Escaneo de puertos, Man-in-the-Middle, sniffing, DoS/DDoS", "Firewalls, IDS/IPS, segmentación"),
        ("<b>Software y sistemas</b>", "Exploits, desbordamiento de búfer, inyección SQL", "Parches, sandboxing"),
        ("<b>Ingeniería social</b>", "Phishing, spear phishing, pretexting", "Capacitación, MFA"),
        ("<b>Malware</b>", "Troyanos, ransomware, spyware, rootkits", "Antimalware, lista blanca, control de USB"),
        ("<b>Físicos</b>", "Robo de equipos, keyloggers y hardware malicioso", "Acceso físico, cifrado, bloqueo de sesión")), "compacta"))
repaso(T, [("Los 5 grupos", "Redes, software, ingeniería social, malware, físicos"),
           ("Inyección SQL es de…", "Software y sistemas"),
           ("Mitigación de la ingeniería social", "Capacitación y MFA")])

T = "22 · Mecanismo de seguridad"
d(T, "Definición",
  p("Técnica, recomendación, actividad, consideración, objeto, animal o persona que implementa uno o varios <b>servicios</b> de seguridad."),
  p("También: herramienta o control. Contesta <b>¿cómo lo voy a proteger?</b>", "grande"))
d(T, "Relación entre servicios y mecanismos",
  cajas(2, ("1 a 1", "Un servicio, un mecanismo."), ("1 a N", "Un servicio, varios mecanismos."),
        ("N a 1", "Varios servicios, un mecanismo."), ("N a M", "Varios servicios, varios mecanismos.")),
  p("No hay un solo mecanismo que dé <b>todos</b> los servicios."))
repaso(T, [("¿Qué pregunta contesta un mecanismo?", "¿Cómo lo voy a proteger?"),
           ("¿Existe uno que dé todos los servicios?", "No"),
           ("Las relaciones posibles", "1:1, 1:N, N:1, N:M")])

T = "23 · Clasificación de los mecanismos"
d(T, "4 clasificaciones",
  tabla(["Por…", "Tipos"],
        ("el <b>servicio</b>", "Confidencialidad, integridad, disponibilidad, no repudio, autenticación, control de acceso"),
        ("su <b>importancia</b>", "Requeridos (necesarios) · discrecionales (complementarios)"),
        ("su <b>cobertura</b>", "Generales · específicos (modelo OSI)"),
        ("su <b>acción</b>", "Preventivos · correctivos · detectores · disuasivos")),
  truco("<b>Servicio, importancia, cobertura, acción</b>."))
repaso(T, [("Las 4 clasificaciones", "Servicio, importancia, cobertura, acción"),
           ("Tipos por acción", "Preventivos, correctivos, detectores, disuasivos"),
           ("Tipos por importancia", "Requeridos y discrecionales")])

T = "24 · Cómo actúa cada control"
d(T, "Dónde pega cada uno", controles())
d(T, "En palabras",
  tabla(["Control", "Qué hace"],
        ("<b>Disuasivo</b>", "Convence de no hacerlo: reduce la <u>probabilidad</u> («si tomas, no manejes»)"),
        ("<b>Preventivo</b>", "Protege la vulnerabilidad y reduce el impacto; puede evitarlo"),
        ("<b>Detector</b>", "Descubre el ataque y dispara el preventivo"),
        ("<b>Correctivo</b>", "Disminuye el <u>impacto</u>, ya ocurrido")),
  truco("No los cruces: disuasivo → probabilidad; correctivo → impacto."))
repaso(T, [("¿Cuál reduce la probabilidad?", "Disuasivo"), ("¿Cuál actúa sobre el impacto ya ocurrido?", "Correctivo"),
           ("¿Qué hace el detector?", "Descubre el ataque y dispara el preventivo")])

T = "25 · Políticas de seguridad"
d(T, "Definiciones",
  ul("<b>Política de seguridad:</b> leyes, reglas y prácticas que regulan cómo dirigir, proteger y distribuir recursos para cumplir objetivos de seguridad.",
     "<b>Políticas:</b> reglas y procedimientos sobre cómo prevenir, proteger y manejar riesgos.",
     "<b>PSI / PSC:</b> declaración general de principios, acuerdos, reglas y recomendaciones para proteger un recurso informático."))
d(T, "9 características", cols(ul("Vigencia permanente, se actualiza", "Referencia para otros esquemas",
  "Enfocadas a cada institución", "Estructura bien definida", "Documento oficial", "Claras, exactas, precisas y concisas",
  "Dicen lo aceptable y lo no aceptable", "Accesibles a toda la comunidad", "Aprobadas por la alta dirección, para todo el personal")))
repaso(T, [("¿Quién las aprueba?", "La alta dirección"), ("¿A quién aplican?", "A todas las personas que laboran"),
           ("¿Caducan?", "Son de vigencia permanente y se actualizan")])

T = "26 · Actualización"
d(T, "Cuándo se actualizan: con cambios significativos",
  cajas(3, ("Giro", "Cambio de giro."), ("Tecnología", "Adopción de nueva."), ("Fusión", "De áreas."),
        ("Separación", "De áreas."), ("Puestos", "Cambios de puestos."), ("Actividades", "Cambios en ellas.")))
repaso(T, [("¿Cuándo se actualizan?", "Cuando hay cambios significativos"),
           ("Tres ejemplos", "Giro, tecnología, fusión o separación de áreas, puestos, actividades")])

T = "27 · Objetivos y ventajas"
d(T, "8 objetivos", cols(ol("Definir controles", "Estandarizar la seguridad humana y tecnológica",
  "Responsabilidades, sanciones o premios", "Aclarar qué se protege y por qué", "Indicar qué se permite y qué se deniega",
  "Bases para resolver conflictos", "Prevenir pérdida de información y bienes", "Uso adecuado y eficiente de los bienes")))
d(T, "6 ventajas", ul("Regular la adquisición de bienes", "Manejo de la excusa llamada ignorancia",
  "Manejo adecuado durante una auditoría", "Saber qué hacer ante eventualidades", "Saber qué hacer y qué no",
  "Las autoridades saben cómo reaccionar"))
repaso(T, [("3 objetivos", "Definir controles, aclarar qué se protege, indicar qué se permite y deniega"),
           ("3 ventajas", "Contra la excusa de ignorancia, útiles en auditoría, saber qué hacer ante eventualidades")])

T = "28 · Principios"
d(T, "Los 7 principios que deben reflejar",
  cajas(3, ("Autorización", ""), ("Mínimo privilegio", ""), ("Separación de funciones", ""), ("Auditoría", ""),
        ("Redundancia", ""), ("Reducción del riesgo", ""), ("Responsabilidad individual", "")),
  p("<b>Ojo:</b> son 7 (el audio hablaba de 6 y omitía Auditoría)."))
repaso(T, [("Los 7 principios", "Autorización, mínimo privilegio, separación de funciones, auditoría, redundancia, reducción del riesgo, responsabilidad individual")])

T = "29 · Redacción"
d(T, "Primero se elige una filosofía",
  cajas(2, ("Prohibitiva o restrictiva", "«Todo está <u>prohibido</u> excepto lo que expresamente se permite»."),
        ("Permisiva", "«Todo está <u>permitido</u> excepto lo que expresamente se prohíbe».")))
d(T, "Reglas de redacción", cols(ul("Reflejar los principios", "Indicar fecha de entrada en vigor", "Evitar verbos en futuro",
  "Evitar el «NO»: redactar en positivo", "Cada regla tiene un dueño", "Actualización",
  "Sin ambigüedades y con términos conocidos", "Concentrarse en la capacitación")))
repaso(T, [("Las 2 filosofías", "Prohibitiva (todo prohibido salvo…) y permisiva (todo permitido salvo…)"),
           ("¿Qué tiempo verbal se evita?", "El futuro"), ("¿Y qué palabra?", "«NO»")])

T = "30 · Grupo de trabajo"
d(T, "6 perfiles diseñan las políticas",
  cajas(3, ("Persona con autoridad", ""), ("Representante jurídico", ""), ("Editor / redactor", ""),
        ("Psicólogos", ""), ("Administradores de sistemas", ""), ("Usuario típico", "")))
repaso(T, [("Los 6 integrantes", "Autoridad, jurídico, redactor, psicólogos, administradores, usuario típico")])

T = "31 · Rubros"
d(T, "Cómo se organiza el contenido",
  ul("Dividir en <b>rubros</b> y agrupar las políticas de cada uno.",
     "Considerar reglas según la <b>jerarquía de puestos</b>."))

T = "32 · Metodología"
d(T, "9 pasos para desarrollarlas",
  escalera([("1 Objetivos",), ("2 Preparación",), ("3 Redacción",), ("4 Edición",), ("5 Aprobación", "por comisión")], alto=60),
  escalera([("6 Difusión",), ("7 Revisión",), ("8 Aplicación",), ("9 Actualización",)], alto=60),
  p("<b>Ojo:</b> el orden final es revisión → aplicación → actualización."))
d(T, "8 partes del contenido", cols(ul("Ámbito de aplicación", "Análisis de riesgo", "Enunciados de políticas", "Sanciones",
  "Usos éticos de los recursos", "Procedimientos para incidentes", "Glosario de términos", "Anexos")))
repaso(T, [("Rubros de las políticas (31)", "Se agrupan por rubro y según jerarquía de puestos"),
           ("Los 9 pasos", "Objetivos, preparación, redacción, edición, aprobación, difusión, revisión, aplicación, actualización"),
           ("¿Quién aprueba?", "Una comisión")])

T = "33 · Modelos de seguridad"
d(T, "Dos clases",
  cajas(2, ("Concreto", "Usa <u>nombres puntuales</u>."), ("Abstracto", "Habla de sujetos, actividades, permisos, restricciones…")))

T = "34 · Control de acceso"
d(T, "4 modelos",
  tabla(["Modelo", "Idea", "Ejemplo de clase"],
        ("<b>Matriz de acceso</b>", "Sujetos, derechos u obligaciones, objetos", "—"),
        ("<b>HRU</b> (Harrison, Ruzzo, Ullman)", "La matriz, con condiciones", "—"),
        ("<b>Take-Grant</b>", "Take: el de arriba toma del de abajo. Grant: el de arriba delega", "La jefatura asienta calificaciones; el jefe pide a la secretaria un correo"),
        ("<b>Bell-LaPadula</b>", "Multinivel, de confidencialidad", "Un nivel inferior no ve lo del superior")))
repaso(T, [("Concreto o abstracto: ¿cuál usa nombres?", "Concreto"), ("Los 4 modelos", "Matriz, HRU, Take-Grant, Bell-LaPadula"),
           ("¿Cuál es la matriz con condiciones?", "HRU"), ("¿Cuál es multinivel?", "Bell-LaPadula")])

T = "35 · Flujo y entropía"
d(T, "Modelo de flujo de información",
  p("Se basa en la <b>teoría de la información</b>."), p("Entropía = grado de incertidumbre", "grande"))

T = "36 · Integridad"
d(T, "2 modelos",
  cajas(2, ("Biba", "Sujeto → activo; se necesita el <u>mismo nivel</u> para manipular."),
        ("Clark-Wilson", "<u>Integridad y confidencialidad</u> al manejar bienes.")))
repaso(T, [("¿Qué es la entropía?", "Grado de incertidumbre"), ("Los 2 modelos de integridad", "Biba y Clark-Wilson"),
           ("¿Cuál pide el mismo nivel?", "Biba")])

T = "37 · Plan de contingencia"
d(T, "Qué es",
  p("Pasos a seguir, <b>luego de un desastre</b>, para recuperar, aunque sea en parte, la capacidad funcional de la organización."),
  p("Otros nombres: protocolos de emergencia, de eventualidades o de recuperación; recuperación de desastres."))
d(T, "4 fases",
  escalera([("Evaluación",), ("Planeación",), ("Ejecución",), ("Pruebas de", "viabilidad")], alto=70),
  p("2 tipos de procedimientos: <b>preventivos</b> y <b>correctivos</b> (planificados y no planificados)."))
repaso(T, [("¿Para qué sirve?", "Recuperar la capacidad funcional tras un desastre"),
           ("Las 4 fases", "Evaluación, planeación, ejecución, pruebas de viabilidad"),
           ("Los 2 procedimientos", "Preventivos y correctivos")])

T = "38 · Ventajas y desventajas"
d(T, "Del plan de contingencia",
  cajas(2, ("Ventajas", "Quita el caos<br>Fomenta la cultura de reporte<br>Da resiliencia"),
        ("Desventajas", "Menos flexibilidad<br>Cuesta tiempo y recursos<br>Sesgo de experiencia<br>Falsa sensación de seguridad<br>Desactualización<br>Responsabilidades mal asignadas")))
repaso(T, [("3 ventajas", "Quita el caos, cultura de reporte, resiliencia"),
           ("3 desventajas", "Cuesta recursos, falsa seguridad, desactualización")])

T = "39 · DRP"
d(T, "Disaster Recovery Plan: 3 subplanes",
  escalera([("Respaldo", "ANTES"), ("Emergencia", "DURANTE o", "justo después"), ("Recuperación", "DESPUÉS, ya", "controlada")], alto=80),
  tabla(["Subplan", "Finalidad"], ("Respaldo", "Evitar que la amenaza se materialice"),
        ("Emergencia", "Minimizar los efectos adversos"), ("Recuperación", "Restaurar todo como estaba")))
repaso(T, [("Los 3 subplanes", "Respaldo, emergencia, recuperación"), ("¿Cuál minimiza efectos?", "Emergencia"),
           ("¿Cuál restaura?", "Recuperación")])

parte("Parte 3 · Riesgos, auditoría y ética", "Secciones 40 a 53 (de tus apuntes, Clases 19 a 21)")

T = "40 · Análisis de riesgos"
d(T, "Las 3 preguntas, en orden",
  escalera([("¿Qué quiero", "proteger?"), ("¿De qué?",), ("¿Cómo?",)], alto=70),
  p("12 términos: activo, riesgo, aceptación, análisis, manejo, evaluación, impacto, pérdida esperada, vulnerabilidad, amenaza, riesgo residual, control."))
d(T, "Definiciones que hay que distinguir",
  cols(tabla(["Término", "Qué es"],
        ("<b>Análisis</b>", "Usar información para identificar fuentes y estimar frecuencia y magnitud"),
        ("<b>Manejo</b>", "Identificar, controlar y minimizar o eliminar riesgos a un costo aceptable"),
        ("<b>Evaluación</b>", "Comparar los resultados del análisis con criterios"),
        ("<b>Impacto</b>", "Pérdida por la actividad de una amenaza"),
        ("<b>Pérdida esperada</b>", "Impacto anticipado y negativo a los activos"),
        ("<b>Riesgo residual</b>", "El que queda después de todas las medidas necesarias")), "compacta"))
d(T, "Ejemplo de clasificación (Tabla 1.1)",
  tabla(["Incidencias por año", "Clasificación"], ("0", "Ninguna"), ("1–3", "Baja"), ("4–7", "Media"),
        ("8–14", "Alta"), ("15–19", "Crítica"), ("20–30", "Extrema")),
  p("Usa estos rangos; el texto del audio menciona otros."))
repaso(T, [("Riesgo que queda tras las medidas", "Residual"), ("¿Quién compara con criterios?", "La evaluación"),
           ("10 incidencias al año es…", "Alta")])

T = "41 · Recopilar información"
d(T, "Cómo se recopila",
  ul("<b>Apoyo de la alta dirección:</b> avisa al personal qué habrá y qué disposición debe tener.",
     "<b>Tiempo</b>, para que la información sea veraz.",
     "<b>Técnicas:</b> entrevistas, cuestionarios, checklist.",
     "Siempre debe quedar <b>evidencia</b>."))
repaso(T, [("Las 3 técnicas", "Entrevistas, cuestionarios, checklist"), ("¿Qué apoyo se necesita?", "El de la alta dirección")])

T = "42 · Métodos"
d(T, "Cuantitativo y cualitativo",
  cajas(2, ("Cuantitativo", "Números, fórmulas, costo ($).<br>ALE o EAC = <u>frecuencia × valor del activo</u> (o clasificación del daño)."),
        ("Cualitativo", "Cualidades: colores, figuras, palabras.")),
  p("Ambos usan amenazas, vulnerabilidades y controles."))
d(T, "Semáforo de continuidad",
  tabla(["Continuidad de actividades", "Color", "Nivel"], ("No hay evento", "Verde", "Nada"),
        ("Eventualidades en 1 o 2 áreas", "Amarillo", "Medio"), ("Eventualidades en más de 3", "Rojo", "Mucho")))
d(T, "Figura 1: cómo se relacionan",
  escalera([("Amenazas",), ("Vulnera-", "bilidad"), ("Controles", "se interponen"), ("Activo",), ("Impacto",)], alto=70),
  p("Impacto: destrucción, denegación de servicios, revelación o modificación."))
repaso(T, [("Fórmula de ALE", "Frecuencia × valor del activo"), ("¿Cuál usa colores y palabras?", "Cualitativo"),
           ("4 impactos", "Destrucción, denegación, revelación, modificación")])

T = "43 · Pasos del análisis"
d(T, "8 pasos, según las 3 preguntas",
  tabla(["Pregunta", "Pasos"], ("<b>¿Qué?</b>", "1 Identificar y evaluar activos"),
        ("<b>¿De qué?</b>", "2 Amenazas · 3 Vulnerabilidades · 4 Impacto"),
        ("<b>¿Cómo?</b>", "5 Controles en el lugar · 6 Riesgos residuales (conclusiones) · 7 Controles adicionales (recomendaciones)"),
        ("<b>Cierre</b>", "8 Informe del análisis")),
  p("Debe indicar: nivel actual de riesgo, consecuencias probables y qué hacer si el residual es muy alto."))
repaso(T, [("Paso 1", "Identificar y evaluar activos"), ("Pasos 2 a 4", "Amenazas, vulnerabilidades, impacto"),
           ("Pasos 5 a 8", "Controles actuales, residuales, controles adicionales, informe")])

T = "44 · Periodicidad"
d(T, "¿Cada cuánto?",
  p("Cada que haya <b>cambios significativos</b>.", "grande"), p("Algunos departamentos usan matriz FODA."))
T = "45 · Costos"
d(T, "La desigualdad",
  p("Ca &gt; Cr &gt; Cs", "grande"),
  tabla(["Sigla", "Costo de…"], ("<b>Ca</b>", "los medios para atacar"), ("<b>Cr</b>", "el sistema o los recursos"),
        ("<b>Cs</b>", "las medidas de seguridad")),
  truco("Atacar debe costar más que lo atacado, y protegerlo menos de lo que vale."))
repaso(T, [("¿Cada cuánto se analiza?", "Cuando hay cambios significativos"), ("La desigualdad", "Ca > Cr > Cs"),
           ("¿Qué es Cs?", "Costo de las medidas de seguridad")])

T = "46 · Elementos críticos"
d(T, "3 definiciones",
  ul("<b>Gestión de riesgos:</b> enfoque estructurado para manejar amenazas y vulnerabilidades: identificar, analizar, evaluar y definir tratamiento.",
     "<b>Proceso crítico:</b> actividad que no se puede dejar de hacer ni en una emergencia mayor.",
     "<b>Escenario de riesgo:</b> descripción del entorno con lo que puede suceder; se decide qué cambiar."))
repaso(T, [("¿Qué es un proceso crítico?", "Lo que no se puede dejar de hacer en ninguna emergencia")])

T = "47 · Técnicas"
d(T, "5 técnicas de gestión de riesgos",
  tabla(["Técnica", "Clave"], ("<b>What if</b>", "«¿Qué pasaría si…?»"),
        ("<b>APR</b> (análisis preliminar)", "Cuando el proyecto apenas comienza; queda en documento"),
        ("<b>Cinco porqués</b>", "Problema, 5 preguntas y sus respuestas"),
        ("<b>FMEA</b> (modos de fallo)", "Eliminar fallas antes de que ocurran: frecuencia, gravedad, detección"),
        ("<b>Checklist</b>", "Medidas con casilla hecho / no hecho")))
repaso(T, [("Las 5 técnicas", "What if, APR, cinco porqués, FMEA, checklist"), ("¿Cuál va al inicio del proyecto?", "APR"),
           ("FMEA puntúa…", "Frecuencia, gravedad y detección")])

T = "48 · Matriz de riesgos"
d(T, "Nivel de riesgo = Probabilidad × Impacto", matriz())
d(T, "Los 3 niveles",
  tabla(["Nivel", "Rango", "Significa"], ("Bajo (verde)", "1–5", "Probablemente no suceda; sin consecuencias negativas"),
        ("Medio (amarillo)", "6–12", "Molestia, contratiempos"), ("Alto (rojo)", "15–25", "Consecuencias graves")),
  p("«¿Qué tan severo?» es impacto. «¿Qué tan probable?» es probabilidad."))
repaso(T, [("Fórmula", "Probabilidad × impacto"), ("Probable (4) e importante (4)", "16: alto"),
           ("Posible (3) y menor (2)", "6: medio")])

T = "49 · Auditoría informática"
d(T, "Definición",
  p("Recoger, agrupar y evaluar <b>evidencias</b> para saber si un sistema salvaguarda el activo, mantiene la integridad de los datos, cumple los fines de la organización y usa eficientemente los recursos."))
d(T, "4 objetivos",
  ol("Control de la función informática.", "Análisis de la eficiencia de los sistemas informáticos.",
     "Verificación del cumplimiento de la normativa.", "Revisión de la eficaz gestión de los recursos."),
  p("<b>Ojo:</b> en el audio el 2.º suena como «cumplimiento de los objetivos de la organización». Reconoce los dos."))
d(T, "4 características",
  cajas(2, ("Eficiencia", "Usar bien los recursos."), ("Eficacia", "Lograr los objetivos."),
        ("Rentabilidad", "Utilidad o beneficio (ROI)."), ("Seguridad", "Preservar la CIA.")))
repaso(T, [("¿Qué se recoge y evalúa?", "Evidencias"), ("Los 4 objetivos", "Control, eficiencia, cumplimiento de normativa, gestión de recursos"),
           ("Las 4 características", "Eficiencia, eficacia, rentabilidad, seguridad")])

T = "50 · Pasos de la auditoría"
d(T, "8 pasos",
  escalera([("1 Planeación", "programas"), ("2 Preliminares", "entrevistas"), ("3 Diagnóstico", "administrativo"), ("4 Investigación", "previa")], alto=70),
  escalera([("5 Programa", "plan y tiempos"), ("6 Obtener", "información"), ("7 Analizar", "y evaluar"), ("8 Informe", "final")], alto=70))
repaso(T, [("Pasos 1 a 4", "Planeación, trabajos preliminares, diagnóstico, investigación previa"),
           ("Pasos 5 a 8", "Programa, obtener información, analizar, informe")])

T = "51 · Ética informática"
d(T, "Ética y moral",
  ul("<b>Ética:</b> ciencia del comportamiento moral de los hombres en sociedad.",
     "<b>Moral:</b> del latín <i>mos, mores</i> (costumbre): normas adquiridas por hábito.",
     "<b>Ética informática:</b> analiza los problemas éticos que crea la tecnología y su impacto social, y formula políticas para usarla éticamente."))
d(T, "De las problemáticas de la tecnología surge",
  tabla(["Etapa", "Equipos", "Redes", "Aplicaciones", "Viral"], ("a", "Sí", "No", "—", "—"), ("b", "Sí", "Sí", "No", "—"),
        ("c", "Sí", "Sí", "Sí", "No"), ("d", "Sí", "Sí", "Sí", "Sí")),
  p("Cada etapa agrega algo: equipos → redes → aplicaciones → viral."))
d(T, "Qué abarca", ul("Ética profesional general", "Utilización de la información", "Software como bien o propiedad",
  "Bienes informáticos como instrumento de actos dañinos", "Medios y amenazas de la informática", "Dimensiones sociales de la información"))
repaso(T, [("¿De dónde viene «moral»?", "Del latín mos, mores: costumbre"),
           ("Las 4 etapas agregan…", "Equipos, redes, aplicaciones, viral")])

T = "52 · Códigos deontológicos"
d(T, "Códigos de conducta profesional",
  p("Los desarrollan asociaciones de profesionales de informática y algunas empresas. <b>6 funciones:</b>"),
  ol("Dar normas éticas a una profesión.", "Suplementar la ley y ayudar a legisladores y jueces.", "Concienciación pública.",
     "Función sociológica: identidad de grupo.", "Fuente de evaluación pública de la profesión.",
     "Armonizar legislaciones divergentes o ausentes entre países."))
repaso(T, [("¿Quién los desarrolla?", "Asociaciones profesionales y algunas empresas"),
           ("3 funciones", "Normas éticas, suplemento a la ley, identidad de grupo")])

T = "53 · Principios de ética"
d(T, "14 principios", cols(ol("Secreto profesional y confidencialidad", "Responsabilidad profesional",
  "Lealtad a la empresa y al público", "Dignidad, honestidad, honradez", "Servicio al bien común",
  "Preparación académica continua", "Solidaridad profesional", "Integridad profesional",
  "Derecho a proveer y recibir información", "Transmitir datos con exactitud", "Evitar invasiones a la intimidad",
  "Usar solo medios justos u honestos", "Saber mostrar su competencia", "Propiedad intelectual y derechos de autor")))
repaso(T, [("Menciona 7 principios", "Cualquiera de los 14 de la diapositiva anterior")])


def indices():
    """Tres diapositivas de índice, con enlace y número de página de cada sección."""
    cortes = [("Parte 1 · primer parcial", 1, 16), ("Parte 2 · segundo parcial", 17, 39),
              ("Parte 3 · riesgos, auditoría y ética", 40, 53)]
    inicio = {}
    for pos, x in enumerate(diapos):
        m = re.match(r'<div class="tema">(\d+) · ([^<]*)</div>', x)
        if m:
            inicio.setdefault(int(m.group(1)), (pos, m.group(2)))
    out = []
    for titulo, a, b in cortes:
        items = ""
        for n in range(a, b + 1):
            pos, nombre = inicio[n]
            pag = pos + 1 + len(cortes)  # las diapositivas de índice van después de la portada
            items += f'<a href="#p{pag}"><span>{n}. {nombre}</span><span>{pag}</span></a>'
        out.append(f'<div class="tema">Índice</div><h1>{titulo}</h1><div class="cuerpo"><div class="indice">{items}</div></div>')
    return out


# colorea cada diapositiva según lo que es; las preguntas, el índice y los trucos quedan en negro
COLOREAR = r"""
document.querySelectorAll('section').forEach(function (s) {
  var h = s.querySelector('h1'), c = s.querySelector('.cuerpo'), tema = s.querySelector('.tema');
  if (!h || !c || !tema || /^(Índice|Prioridad)/.test(tema.textContent)) return;
  var titulo = h.textContent.trim();
  if (/^(Sin mirar atrás|Respuestas)$/.test(titulo)) return;
  function pinta(q, k) { c.querySelectorAll(q).forEach(function (e) { e.classList.add(k); }); }
  var esOjo = /No confundir|Errores|recalcó|reglas que preguntan|Reglas del manejo|Si te auditan|desigualdad|preguntó en clase|Sanciones|No es por calendario|conclusión/i.test(titulo);
  var esDef = /^(Definición|Definiciones|Qué es|Quién ataca)|Definición/i.test(titulo);
  c.querySelectorAll('li, p, .caja, table, .truco').forEach(function (e) {
    if (e.classList.contains('truco') || e.closest('.truco') || (e.parentElement && e.parentElement.closest('.caja'))) return;
    var t = e.textContent.trim();
    if (/^(Ojo|Error|Nunca)/.test(t) || /Error común|≠/.test(t)) { e.classList.add('ro'); return; }
    if (e.tagName === 'P' && e.classList.contains('grande') && /[=×>]/.test(t)) { e.classList.add('ro'); return; }
    if (esOjo) { if (e.tagName !== 'TABLE') e.classList.add('ro'); else e.querySelectorAll('td').forEach(function (x) { x.classList.add('ro'); }); return; }
    if (e.tagName === 'TABLE') {
      var cab = Array.prototype.map.call(e.querySelectorAll('th'), function (x) { return x.textContent; }).join('|');
      if (e.classList.contains('matriz')) return;
      var def = /Qué es|Qué significa|Qué hace|Definición/.test(cab);
      e.querySelectorAll('tr').forEach(function (f) {
        Array.prototype.forEach.call(f.querySelectorAll('td'), function (x, j) {
          if (j === 0) x.classList.add('ve'); else if (def) x.classList.add('az');
        });
      });
      return;
    }
    if (e.classList.contains('caja')) {
      var b = e.querySelector('b'), resto = b ? t.slice(b.textContent.length).trim() : t;
      if (!resto) { e.classList.add('ve'); return; }
      if (b) b.classList.add('ve');
      e.classList.add('az'); return;
    }
    var primero = e.firstElementChild;
    var termino = primero && primero.tagName === 'B' && t.indexOf(primero.textContent) === 0 && /:$/.test(primero.textContent.trim());
    if (e.tagName === 'LI') { e.classList.add(termino || esDef ? 'az' : 've'); return; }
    if (termino || esDef || /Síndrome|Modelo de flujo/.test(titulo)) e.classList.add('az');
  });
  c.querySelectorAll('b').forEach(function (b) { if (/%/.test(b.textContent)) b.classList.add('ro'); });
  c.querySelectorAll('svg').forEach(function (g) { g.classList.add('pasos'); });
});
"""

# si algo no cabe en la diapositiva, se reduce hasta que quepa
AJUSTAR = """
document.querySelectorAll('section').forEach(function (s) {
  var c = s.querySelector('.cuerpo'), a = s.querySelector('.ajuste'); if (!a) return;
  var z = 1;
  while (a.getBoundingClientRect().height > c.clientHeight + 1 && z > 0.4) { z -= 0.02; a.style.zoom = z; }
  if (z < 1) s.setAttribute('data-zoom', z.toFixed(2));
  if (a.getBoundingClientRect().height > c.clientHeight + 1) s.setAttribute('data-corta', '1');
});
"""


def main():
    import sib_presentacion_clases as clases
    clases.agregar(globals())
    diapos[1:1] = clases.prioridad()
    diapos[1:1] = indices()
    total = len(diapos)
    def envolver(x):
        """Mete el contenido de .cuerpo en .ajuste para poder reducirlo si no cabe."""
        marca = '<div class="cuerpo">'
        if marca not in x:
            return x
        antes, dentro = x.split(marca, 1)
        return f'{antes}{marca}<div class="ajuste">{dentro[:-len("</div>")]}</div></div>'

    cuerpo = "".join(f'<section id="p{i}">{envolver(x)}<div class="num">{i} / {total}</div></section>'
                     for i, x in enumerate(diapos, 1))
    doc = (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>SIB · Todo el curso</title>'
           f'<style>{CSS}</style></head><body>{cuerpo}<script>{COLOREAR}</script><script>{AJUSTAR}</script></body></html>')
    with tempfile.TemporaryDirectory() as td:
        h = Path(td) / "p.html"
        h.write_text(doc, encoding="utf-8")
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={SALIDA}", h.as_uri()], check=True, capture_output=True)
        dom = subprocess.run([CHROME, "--headless", "--disable-gpu", "--dump-dom", "--window-size=1280,720", h.as_uri()],
                             check=True, capture_output=True, text=True).stdout
    chicas = [(n, z) for n, z in re.findall(r'<section id="p(\d+)" data-zoom="([\d.]+)"', dom) if float(z) < 0.85]
    print("reducidas a menos de 0.85:", chicas)
    print("ajustadas:", re.findall(r'<section id="p(\d+)" data-zoom="([\d.]+)"', dom))
    print("cortadas:", re.findall(r'<section id="p(\d+)"[^>]*data-corta', dom))
    print(f"{total} diapositivas -> {SALIDA}")


if __name__ == "__main__":
    main()

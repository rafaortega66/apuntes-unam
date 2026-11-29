#!/usr/bin/env python3
"""Presentación de estudio de SIB (fondo blanco, texto negro): una idea por diapositiva,
diagramas y, tras cada tema, preguntas y respuestas. Contenido: vista Repaso del sitio
(SIB-repaso.html + SIB-precision.html). Genera el PDF con Chrome sin ventana."""
import subprocess
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "decimo/SIB/SIB-Resumenes/SIB-presentacion-parcial-1.pdf"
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
.cuerpo { flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px; }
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
.cuerpo > svg { max-height: 540px; }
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
        s += (f'<text x="{cx}" y="{cy + i * tam * 1.24 + tam * .35}" text-anchor="middle" '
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
    '<p>Primer parcial · de los fundamentos a CVSS</p><p>Secciones 1 a 16, las mismas del Repaso del sitio</p>'
    '<p style="margin-top:30px">Lee, tapa y contesta. Las páginas con fondo negro en el título son para ponerte a prueba.</p></div>')

d("Mapa", "Lo que vas a ver",
  '<div style="columns:2;column-gap:60px">' + ol(
      "Las 3 preguntas", "Ciclo PDCA", "Auditorías", "Contexto de la seguridad", "4 conclusiones",
      "Normatividad", "Esquema de seguridad", "Perfiles de protección", "6 servicios", "Amenazas",
      "Riesgo", "Vulnerabilidad", "Tipos de vulnerabilidad", "Análisis y confianza", "Escaneo",
      "CVE, NVD y CVSS") + "</div>")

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


def main():
    total = len(diapos)
    cuerpo = "".join(f'<section>{x}<div class="num">{i} / {total}</div></section>' for i, x in enumerate(diapos, 1))
    doc = (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>SIB · Primer parcial</title>'
           f'<style>{CSS}</style></head><body>{cuerpo}</body></html>')
    with tempfile.TemporaryDirectory() as td:
        h = Path(td) / "p.html"
        h.write_text(doc, encoding="utf-8")
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={SALIDA}", h.as_uri()], check=True, capture_output=True)
    print(f"{total} diapositivas -> {SALIDA}")


if __name__ == "__main__":
    main()

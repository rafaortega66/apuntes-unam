#!/usr/bin/env python3
"""Examen de práctica de SIB (formato del final): materias/seguridad-informatica-basica/practica-final.html"""
import json
from pathlib import Path

import build_sib_presentacion as pre

SALIDA = pre.RAIZ / "materias/seguridad-informatica-basica/practica-final.html"

# (amenaza, vulnerabilidad): ejercicio de la Clase 8 y frases de repaso con la misma regla
PARES = [
    ("Que alguien entre en mi cuenta de Facebook", "No usar contraseña segura ni verificación de dos pasos"),
    ("Que alguien me suplante al hablar por teléfono", "No verificar la identidad de quien llama antes de dar información"),
    ("Que se generen fallas en la red, cortocircuitos o pérdida de conectividad", "No seguir las normas de cableado estructurado"),
    ("Que me enferme por contaminación con bacterias o virus", "No lavarse las manos antes de comer"),
    ("Que el dispositivo se infecte con malware", "No tener antivirus en el dispositivo"),
    ("Resbalarse en el pasillo de la Facultad", "El piso está mojado y no hay señalización de advertencia"),
    ("Posibilidad de reprobar un examen", "No haber estudiado lo suficiente"),
    ("Que me dé información falsa y tome una decisión equivocada", "Confianza plena en lo que me dice mi amigo"),
    ("Llegar tarde a una cita", "No calcular bien el tiempo de traslado ni salir con anticipación"),
    ("Perder el proyecto final guardado en mi dispositivo", "No contar con un respaldo del proyecto"),
    ("Que el servidor se vea comprometido o infectado", "No tener cuidado al instalar software en el servidor"),
    ("Que contagie mi enfermedad a otras personas", "No salir con cubrebocas cuando estoy enfermo"),
    ("Que se pierda información importante de forma definitiva", "No contar con un respaldo"),
    ("Perder el trabajo", "No cumplir con las responsabilidades laborales"),
    ("Quedarse sin red durante las sesiones en línea", "No contar con un respaldo de conexión (datos móviles)"),
    ("Que un incendio se propague con mayor facilidad en el laboratorio", "Falta de pintura no flamable en las paredes"),
    ("Que se dañen equipos o documentos por filtraciones de agua", "Omitir las protecciones contra filtraciones en el techo"),
    ("Caerme de las escaleras", "No me sujeté del barandal"),
    ("Que un intruso entre a la red de la empresa", "La red no está bien instalada"),
    ("Que roben información que viaja por la red", "La red es insegura"),
    ("Que los nuevos integrantes borren información por error", "Los nuevos integrantes no están capacitados"),
    ("Que alguien se robe equipo del almacén", "Falta personal que lo vigile"),
]

PRINCIPIOS = [
    "El secreto profesional y la confidencialidad", "La responsabilidad profesional",
    "La lealtad hacia la empresa y al público usuario", "La dignidad, la honestidad y la honradez",
    "La preferencia del servicio al bien común", "La preparación académica y continua",
    "La solidaridad profesional", "La integridad profesional",
    "Apoyar y practicar el derecho a proveer y recibir información", "Transmitir datos con exactitud",
    "Evitar invasiones a la intimidad", "Utilizar solamente medios justos u honestos",
    "Saber mostrar su competencia", "Respeto y protección de la propiedad intelectual y derechos de autor",
]
MANDAMIENTOS = [
    "No usar una computadora para dañar a otras personas",
    "No interferir con el trabajo en computadora de otros",
    "No husmear en los archivos de otras personas",
    "No usar una computadora para robar",
    "No usar una computadora para levantar falso testimonio",
    "No copiar ni usar software propietario sin pagarlo (o sin permiso)",
    "No usar recursos de cómputo ajenos sin autorización o compensación",
    "No apropiarse de la producción intelectual de otros",
    "Pensar en las consecuencias sociales del programa o sistema que se diseña",
    "Usar la computadora con consideración y respeto hacia los demás",
]

PASOS = [
    ("Planeación", "elaborar los programas de trabajo"),
    ("Trabajo de preliminares", "serie de entrevistas con el cliente"),
    ("Diagnóstico administrativo", "panorámica de la empresa"),
    ("Investigación previa", "problemática que expuso el cliente"),
    ("Elaboración del programa de la AI", "planeación y tiempos; plan de auditoría"),
    ("Obtención de la información", "información sobre el caso estudiado"),
    ("Análisis, clasificación y evaluación de la información", "se procesa lo obtenido"),
    ("Informe", "elaboración y presentación del informe final"),
]

ATAQUES = [
    ("Interrupción", "Disponibilidad", "El bien deja de estar disponible o no llega.", "A ──✕&nbsp;&nbsp;&nbsp;&nbsp; B", "El flujo sale de A y se corta antes de llegar a B."),
    ("Intercepción", "Confidencialidad", "Alguien no autorizado observa, lee o escucha el bien en su traslado.", "A ─────► B<br>└──► C", "El bien llega a B, pero C obtiene una copia."),
    ("Modificación", "Integridad", "Un tercero lo altera en tránsito y lo entrega modificado.", "A ──► C ──► B", "Sale de A, C lo cambia y B recibe lo alterado."),
    ("Suplantación o falsificación", "tus apuntes no le asignan un servicio", "Alguien se hace pasar por el emisor legítimo.", "A&nbsp;&nbsp;&nbsp;&nbsp; C ─────► B", "A no envía nada: C manda algo a B como si fuera A."),
]

VF = [
    ("Nunca existe seguridad al 100 %.", 1, "Es una de las 4 conclusiones."),
    ("La seguridad informática es un gasto.", 0, "Es una inversión."),
    ("El ciclo PDCA solo se aplica cuando hay auditorías.", 0, "Es continuo."),
    ("En la fase Check (detección) se monitorea y se reporta.", 1, "Check = detección."),
    ("Se deben hacer como mínimo dos auditorías al año.", 1, ""),
    ("La auditoría externa de segundo nivel emite el certificado.", 0, "El certificado lo da el 3.er nivel (certificadora)."),
    ("Una oportunidad de mejora obliga a un plan correctivo.", 0, "Eso es la no conformidad."),
    ("Una amenaza es una debilidad que puede ser explotada.", 0, "Esa es la vulnerabilidad."),
    ("Las vulnerabilidades son omisiones: algo que falta o no se tomó en cuenta.", 1, ""),
    ("Una vulnerabilidad puede ser explotada por varias amenazas.", 1, ""),
    ("Un ataque es la culminación de una amenaza.", 1, "Ya ocurrió o está ocurriendo."),
    ("Riesgo = Ocurrencia × Consecuencia.", 1, ""),
    ("La mayoría (85–95 %) de las amenazas son externas.", 0, "Son internas e intencionadas."),
    ("La intercepción atenta contra la disponibilidad.", 0, "Contra la confidencialidad."),
    ("La modificación atenta contra la integridad.", 1, ""),
    ("Un ataque de solo escucha es pasivo.", 1, ""),
    ("Un ataque no intencionado tiene etapa de preparación.", 0, "Solo activación y ejecución."),
    ("ISO/IEC 27001 establece los requisitos del SGSI.", 1, "Dice qué hacer."),
    ("ISO/IEC 27002 es una guía de buenas prácticas.", 1, "Dice cómo hacerlo."),
    ("TCSEC es conocido como el Libro Naranja.", 1, ""),
    ("ITSEC es la norma de Canadá.", 0, "ITSEC es europea; la de Canadá es CTCPEC."),
    ("Los Criterios Comunes usan niveles EAL1 a EAL7.", 1, "ISO/IEC 15408."),
    ("HIPAA protege datos médicos.", 1, ""),
    ("OSI 7498 considera seis servicios de seguridad.", 0, "Considera cinco: da por hecha la disponibilidad."),
    ("El control de acceso requiere autenticar antes.", 1, ""),
    ("Un perfil de protección tiene 11 partes.", 1, ""),
    ("Existe un único mecanismo capaz de proveer todos los servicios de seguridad.", 0, ""),
    ("En la filosofía prohibitiva todo está permitido excepto lo que se prohíbe.", 0, "Esa es la permisiva."),
    ("Las políticas se redactan evitando verbos en futuro y el «no».", 1, ""),
    ("La auditoría informática recoge, agrupa y evalúa evidencias.", 1, ""),
    ("Un curso de ISO 9000 basta para auditar sistemas.", 0, "Se necesita la familia ISO/IEC 27000."),
    ("Ante un auditor conviene dar más información de la que pide.", 0, "Contesta solo lo que se pregunta."),
    ("El código deontológico sustituye a la ley.", 0, "La suplementa."),
    ("El primer paso del análisis de riesgos es identificar las amenazas.", 0, "Primero identificar y evaluar los activos."),
]

RELACIONAR = [
    ("Normas", [("TCSEC", "Libro Naranja, EE. UU."), ("ITSEC", "Europa"), ("CTCPEC", "Canadá"),
                ("ISO/IEC 15408", "Criterios Comunes, EAL1–EAL7"), ("ISO/IEC 27001", "Requisitos del SGSI"),
                ("ISO/IEC 27002", "Buenas prácticas"), ("HIPAA", "Datos médicos")]),
    ("Ciclo de Deming", [("Plan", "Planeación: jerarquizar bienes y definir la política"), ("Do", "Protección: llevar a cabo el plan"),
                         ("Check", "Detección: monitorear y reportar"), ("Act", "Reacción: analizar, decidir y cambiar")]),
    ("Hallazgos de auditoría", [("Oportunidad de mejora", "Funciona; es una sugerencia"),
                                ("Observación", "Se hace mal, pero el proceso sigue viable"),
                                ("No conformidad", "Incumplimiento; exige plan correctivo")]),
    ("Contexto de la seguridad", [("Agentes amenazantes", "Provocan las amenazas"), ("Amenazas", "Explotan vulnerabilidades"),
                                  ("Vulnerabilidades", "Ocasionan riesgos"), ("Riesgos", "Recaen en los bienes"),
                                  ("Propietarios", "Implementan mecanismos"), ("Mecanismos", "Reducen los riesgos")]),
]

PDCA = {
    "Plan (Planeación)": "Se jerarquizan los bienes, se analizan riesgos y presupuesto, se define la política y cómo se va a proteger.",
    "Do (Protección)": "Se lleva a cabo lo planeado: se ejecuta e implementa la protección (por ejemplo, los simulacros).",
}


def main():
    datos = dict(pares=PARES, principios=PRINCIPIOS, mandamientos=MANDAMIENTOS, pasos=PASOS, ataques=ATAQUES,
                 vf=VF, relacionar=RELACIONAR, pdca=PDCA)
    html = PLANTILLA.replace("__SVG__", pre.contexto()).replace("__DATOS__", json.dumps(datos, ensure_ascii=False))
    SALIDA.write_text(html, encoding="utf-8")
    print(SALIDA)


PLANTILLA = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="formato" content="no-aplica">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Examen de práctica del final — SIB</title>
<link rel="stylesheet" href="../../assets/style.css?v=20261118a">
<script src="../../assets/app.js?v=20261118a" defer></script>
<style>
:root { --c:#E8735C; --ok:#45B8A8; --bad:#D65C8A; }
body { padding: 46px 0 120px; }
.pf { max-width: 780px; margin: 0 auto; padding: 0 16px; font-size: 18px; line-height: 1.5; }
.pf h1 { font-family: 'Fraunces', serif; font-size: clamp(28px, 6vw, 40px); margin: 20px 0 4px; }
.pf a { color: var(--c); }
.sub, .nota { color: var(--ink-soft); font-size: 15px; }
.tabs { display: flex; flex-wrap: wrap; gap: 8px; margin: 14px 0 18px; }
.pf button, .pf select, .pf textarea { font: 600 15px 'Inter', sans-serif; color: var(--ink); background: var(--white); border: 1.5px solid rgba(255,255,255,.18); border-radius: 10px; padding: 9px 13px; }
.pf button { cursor: pointer; }
.pf button:hover:not(:disabled) { border-color: var(--c); }
.pf button.on { background: var(--c); border-color: var(--c); color: #111; }
.card2 { background: var(--white); border: 1px solid rgba(255,255,255,.08); border-top: 4px solid var(--c); border-radius: 16px; padding: 20px; }
.card2 h2 { font-size: 20px; margin: 0 0 6px; }
.q { font-size: 22px; font-weight: 600; color: #fff; margin: 12px 0 16px; }
.opts { display: flex; flex-wrap: wrap; gap: 10px; }
.opts button { flex: 1 1 160px; font-size: 18px; background: rgba(255,255,255,.05); }
.pf .ok { border-color: var(--ok) !important; background: color-mix(in srgb, var(--ok) 22%, transparent) !important; color: #fff; }
.pf .bad { border-color: var(--bad) !important; background: color-mix(in srgb, var(--bad) 22%, transparent) !important; color: #fff; }
.exp { margin: 14px 0 0; min-height: 1.5em; }
.lista { display: grid; gap: 8px; margin: 12px 0; }
.lista button { text-align: left; }
.fila { display: grid; grid-template-columns: 1fr 1.4fr; gap: 10px; align-items: center; margin: 8px 0; }
.fila select { width: 100%; min-width: 0; }
.pf textarea { width: 100%; box-sizing: border-box; min-height: 90px; margin: 6px 0 10px; font-weight: 400; }
.hoja { background: #fff; border-radius: 12px; padding: 8px; margin: 10px 0; overflow-x: auto; }
.hoja svg { width: 100%; min-width: 620px; height: auto; display: block; }
.dib { font: 600 18px/1.7 'IBM Plex Mono', monospace; background: #fff; color: #111; border-radius: 10px; padding: 12px; margin: 8px 0; }
.acc { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
@media (max-width: 560px) { .fila { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<main class="pf">
<p><a href="index.html">← Seguridad Informática Básica</a></p>
<h1>Examen de práctica del final</h1>
<p class="sub">Contesta sin ver apuntes. Lo que falles se repite hasta que salga. Ve de izquierda a derecha.</p>
<div class="tabs" id="tabs"></div>
<div class="card2" id="box"></div>
</main>
<script>
var D = __DATOS__, SVG = `__SVG__`;
var box = document.getElementById('box');
function el(t, c, h) { var e = document.createElement(t); if (c) e.className = c; if (h != null) e.innerHTML = h; return e; }
function mez(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
function boton(txt, fn, c) { var b = el('button', c, txt); b.type = 'button'; b.onclick = function () { fn(b); }; return b; }
function limpia(titulo, nota) { box.innerHTML = ''; box.appendChild(el('h2', '', titulo)); box.appendChild(el('div', 'nota', nota || '')); }

/* preguntas de botones: las falladas regresan al final */
function rondas(titulo, nota, preguntas, otra) {
  var cola = mez(preguntas), total = cola.length, hechas = 0, fallos = 0;
  function sig() {
    limpia(titulo, nota);
    if (!cola.length) {
      box.appendChild(el('div', 'q', 'Listo: ' + total + ' dominadas, con ' + fallos + ' fallos en el camino.'));
      box.appendChild(boton('Otra vez', otra)); return;
    }
    var x = cola[0];
    box.appendChild(el('div', 'nota', hechas + ' de ' + total + ' · fallos: ' + fallos));
    box.appendChild(el('div', 'q', x.q));
    var ops = el('div', 'opts'), exp = el('div', 'exp'), acc = el('div', 'acc'), listo = false;
    x.ops.forEach(function (o, i) {
      ops.appendChild(boton(o, function (b) {
        if (listo) return; listo = true; cola.shift();
        var bien = i === x.r; b.classList.add(bien ? 'ok' : 'bad'); ops.children[x.r].classList.add('ok');
        if (bien) hechas++; else { fallos++; cola.splice(Math.min(3, cola.length), 0, x); }
        exp.innerHTML = (bien ? '✅ ' : '❌ ') + (x.e || '');
        var s = boton('Siguiente →', sig); acc.appendChild(s); s.focus();
      }));
    });
    box.appendChild(ops); box.appendChild(exp); box.appendChild(acc);
  }
  sig();
}

function frases() {
  var qs = [];
  D.pares.forEach(function (p) {
    var e = 'Amenaza: «' + p[0] + '». Vulnerabilidad: «' + p[1] + '».';
    qs.push({ q: p[0], ops: ['Amenaza', 'Vulnerabilidad'], r: 0, e: e });
    qs.push({ q: p[1], ops: ['Amenaza', 'Vulnerabilidad'], r: 1, e: e });
  });
  rondas('1 · ¿Amenaza o vulnerabilidad?', 'Regla de la clase: si puedes decirlo como «falta…», «carezco de…» o «no hice…», es vulnerabilidad (aunque esté en pasado). La amenaza es lo malo que eso permite que pase.', mez(qs).slice(0, 20), frases);
}

function principios() {
  var qs = [];
  D.principios.forEach(function (t) { qs.push({ q: t, ops: ['Principio', 'Mandamiento'], r: 0, e: 'Principio de la ética informática (son 14: nombran un valor o deber del profesional).' }); });
  D.mandamientos.forEach(function (t, i) { qs.push({ q: t, ops: ['Principio', 'Mandamiento'], r: 1, e: 'Mandamiento ' + (i + 1) + ' del Computer Ethics Institute (son 10: una conducta concreta con la computadora).' }); });
  rondas('2 · ¿Principio o mandamiento?', 'Principios: 14, de tus apuntes. Mandamientos: 10, del Computer Ethics Institute (traducción propia; tus apuntes solo traen el título y el enlace).', qs, principios);
}

function verlistas() {
  limpia('2b · Las dos listas', 'Léelas una vez y regresa a clasificar.');
  [['14 principios', D.principios], ['10 mandamientos', D.mandamientos]].forEach(function (l) {
    box.appendChild(el('h2', '', l[0])); box.appendChild(el('ol', '', l[1].map(function (x) { return '<li>' + x + '</li>'; }).join('')));
  });
}

function pasos() {
  limpia('3 · Ordena los 8 pasos de la auditoría', 'Toca el paso que sigue.');
  var puestos = el('ol'), exp = el('div', 'exp'), lista = el('div', 'lista'), n = 0, fallos = 0;
  mez(D.pasos.map(function (p, i) { return i; })).forEach(function (i) {
    lista.appendChild(boton(D.pasos[i][0], function (b) {
      if (i !== n) { fallos++; b.classList.add('bad'); exp.innerHTML = '❌ Ese no es el paso ' + (n + 1) + '.'; setTimeout(function () { b.classList.remove('bad'); }, 600); return; }
      puestos.appendChild(el('li', '', '<b>' + D.pasos[i][0] + '</b>: ' + D.pasos[i][1])); b.remove(); n++; exp.innerHTML = '✅';
      if (n === 8) { exp.innerHTML = 'Completo, con ' + fallos + ' fallos. Meta: 0 fallos dos veces seguidas.'; box.appendChild(boton('Otra vez', pasos)); }
    }));
  });
  box.appendChild(puestos); box.appendChild(lista); box.appendChild(exp);
}

function diagrama(verbos) {
  limpia(verbos ? '4b · Diagrama: las flechas' : '4a · Diagrama: las cajas', verbos ? 'Elige el verbo de cada número.' : 'Elige qué va en cada número. Después haz las flechas.');
  var h = el('div', 'hoja', SVG); box.appendChild(h);
  var textos = Array.prototype.slice.call(h.querySelectorAll('text'));
  var huecos = textos.filter(function (t) { var caja = t.getAttribute('class') === 't', rot = t.getAttribute('font-size') === '20'; return verbos ? rot : caja; });
  textos.forEach(function (t) { if (!verbos && t.textContent === 'amenazantes') t.textContent = ''; });
  huecos = mez(huecos);
  var resp = huecos.map(function (t) { return t.textContent === 'Agentes' ? 'Agentes amenazantes' : t.textContent; });
  var ops = resp.slice().sort(), sels = [];
  huecos.forEach(function (t, i) { t.textContent = '( ' + (i + 1) + ' )'; });
  huecos.forEach(function (t, i) {
    var f = el('div', 'fila', '<span>Número ' + (i + 1) + '</span>'), s = el('select', '', '<option value="">elige…</option>' + ops.map(function (o) { return '<option>' + o + '</option>'; }).join(''));
    s.setAttribute('aria-label', 'Número ' + (i + 1)); f.appendChild(s); sels.push(s); box.appendChild(f);
  });
  var exp = el('div', 'exp'), acc = el('div', 'acc');
  acc.appendChild(boton('Revisar', function () {
    var b = 0; sels.forEach(function (s, i) { var ok = s.value === resp[i]; s.classList.toggle('ok', ok); s.classList.toggle('bad', !ok); if (ok) { b++; huecos[i].textContent = resp[i]; } });
    exp.innerHTML = b + ' de ' + resp.length + '. Corrige los rojos y vuelve a revisar.';
  }));
  acc.appendChild(boton('Ver diagrama completo', function () { h.innerHTML = SVG; }));
  acc.appendChild(boton('Reiniciar', function () { diagrama(verbos); }));
  box.appendChild(exp); box.appendChild(acc);
}

function ataques() {
  limpia('5 · Dibuja y describe el ataque', 'Dibuja en papel los tres círculos (A emisor, B receptor, C intruso) y descríbelo. Luego compara. Los esquemas son el modelo clásico para apoyar la definición de tus apuntes.');
  mez(D.ataques).forEach(function (a) {
    box.appendChild(el('div', 'q', a[0]));
    var r = el('div'); r.hidden = true;
    r.innerHTML = '<div class="dib">' + a[3] + '</div><p>' + a[2] + ' ' + a[4] + '</p><p><b>Afecta:</b> ' + a[1] + '</p>';
    box.appendChild(boton('Mostrar respuesta', function () { r.hidden = !r.hidden; })); box.appendChild(r);
  });
}

function deming() {
  limpia('6 · Ciclo de Deming: explica Plan y Do', 'Escríbelo con tus palabras y luego compara.');
  Object.keys(D.pdca).forEach(function (k) {
    box.appendChild(el('div', 'q', k)); var t = el('textarea'); t.setAttribute('aria-label', k); box.appendChild(t);
    var r = el('p'); r.hidden = true; r.innerHTML = D.pdca[k];
    box.appendChild(boton('Comparar', function () { r.hidden = !r.hidden; })); box.appendChild(r);
  });
}

function vf() {
  rondas('7 · Verdadero o falso', 'De todo el curso.', D.vf.map(function (x) { return { q: x[0], ops: ['Verdadero', 'Falso'], r: x[1] ? 0 : 1, e: x[2] }; }), vf);
}

function relacionar() {
  limpia('8 · Relaciona columnas', '');
  D.relacionar.forEach(function (g) {
    box.appendChild(el('div', 'q', g[0]));
    var ops = mez(g[1].map(function (p) { return p[1]; })), sels = [], exp = el('div', 'exp');
    mez(g[1]).forEach(function (p) {
      var f = el('div', 'fila', '<span>' + p[0] + '</span>'), s = el('select', '', '<option value="">elige…</option>' + ops.map(function (o) { return '<option>' + o + '</option>'; }).join(''));
      s.setAttribute('aria-label', p[0]); f.appendChild(s); sels.push([s, p[1]]); box.appendChild(f);
    });
    box.appendChild(boton('Revisar', function () {
      var b = 0; sels.forEach(function (x) { var ok = x[0].value === x[1]; x[0].classList.toggle('ok', ok); x[0].classList.toggle('bad', !ok); if (ok) b++; });
      exp.innerHTML = b + ' de ' + sels.length;
    })); box.appendChild(exp);
  });
}

var TABS = [['Frases', frases], ['Principios / mandamientos', principios], ['Las dos listas', verlistas], ['Auditoría', pasos],
  ['Diagrama: cajas', function () { diagrama(false); }], ['Diagrama: flechas', function () { diagrama(true); }],
  ['Ataques', ataques], ['Deming', deming], ['V / F', vf], ['Relacionar', relacionar]];
var tabs = document.getElementById('tabs');
TABS.forEach(function (t, i) {
  tabs.appendChild(boton(t[0], function (b) {
    Array.prototype.forEach.call(tabs.children, function (x) { x.classList.remove('on'); }); b.classList.add('on'); t[1](); location.hash = i;
  }));
});
tabs.children[Math.min(+location.hash.slice(1) || 0, TABS.length - 1)].click();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()

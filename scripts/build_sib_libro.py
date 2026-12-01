#!/usr/bin/env python3
"""Libro resumen de SIB (A4): el mismo contenido de la presentación, corrido y sin las preguntas,
con los mismos colores y un índice con números de página."""
import json
import re
import subprocess
import tempfile
from pathlib import Path

import build_sib_presentacion as pre
import sib_presentacion_clases as clases

SALIDA = pre.RAIZ / "decimo/SIB/SIB-Resumenes/SIB-resumen-libro.pdf"
# diapositivas que repiten a otra: en el libro sobran
REPETIDAS = {"Paso 1: la cadena del ataque"}

CSS = """
@page { size: A4; margin: 15mm 16mm 17mm;
  @bottom-center { content: counter(page); font: 9pt Helvetica, Arial, sans-serif; color: #555; } }
@page :first { @bottom-center { content: ""; } }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font: 10.3pt/1.38 Georgia, "Times New Roman", serif; color: #000; }
.portada { height: 255mm; display: flex; flex-direction: column; justify-content: center; text-align: center;
  break-after: page; gap: 14px; }
.portada h1 { font-size: 30pt; line-height: 1.15; }
.portada p { font-size: 12.5pt; }
.leyenda { font: bold 11pt Helvetica, Arial, sans-serif; display: flex; flex-direction: column; gap: 5px; margin-top: 18px; }
.indice { break-after: page; }
.indice h2 { font-size: 17pt; margin-bottom: 8px; }
.indice h3 { margin: 10px 0 3px; }
.indice ol { list-style: none; columns: 2; column-gap: 9mm; }
.indice li { display: flex; justify-content: space-between; gap: 8px; border-bottom: 1px solid #ccc;
  font-size: 9.6pt; padding: 1.5px 0; break-inside: avoid; }
.parte { break-before: page; font-size: 20pt; border-bottom: 3px solid #000; padding-bottom: 6px; margin-bottom: 4px; }
.indice + .parte { break-before: auto; }
h2.sec { font-size: 14.5pt; margin: 15px 0 2px; border-bottom: 1px solid #000; padding-bottom: 2px; break-after: avoid; }
section { margin-top: 8px; }
.tema { display: none; }
section > h1 { font: bold 11pt Helvetica, Arial, sans-serif; margin-bottom: 4px; break-after: avoid; }
.cuerpo { display: flow-root; }
.cuerpo > * { margin-bottom: 5px; }
ul, ol { padding-left: 6mm; }
li { margin-bottom: 1.5px; break-inside: avoid; }
p { margin-bottom: 4px; }
.grande { font-size: 13pt; font-weight: bold; text-align: center; }
.truco { border: 1px solid #000; border-radius: 6px; padding: 4px 9px; font-size: 9.6pt; break-inside: avoid; }
table { width: 100%; border-collapse: collapse; margin: 3px 0 5px; font-size: 9.4pt; line-height: 1.3; }
td, th { border: 1px solid #666; padding: 2.5px 6px; text-align: left; vertical-align: top; }
th { background: #eee; }
tr { break-inside: avoid; }
.cajas { display: grid; gap: 6px; }
.c2 { grid-template-columns: 1fr 1fr; } .c3 { grid-template-columns: 1fr 1fr 1fr; }
.caja { border: 1px solid #000; border-radius: 6px; padding: 5px 8px; font-size: 9.6pt; break-inside: avoid; }
.caja b { display: block; }
.col2 ul, .col2 ol { columns: 2; column-gap: 9mm; }
.matriz td, .matriz th { text-align: center; }
svg { width: 100%; height: auto; display: block; max-height: 92mm; break-inside: avoid; margin: 4px 0; }
svg text { font-family: Helvetica, Arial, sans-serif; fill: #000; }
.az, .az b, .az td, .az li { color: #0b46c4; } li.az::marker { color: #0b46c4; }
.ve, .ve b { color: #0a7a2f; } li.ve::marker { color: #0a7a2f; }
.ro, .ro b, .ro td, .ro li { color: #c40000; } li.ro::marker { color: #c40000; }
svg.pasos rect[rx] { stroke: #0a7a2f; } svg.pasos text.t { fill: #0a7a2f; }
"""


def armar(paginas):
    """HTML del libro; paginas = {número de sección: página} para el índice."""
    partes, nombres, cuerpo, actual, parte_n = [], {}, [], None, 0
    for x in pre.diapos[1:]:  # la primera es la portada de la presentación
        m = re.match(r'<div class="tema">(\d+) · ([^<]*)</div>', x)
        if not m:
            t = re.search(r'<p class="grande"[^>]*>(Parte [^<]*)</p>', x)
            if t:
                partes.append((t.group(1), []))
                cuerpo.append(f'<h1 class="parte">{t.group(1)}</h1>')
            continue
        titulo = re.search(r"<h1>(.*?)</h1>", x).group(1)
        if 'class="preg"' in titulo or titulo == "Respuestas" or titulo in REPETIDAS:
            continue
        n = int(m.group(1))
        if n != actual:
            actual = n
            nombres[n] = m.group(2)
            partes[-1][1].append(n)
            cuerpo.append(f'<h2 class="sec">{n}. {m.group(2)}</h2>')
        cuerpo.append(f"<section>{x}</section>")

    indice = '<div class="indice"><h2>Índice</h2>'
    for titulo, secciones in partes:
        indice += f"<h3>{titulo}</h3><ol>" + "".join(
            f"<li><span>{n}. {nombres[n]}</span><span>{paginas.get(n, 0)}</span></li>" for n in secciones) + "</ol>"
    indice += "</div>"
    portada = ('<div class="portada"><h1>Seguridad Informática Básica</h1><p>Resumen de todo el curso · 53 secciones</p>'
               '<div class="leyenda"><span style="color:#0b46c4">AZUL: definiciones</span>'
               '<span style="color:#0a7a2f">VERDE: listas, clasificaciones y pasos</span>'
               '<span style="color:#c40000">ROJO: ojo, no confundir, fórmulas</span><span>NEGRO: lo demás</span></div>'
               '<p style="font-size:10pt">De la Clase 22 (ley de protección de datos) no hay material.<br>'
               'Los cuadros «Truco» y el ejemplo del ladrón son ayudas de memoria, no frases de la profesora.</p></div>')
    doc = (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>SIB · Resumen del curso</title>'
           f'<style>{CSS}</style></head><body>{portada}{indice}{"".join(cuerpo)}'
           f'<script>{pre.COLOREAR}</script></body></html>')
    return doc, {n: f"{n}. {nombres[n]}" for n in nombres}


def imprimir(doc):
    with tempfile.TemporaryDirectory() as td:
        h = Path(td) / "l.html"
        h.write_text(doc, encoding="utf-8")
        subprocess.run([pre.CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={SALIDA}", h.as_uri()], check=True, capture_output=True)


BUSCAR = r"""
import Quartz
import Foundation
let a = CommandLine.arguments
let doc = PDFDocument(url: URL(fileURLWithPath: a[1]))!
let titulos = try! JSONSerialization.jsonObject(with: a[2].data(using: .utf8)!) as! [String: String]
let lineas = (0..<doc.pageCount).map { i in (doc.page(at: i)!.string ?? "").components(separatedBy: "\n").map { $0.trimmingCharacters(in: .whitespaces) } }
var out: [String: Int] = [:]
var desde = 2
for n in titulos.keys.compactMap({ Int($0) }).sorted() {
  let t = titulos[String(n)]!
  for i in desde..<doc.pageCount where lineas[i].contains(t) { out[String(n)] = i + 1; desde = i; break }
}
let d = try! JSONSerialization.data(withJSONObject: ["paginas": out, "total": doc.pageCount])
print(String(data: d, encoding: .utf8)!)
"""


def buscar(titulos):
    """Página en la que cae cada encabezado de sección (se salta portada e índice)."""
    with tempfile.TemporaryDirectory() as td:
        s = Path(td) / "b.swift"
        s.write_text(BUSCAR, encoding="utf-8")
        r = subprocess.run(["swift", str(s), str(SALIDA), json.dumps(titulos)], check=True,
                           capture_output=True, text=True).stdout
    return json.loads(r)


def main():
    clases.agregar(pre.__dict__)
    doc, titulos = armar({})
    imprimir(doc)
    r = buscar(titulos)
    paginas = {int(k): v for k, v in r["paginas"].items()}
    imprimir(armar(paginas)[0])
    faltan = [n for n in titulos if n not in paginas]
    print(f'{r["total"]} páginas -> {SALIDA}; secciones sin página: {faltan}')


if __name__ == "__main__":
    main()

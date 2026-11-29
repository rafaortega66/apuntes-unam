/* Lectura rápida (palabra por palabra) para las páginas de repaso.
   Espacio o tocar la pantalla: play/pausa · ← → frase · ↑ ↓ velocidad · R repetir · Esc salir. */
(function () {
  var VEL = 'sib-rr-ppm', HECHAS = 'sib-rr-hechas';
  function get(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } }
  function set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }

  var todas = Array.prototype.slice.call(document.querySelectorAll('.wrap > details.section-block'));
  var secciones = todas.slice(1); // la primera es «qué dijo la profesora»: no se estudia
  if (!secciones.length) return;

  var ppm = get(VEL, 300), sec = 0, palabras = [], i = 0, reloj = null, jugando = false;

  /* ---------- del HTML a una lista de palabras con su duración relativa ---------- */
  function extraer(seccion) {
    var out = [], buf = '';
    function meter(texto, mult) { out.push({ t: texto, m: mult, fin: true }); }
    function cerrar(pausa) {
      var ws = buf.replace(/\s·\s/g, ', ').replace(/\s+/g, ' ').trim().split(' ').filter(Boolean);
      buf = '';
      ws.forEach(function (w) {
        if (/^[·|]$/.test(w)) return;
        var m = w.length <= 3 ? 0.85 : w.length >= 13 ? 1.6 : w.length >= 9 ? 1.3 : 1;
        if (/\d/.test(w)) m = Math.max(m, 1.4);
        if (/[,;:)»]$/.test(w)) m += 0.5;
        var fin = /[.?!:;]["»)]?$/.test(w);
        if (/[.?!]["»)]?$/.test(w)) m += 1;
        out.push({ t: w, m: m, fin: fin });
      });
      if (ws.length && out.length) {
        var u = out[out.length - 1];
        u.fin = true;
        u.m = Math.max(u.m, pausa || 2.2);
      }
    }
    function tabla(t) {
      cerrar();
      if (t.querySelector('td.a, td.m, td.b')) { meter('[La matriz: mírala en la página]', 6); return; }
      var filas = Array.prototype.slice.call(t.rows), cab = [];
      if (filas.length && filas[0].querySelector('th')) {
        cab = Array.prototype.map.call(filas.shift().cells, function (c) { return c.textContent.trim(); });
      }
      meter(filas.length + ' filas', 2.5);
      filas.forEach(function (f) {
        Array.prototype.forEach.call(f.cells, function (c, k) {
          if (f.cells.length > 2 && k > 0 && cab[k]) { buf = cab[k] + ':'; cerrar(1.8); }
          var txt = c.textContent.trim();
          buf = txt + (k === 0 ? ':' : /[.?!]$/.test(txt) ? '' : '.');
          cerrar(k === 0 ? 1.8 : 2.4);
        });
      });
    }
    function andar(nodo) {
      Array.prototype.forEach.call(nodo.childNodes, function (h) {
        if (h.nodeType === 3) { buf += h.nodeValue; return; }
        if (h.nodeType !== 1) return;
        var e = h.tagName;
        if (e === 'SUMMARY' || e === 'BUTTON' || h.classList.contains('lx-caja-t')) return;
        if (e === 'TABLE') { tabla(h); return; }
        if (e === 'BR') { cerrar(); return; }
        if (e === 'UL' || e === 'OL') {
          cerrar();
          var items = Array.prototype.filter.call(h.children, function (x) { return x.tagName === 'LI'; });
          if (items.length > 2) meter(items.length + ' puntos', 2.5);
          items.forEach(function (li, n) {
            if (e === 'OL') meter((n + 1) + '.', 1.2);
            andar(li);
            cerrar(2.6);
          });
          return;
        }
        var bloque = /^(P|DIV|H[1-6]|LI|PRE)$/.test(e);
        if (bloque) cerrar();
        andar(h);
        if (bloque) cerrar();
      });
    }
    buf = titulo(seccion);
    cerrar(4);
    andar(seccion);
    cerrar();
    return out;
  }

  function titulo(s) {
    var t = s.querySelector('summary .stitle');
    return t ? t.textContent.trim() : '';
  }

  /* ---------- interfaz ---------- */
  var css = document.createElement('style');
  css.textContent =
    '.rr{position:fixed;inset:0;background:#000;color:#fff;z-index:2000;display:none;font-family:Inter,sans-serif;user-select:none;-webkit-user-select:none;touch-action:manipulation}' +
    '.rr.abierta{display:block}.rr.jugando{cursor:none}' +
    '.rr-palabra{position:absolute;left:4vw;right:4vw;top:50%;transform:translateY(-50%);text-align:center;font-weight:600;font-size:clamp(38px,9vw,86px);line-height:1.2;overflow-wrap:anywhere}' +
    '.rr-arriba{position:absolute;top:18px;left:18px;right:18px;text-align:center;color:#8b8f99;font-size:14px;line-height:1.5}' +
    '.rr-abajo{position:absolute;bottom:26px;left:10px;right:10px;display:flex;flex-direction:column;align-items:center;gap:14px}' +
    '.rr-fila{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:8px}' +
    '.rr button,.rr-lanzar{font:600 15px Inter,sans-serif;color:#fff;background:#16181d;border:1px solid #33363f;border-radius:999px;padding:10px 16px;cursor:pointer}' +
    '.rr button.rr-principal,.rr-lanzar{background:#fff;color:#000;border-color:#fff}' +
    '.rr-ppm{min-width:150px;text-align:center;font-size:15px;color:#fff}' +
    '.rr.jugando .rr-arriba,.rr.jugando .rr-abajo{visibility:hidden}' +
    '.rr-boton{flex:none;margin-left:10px;font:600 12px Inter,sans-serif;color:#000;background:#fff;border:0;border-radius:999px;padding:5px 11px;cursor:pointer}' +
    '.rr-boton.hecha{background:#45B8A8}' +
    '.rr-lanzar{display:block;width:100%;margin:0 0 16px;padding:14px}';
  document.head.appendChild(css);

  var capa = document.createElement('div');
  capa.className = 'rr';
  capa.setAttribute('role', 'dialog');
  capa.setAttribute('aria-label', 'Lectura rápida');
  capa.innerHTML =
    '<div class="rr-arriba"></div><div class="rr-palabra"></div>' +
    '<div class="rr-abajo">' +
    '<div class="rr-fila"><button data-rr="menos">− más lento</button><span class="rr-ppm"></span><button data-rr="mas">más rápido +</button></div>' +
    '<div class="rr-fila"><button data-rr="atras">◀ frase</button><button class="rr-principal" data-rr="play">▶ Play</button><button data-rr="adelante">frase ▶</button></div>' +
    '<div class="rr-fila"><button data-rr="repetir">↺ Repetir</button><button data-rr="anterior">Sección anterior</button><button data-rr="siguiente">Siguiente sección</button><button data-rr="pantalla">⛶</button><button data-rr="salir">✕ Salir</button></div>' +
    '</div>';
  document.body.appendChild(capa);
  var elPal = capa.querySelector('.rr-palabra'), elArriba = capa.querySelector('.rr-arriba'),
      elPpm = capa.querySelector('.rr-ppm'), elPlay = capa.querySelector('[data-rr="play"]');

  function pintar() {
    var fin = i >= palabras.length;
    if (fin) {
      elPal.textContent = 'Fin de la ' + (sec + 1);
      elArriba.innerHTML = '';
      elArriba.textContent = 'Sin volver a ver: regresa al chat y escribe «' + (sec + 1) + '» para tus preguntas.';
    } else {
      elPal.textContent = palabras[i].t;
      elArriba.textContent = (sec + 1) + ' de ' + secciones.length + ' · ' + titulo(secciones[sec]) + ' · palabra ' + (i + 1) + '/' + palabras.length;
    }
    var total = palabras.reduce(function (s, p) { return s + p.m; }, 0) * 60 / ppm;
    elPpm.textContent = ppm + ' ppm · ' + Math.round(total) + ' s';
    elPlay.textContent = jugando ? '❚❚ Pausa' : '▶ Play';
    capa.classList.toggle('jugando', jugando);
  }

  function pausa() { clearTimeout(reloj); jugando = false; pintar(); }

  function paso() {
    clearTimeout(reloj);
    if (i >= palabras.length) { jugando = false; marcar(); pintar(); return; }
    pintar();
    reloj = setTimeout(function () { i++; paso(); }, 60000 / ppm * palabras[i].m);
  }

  function play() {
    if (jugando) { pausa(); return; }
    if (i >= palabras.length) i = 0;
    jugando = true;
    paso();
  }

  function abrir(n) {
    clearTimeout(reloj);
    sec = n; i = 0; jugando = false;
    palabras = extraer(secciones[n]);
    capa.classList.add('abierta');
    document.documentElement.style.overflow = 'hidden';
    if (document.activeElement) document.activeElement.blur();
    pintar();
  }

  function salir() {
    pausa();
    capa.classList.remove('abierta');
    document.documentElement.style.overflow = '';
    if (document.fullscreenElement) document.exitFullscreen();
    secciones[sec].scrollIntoView({ block: 'center' });
  }

  function inicioFrase(desde) {
    var k = Math.max(0, Math.min(desde, palabras.length - 1));
    while (k > 0 && !palabras[k - 1].fin) k--;
    return k;
  }
  function saltar(dir) {
    if (dir < 0) {
      var a = i >= palabras.length ? inicioFrase(palabras.length - 1) : inicioFrase(i);
      i = (i < palabras.length && i - a < 3 && a > 0) ? inicioFrase(a - 1) : a;
    } else {
      var k = i;
      while (k < palabras.length && !palabras[k].fin) k++;
      i = Math.min(k + 1, palabras.length);
    }
    if (jugando) paso(); else pintar();
  }
  function velocidad(d) {
    ppm = Math.max(100, Math.min(1000, ppm + d));
    set(VEL, ppm);
    if (jugando) paso(); else pintar();
  }

  var hechas = get(HECHAS, {});
  var botones = secciones.map(function (s, n) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'rr-boton';
    b.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); abrir(n); });
    s.querySelector('summary').appendChild(b);
    return b;
  });
  function rotular() {
    botones.forEach(function (b, n) {
      b.textContent = (hechas[n] ? '✓ ' : '⚡ ') + (n + 1);
      b.classList.toggle('hecha', !!hechas[n]);
      b.setAttribute('aria-label', 'Lectura rápida de la sección ' + (n + 1));
    });
    var k = pendiente();
    lanzar.textContent = '⚡ Lectura rápida · sección ' + (k + 1) + ' de ' + secciones.length;
  }
  function pendiente() {
    for (var n = 0; n < secciones.length; n++) if (!hechas[n]) return n;
    return 0;
  }
  function marcar() { hechas[sec] = 1; set(HECHAS, hechas); rotular(); }

  var lanzar = document.createElement('button');
  lanzar.type = 'button';
  lanzar.className = 'rr-lanzar';
  lanzar.addEventListener('click', function () { abrir(pendiente()); });
  var barra = document.querySelector('.lx-barra');
  barra.parentNode.insertBefore(lanzar, barra.nextSibling);
  rotular();

  var ordenes = {
    play: play,
    menos: function () { velocidad(-25); },
    mas: function () { velocidad(25); },
    atras: function () { saltar(-1); },
    adelante: function () { saltar(1); },
    repetir: function () { pausa(); i = 0; pintar(); },
    anterior: function () { abrir((sec - 1 + secciones.length) % secciones.length); },
    siguiente: function () { abrir((sec + 1) % secciones.length); },
    pantalla: function () {
      if (document.fullscreenElement) document.exitFullscreen();
      else if (capa.requestFullscreen) capa.requestFullscreen();
    },
    salir: salir
  };
  capa.addEventListener('click', function (e) {
    var b = e.target.closest('button[data-rr]');
    if (b) { b.blur(); ordenes[b.dataset.rr](); } else play();
  });
  document.addEventListener('keydown', function (e) {
    if (!capa.classList.contains('abierta') || e.metaKey || e.ctrlKey || e.altKey) return;
    var que = { ' ': 'play', ArrowLeft: 'atras', ArrowRight: 'adelante', ArrowUp: 'mas', ArrowDown: 'menos',
                r: 'repetir', R: 'repetir', Escape: 'salir' }[e.key];
    if (e.key === '/') { e.preventDefault(); e.stopPropagation(); return; }
    if (!que) return;
    e.preventDefault();
    e.stopPropagation();
    ordenes[que]();
  }, true);
  document.addEventListener('visibilitychange', function () { if (document.hidden && jugando) pausa(); });
})();

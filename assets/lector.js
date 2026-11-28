/* Barra de lectura: abrir/cerrar, tamaño de letra y «estudiada» (se guarda en este navegador). */
(function () {
  var TAM = 'sib-lx-tam', LEIDAS = 'sib-lx-leidas';
  function get(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } }
  function set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }

  var tam = get(TAM, 17);
  function aplicarTam() { document.documentElement.style.setProperty('--lx', tam + 'px'); }
  aplicarTam();

  // #por-clase en la portada de la materia fuerza esa vista.
  if (location.hash === '#por-clase') {
    document.documentElement.dataset.view = 'clase';
    try { localStorage.setItem('apuntes-view-v2', 'clase'); } catch (e) {}
  }

  function pintar() {
    var leidas = get(LEIDAS, {});
    document.querySelectorAll('[data-lx="leida"]').forEach(function (b) {
      var si = !!leidas[b.dataset.pagina];
      b.classList.toggle('hecha', si);
      b.textContent = si ? '✓ Estudiada' : 'Marcar como estudiada';
    });
    document.querySelectorAll('a.clase-link').forEach(function (a) {
      a.classList.toggle('lx-hecha', !!leidas[a.getAttribute('href').replace('.html', '')]);
    });
    document.querySelectorAll('.lx-tema').forEach(function (d) {
      d.classList.toggle('lx-hecha', !!leidas[d.dataset.lxPagina]);
    });
  }

  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-lx]');
    if (!b) return;
    var que = b.dataset.lx;
    if (que === 'abrir' || que === 'cerrar') {
      document.querySelectorAll('.wrap details').forEach(function (d) { d.open = que === 'abrir'; });
    } else if (que === 'mas' || que === 'menos') {
      tam = Math.min(23, Math.max(14, tam + (que === 'mas' ? 1 : -1)));
      set(TAM, tam); aplicarTam();
    } else if (que === 'leida') {
      var l = get(LEIDAS, {});
      if (l[b.dataset.pagina]) delete l[b.dataset.pagina]; else l[b.dataset.pagina] = 1;
      set(LEIDAS, l); pintar();
    }
  });
  pintar();
})();

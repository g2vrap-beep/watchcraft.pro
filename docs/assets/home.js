// Главная: шапка, меню, разбор часов при скролле, появление блоков, отметки прочитанных глав.
(function () {
  var nav = document.getElementById('nav');
  var burger = document.getElementById('burger');
  var links = document.getElementById('links');
  var hint = document.getElementById('hint');
  var scrolly = document.querySelector('.scrolly');
  var layers = document.querySelectorAll('.watch .layer');
  var labels = document.querySelectorAll('.watch .lbl');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // меню на телефоне
  burger.addEventListener('click', function () {
    var open = links.classList.toggle('open');
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  links.addEventListener('click', function (e) {
    if (e.target.closest('a')) { links.classList.remove('open'); burger.setAttribute('aria-expanded', 'false'); }
  });

  // разбор часов: слой k уходит вверх на k * STEP (5 слоёв), вся стопка центрируется
  var BASE = { 0: 300, 1: 292, 2: 284, 3: 279, 4: 276 };   // центр слоя в собранном виде (координаты SVG)
  var STEP = 78;
  var target = 0, current = reduce ? 1 : 0;

  function progress() {
    var r = scrolly.getBoundingClientRect();
    var total = r.height - window.innerHeight;
    var p = total > 0 ? -r.top / total : 0;
    p = Math.min(1, Math.max(0, (p - 0.05) / 0.75));
    return p * p * (3 - 2 * p); // smoothstep
  }

  function render(p) {
    var shift = STEP * 2 * p;
    layers.forEach(function (g) {
      var k = +g.getAttribute('data-k');
      g.style.transform = 'translateY(' + (shift - k * STEP * p).toFixed(2) + 'px)';
    });
    labels.forEach(function (g) {
      var k = +g.getAttribute('data-k');
      var y = BASE[k] + shift - k * STEP * p;
      g.setAttribute('transform', 'translate(0 ' + y.toFixed(2) + ')');
      g.style.opacity = Math.max(0, (p - 0.35) / 0.5).toFixed(3);
    });
  }

  function onScroll() {
    nav.classList.toggle('solid', window.scrollY > 40);
    if (hint) hint.style.opacity = window.scrollY > 80 ? 0 : 1;
    target = reduce ? 1 : progress();
  }

  function loop() {
    current += (target - current) * 0.12;          // мягкая инерция
    if (Math.abs(target - current) < 0.0005) current = target;
    render(current);
    requestAnimationFrame(loop);
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll(); render(current); loop();

  // плавное появление блоков
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  // прочитанные главы (страницы глав пишут их в localStorage)
  try {
    var read = JSON.parse(localStorage.getItem('wc-read')) || {};
    document.querySelectorAll('.ch').forEach(function (c) { if (read[c.getAttribute('href')]) c.classList.add('done'); });
  } catch (e) {}
})();

/* Sidebar on a phone, and the "on this page" state while scrolling. */
(function () {
  var menu = document.getElementById('menu');
  var side = document.getElementById('side');
  var scrim = document.getElementById('scrim');
  function close() {
    if (!side) return;
    side.classList.remove('is-open');
    if (menu) menu.setAttribute('aria-expanded', 'false');
    if (scrim) scrim.hidden = true;
  }
  function toggle() {
    if (!side) return;
    var open = side.classList.toggle('is-open');
    if (menu) menu.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (scrim) scrim.hidden = !open;
  }
  if (menu) menu.addEventListener('click', toggle);
  if (scrim) scrim.addEventListener('click', close);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });

  var links = [].slice.call(document.querySelectorAll('.toc-link'));
  if (links.length) links[0].classList.add('is-active');
  if (!links.length || !('IntersectionObserver' in window)) return;
  var byId = {};
  links.forEach(function (a) {
    var id = a.getAttribute('href').slice(1);
    byId[id] = a;
  });
  var seen = {};
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      seen[en.target.id] = en.isIntersecting ? en.intersectionRatio : 0;
    });
    var best = null, bestRatio = 0;
    Object.keys(seen).forEach(function (id) {
      if (seen[id] > bestRatio) { bestRatio = seen[id]; best = id; }
    });
    if (!best) return;
    links.forEach(function (a) { a.classList.remove('is-active'); });
    var target = byId[best];
    if (!target) return;
    target.classList.add('is-active');
    [].slice.call(document.querySelectorAll('.toc-link')).forEach(function (a) {
      if (a.getAttribute('href') === target.getAttribute('href')) a.classList.add('is-active');
    });
  }, { rootMargin: '-80px 0px -60% 0px', threshold: [0, 0.25, 0.6, 1] });
  Object.keys(byId).forEach(function (id) {
    var el = document.getElementById(id);
    if (el) io.observe(el);
  });
})();

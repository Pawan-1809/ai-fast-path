/* Copy buttons for the code blocks. No framework, no inline script. */
(function () {
  function legacyCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.top = '-1000px';
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }

  function flash(btn, ok) {
    var label = btn.getAttribute('data-label') || btn.textContent;
    btn.setAttribute('data-label', label);
    btn.textContent = ok ? 'Copied' : 'Press Ctrl+C';
    btn.setAttribute('data-copied', ok ? '1' : '0');
    clearTimeout(btn._t);
    btn._t = setTimeout(function () {
      btn.textContent = label;
      btn.removeAttribute('data-copied');
    }, 1600);
  }

  document.querySelectorAll('.code').forEach(function (block) {
    var pre = block.querySelector('pre');
    if (!pre) return;
    var btn = block.querySelector('.copy');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var text = pre.innerText.replace(/\n+$/, '\n');
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(
          function () { flash(btn, true); },
          function () { flash(btn, legacyCopy(text)); }
        );
      } else {
        flash(btn, legacyCopy(text));
      }
    });
  });
})();

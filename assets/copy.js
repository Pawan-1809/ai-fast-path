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
    btn.textContent = ok ? 'Copied' : 'Copy failed';
    btn.setAttribute('data-copied', ok ? '1' : '0');
    clearTimeout(btn._t);
    btn._t = setTimeout(function () {
      btn.textContent = label;
      btn.removeAttribute('data-copied');
    }, 1600);
  }

  function copy(text, btn) {
    var settled = false;
    function finish(ok) {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      flash(btn, ok);
    }
    /* if the clipboard promise never settles (some browsers, no user activation),
       fall back after a moment so the button always answers the click */
    var timer = setTimeout(function () { finish(legacyCopy(text)); }, 700);
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(
        function () { finish(true); },
        function () { finish(legacyCopy(text)); }
      );
    } else {
      finish(legacyCopy(text));
    }
  }

  document.querySelectorAll('.code').forEach(function (block) {
    var pre = block.querySelector('pre');
    var btn = block.querySelector('.copy');
    if (!pre || !btn) return;
    btn.addEventListener('click', function () {
      copy(pre.innerText.replace(/\n+$/, '\n'), btn);
    });
  });
})();

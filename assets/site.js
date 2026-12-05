(function () {
  // Reading-progress bar + back-to-top button
  var bar = document.getElementById('progress');
  var topBtn = document.getElementById('to-top');
  function onScroll() {
    var h = document.documentElement;
    var max = h.scrollHeight - h.clientHeight;
    bar.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0) + '%';
    topBtn.classList.toggle('show', h.scrollTop > 900);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  topBtn.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });

  // Show / hide all code cells
  var toggle = document.getElementById('toggle-code');
  toggle.addEventListener('click', function () {
    var open = toggle.getAttribute('aria-pressed') !== 'true';
    toggle.setAttribute('aria-pressed', String(open));
    toggle.textContent = open ? 'Hide all code' : 'Show all code';
    document.querySelectorAll('details.code').forEach(function (d) { d.open = open; });
  });

  // Highlight the current section in the contents list
  var items = Array.prototype.slice.call(document.querySelectorAll('.toc-item'));
  var sections = items.map(function (li) { return document.getElementById(li.dataset.target); });
  function spy() {
    var current = 0;
    sections.forEach(function (s, i) {
      if (s && s.getBoundingClientRect().top <= 140) current = i;
    });
    items.forEach(function (li, i) { li.classList.toggle('active', i === current); });
  }
  window.addEventListener('scroll', spy, { passive: true });
  spy();

  // Collapse the contents list by default on small screens
  if (window.matchMedia('(max-width: 960px)').matches) {
    document.getElementById('toc-details').open = false;
  }
})();

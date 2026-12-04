/* Price list helper: tab highlighting, scroll reveal, progress bar, price count-up. */
(function () {
  'use strict';

  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hasIO = 'IntersectionObserver' in window;

  // ---- Tabs: highlight the section in view ----
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.tab'));
  function setActive(id) {
    tabs.forEach(function (t) {
      var on = t.getAttribute('data-target') === id;
      t.classList.toggle('is-active', on);
      if (on) t.setAttribute('aria-current', 'true'); else t.removeAttribute('aria-current');
    });
  }
  if (hasIO) {
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) setActive(en.target.id); });
    }, { rootMargin: '-30% 0px -60% 0px' });
    document.querySelectorAll('.cat').forEach(function (s) { spy.observe(s); });
  }

  if (reduce) return;

  // ---- Scroll progress bar ----
  var bar = document.getElementById('progress');
  if (bar) {
    var ticking = false;
    var update = function () {
      var h = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.transform = 'scaleX(' + (h > 0 ? Math.min(window.scrollY / h, 1) : 0) + ')';
      ticking = false;
    };
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; requestAnimationFrame(update); }
    }, { passive: true });
    update();
  }

  if (!hasIO) return;

  // ---- Price count-up (final value stays in the HTML; this is cosmetic) ----
  function countUp(priceEl) {
    var num = priceEl.querySelector('.num');
    if (!num) return;
    var final = num.textContent, target = parseFloat(final);
    if (!isFinite(target)) return;
    var dur = 1100, start = null;
    priceEl.classList.add('is-counting');
    function frame(ts) {
      if (start === null) start = ts;
      var p = Math.min((ts - start) / dur, 1);
      num.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(frame);
      else { num.textContent = final; priceEl.classList.remove('is-counting'); }
    }
    requestAnimationFrame(frame);
  }

  // ---- Reveal on scroll (progressive: everything is visible without JS) ----
  document.documentElement.classList.add('js');
  document.querySelectorAll('.cat').forEach(function (cat) {
    cat.querySelectorAll('.row').forEach(function (row, i) { row.style.setProperty('--i', i); });
  });

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      var el = en.target;
      el.classList.add('is-in');
      io.unobserve(el);
      if (el.classList.contains('cat')) {
        el.querySelectorAll('.row').forEach(function (row, i) {
          setTimeout(function () { countUp(row.querySelector('.price')); }, 350 + i * 70);
        });
      }
    });
  }, { rootMargin: '0px 0px -10% 0px', threshold: 0.06 });

  document.querySelectorAll('.cat, .site-footer').forEach(function (el) { io.observe(el); });
})();

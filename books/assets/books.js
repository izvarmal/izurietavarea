(function () {
  var shop = document.getElementById('shop'), btns = [].slice.call(document.querySelectorAll('[data-fix]'));
  var main = document.querySelector('.status b'), tip = document.querySelector('.status span'), reset = document.querySelector('.reset'), M = window.BOOKS;
  function draw(b) {
    var n = btns.filter(function (x) { return x.getAttribute('aria-pressed') === 'true'; }).length;
    main.textContent = n === 5 ? M.done : n ? M.count.replace('{n}', n) : M.start;
    tip.textContent = b && n && n < 5 && b.getAttribute('aria-pressed') === 'true' ? b.dataset.tip : '';
    reset.hidden = !n;
  }
  btns.forEach(function (b) {
    b.addEventListener('click', function () {
      var on = b.getAttribute('aria-pressed') !== 'true';
      b.setAttribute('aria-pressed', on); shop.classList.toggle('fx-' + b.dataset.fix, on); draw(b);
    });
  });
  reset.addEventListener('click', function () {
    btns.forEach(function (b) { b.setAttribute('aria-pressed', 'false'); shop.classList.remove('fx-' + b.dataset.fix); });
    btns[0].focus(); draw();
  });
  // Phone buy bar: only between sections that have no buy button of their own on screen.
  var bar = document.querySelector('.bar');
  if ('IntersectionObserver' in window) {
    var seen = new Set(), past = false;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) {
        x.isIntersecting ? seen.add(x.target) : seen.delete(x.target);
      });
      past = window.scrollY > 500;
      var on = past && !seen.size; bar.classList.toggle('on', on); bar.inert = !on;
    });
    document.querySelectorAll('.hero, .test, .pick, .end, .foot').forEach(function (s) { io.observe(s); });
  }
})();

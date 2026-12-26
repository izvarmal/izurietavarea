(function () {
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
    document.querySelectorAll('.hero, .pick, .end, .foot').forEach(function (s) { io.observe(s); });
  }
})();

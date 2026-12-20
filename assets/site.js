/* promotion.rubiworkshop.com
   1. Status chip: shows the days left (D-n) for promotions with an end date, Korea time.
   2. Promotions whose end date has passed are hidden, even if the page has not been rebuilt yet.
   3. GA4 events: promo_click (button and index clicks), promo_view (banner scrolled into view). */
(function(){
  var DAY = 86400000;
  // Today in Korea (UTC+9), as a date string YYYY-MM-DD
  function kstToday(){
    var d = new Date(Date.now() + 9 * 3600000);
    return d.toISOString().slice(0, 10);
  }
  function daysLeft(end, today){
    return Math.round((Date.parse(end + 'T00:00:00Z') - Date.parse(today + 'T00:00:00Z')) / DAY);
  }
  var today = kstToday();

  document.querySelectorAll('[data-end]').forEach(function(el){
    var end = el.getAttribute('data-end');
    if (!end) return;
    var left = daysLeft(end, today);
    if (left < 0) {
      el.hidden = true;
      var id = el.id;
      if (id) document.querySelectorAll('[data-for="' + id + '"]').forEach(function(x){ x.hidden = true; });
      return;
    }
    var chip = el.querySelector('.st');
    if (chip) {
      chip.textContent = (left === 0 ? '오늘 마감' : 'D-' + left) + ', ' + chip.getAttribute('data-label');
      if (left <= 7) chip.classList.add('soon');
    }
  });

  // Empty state when every promotion is hidden
  var list = document.querySelector('.banners');
  if (list && !list.querySelector('.bn:not([hidden])')) {
    var e = list.querySelector('.empty');
    if (e) e.hidden = false;
  }

  function ga(name, params){
    if (typeof gtag === 'function') gtag('event', name, params || {});
  }
  document.addEventListener('click', function(ev){
    var a = ev.target.closest('[data-promo]');
    if (!a) return;
    ga('promo_click', { promo: a.getAttribute('data-promo'), label: (a.textContent || '').trim() });
  });
  if ('IntersectionObserver' in window) {
    var seen = {};
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if (en.isIntersecting && !seen[en.target.id]) {
          seen[en.target.id] = 1;
          ga('promo_view', { promo: en.target.id });
        }
      });
    }, { threshold: 0.4 });
    document.querySelectorAll('.bn').forEach(function(b){ io.observe(b); });
  }
})();

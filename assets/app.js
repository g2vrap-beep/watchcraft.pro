// Меню глав на телефоне, прогресс чтения и галочки упражнений (хранятся в браузере читателя).
(function () {
  var store = {
    get: function (k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };

  var btn = document.getElementById('menuBtn');
  var side = document.getElementById('sidebar');
  if (btn && side) {
    btn.addEventListener('click', function () { side.classList.toggle('open'); });
    side.addEventListener('click', function (e) { if (e.target.closest('a')) side.classList.remove('open'); });
  }

  var page = document.body.getAttribute('data-page');
  var read = store.get('wc-read') || {};
  if (page && page !== 'home') { read[location.pathname.split('/').pop()] = true; store.set('wc-read', read); }

  document.querySelectorAll('.card').forEach(function (c) {
    if (read[c.getAttribute('href')]) c.classList.add('done');
  });

  var tasks = store.get('wc-tasks') || {};
  document.querySelectorAll('input[data-task]').forEach(function (box) {
    var key = page + ':' + box.getAttribute('data-task');
    box.checked = !!tasks[key];
    box.addEventListener('change', function () { tasks[key] = box.checked; store.set('wc-tasks', tasks); });
  });
})();

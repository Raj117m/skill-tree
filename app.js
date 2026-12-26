fetch('tree.json?t=' + Math.floor(Date.now() / 6e4)).then(r => r.json()).then(({ areas, items }) => {
  const $ = s => document.querySelector(s), wide = matchMedia('(min-aspect-ratio: 1/1)'), still = matchMedia('(prefers-reduced-motion: reduce)').matches, day = s => new Date(s + 'T00:00').toLocaleDateString('en-IN', { day: 'numeric', month: 'long' });
  // where each cell body sits in the photograph, tall and wide
  const AT = { safe: [[16, 28.3], [25.4, 27.6]], reel: [[81, 32], [57.6, 27]], flow: [[17, 56.2], [88.5, 32]], soft: [[79.5, 56.2], [52.1, 76.5]], mind: [[20.6, 83.6], [25.1, 72]], sell: [[79, 84.5], [86.2, 77]] };
  const order = items.map((it, i) => ({ ...it, i })).sort((a, b) => a.on < b.on ? -1 : a.on > b.on ? 1 : a.i - b.i), last = order[order.length - 1], T = $('#tissue'), area = id => areas.find(a => a.id === id), spot = id => AT[id][wide.matches ? 1 : 0];
  let timer = null, home = 0;

  function light(id, r = wide.matches ? 27 : 36) { const [x, y] = spot(id); T.style.setProperty('--x', x + '%'); T.style.setProperty('--y', y + '%'); T.style.setProperty('--r', r + '%'); document.querySelectorAll('.cell').forEach(c => c.classList.toggle('new', c.dataset.id === id)); }
  function news(it, now) { $('#news').innerHTML = `<b>${it.n}</b>${now ? 'Newest, in' : 'Learned in'} ${area(it.a).name}`; }
  function counts(list) { areas.forEach(a => { const c = $(`.cell[data-id=${a.id}] small`), n = list.filter(i => i.a === a.id).length; c.textContent = n === 1 ? '1 skill' : n + ' skills'; }); }
  function rest() { clearInterval(timer); timer = null; $('#replay').textContent = 'Watch it learn'; light(last.a); news(last, true); counts(items); }

  areas.forEach(a => { const b = document.createElement('button'); b.className = 'cell'; b.dataset.id = a.id; b.innerHTML = `<span>${a.name}<small></small></span>`; b.onclick = () => { location.hash = a.id; }; $('#cells').append(b); });
  function place() { document.querySelectorAll('.cell').forEach(c => { const [x, y] = spot(c.dataset.id); c.style.left = x + '%'; c.style.top = y + '%'; c.classList.toggle('low', y > 70); c.classList.toggle('l', !wide.matches && x < 50); c.classList.toggle('r', !wide.matches && x > 50); }); if (!timer) light(last.a); }

  $('#replay').onclick = () => { if (timer) return rest(); let i = 0; $('#replay').textContent = 'Stop'; counts([]); const step = () => { if (i >= order.length) return rest(); const it = order[i++]; light(it.a, (wide.matches ? 17 : 24) + Math.min(12, order.slice(0, i).filter(q => q.a === it.a).length)); news(it); counts(order.slice(0, i)); }; step(); timer = setInterval(step, still ? 900 : 420); };

  function show(id) {
    const a = area(id), F = $('#field'), B = $('#branch');
    if (!a) { B.hidden = true; F.hidden = false; void F.offsetWidth; document.body.classList.remove('away'); scrollTo(0, home); rest(); return; }
    clearInterval(timer); timer = null; const [x, y] = spot(id); T.style.setProperty('--ox', x + '%'); T.style.setProperty('--oy', y + '%'); light(id); document.body.classList.add('away');
    $('#name').textContent = a.name; $('#about').textContent = a.line + '.'; const list = order.filter(i => i.a === id).reverse(); $('#spines').innerHTML = list.map(i => `<li class="${i.used ? '' : 'wait'} ${i.i === last.i ? 'new' : ''}"><h3>${i.n}</h3><p>${i.d}</p><small>${day(i.on)}${i.used ? '' : ', not used yet'}</small></li>`).join('');
    setTimeout(() => { if (location.hash.slice(1) !== id) return; F.hidden = true; B.hidden = false; scrollTo(0, 0); $('#name').focus({ preventScroll: true }); const L = B.querySelector('.strip'); L.style.setProperty('--d', '0px'); void L.offsetWidth; const newest = list.filter(i => i.on === last.on).length, li = $('#spines').children[Math.max(0, newest - 1)]; L.style.setProperty('--d', (newest ? li.offsetTop + li.offsetHeight + 60 : 60) + 'px'); }, still ? 0 : 620);
  }
  addEventListener('hashchange', () => show(location.hash.slice(1))); $('#back').onclick = () => { location.hash = ''; }; addEventListener('keydown', e => { if (e.code === 'Escape' && location.hash) location.hash = ''; }); wide.addEventListener('change', place);
  $('#count').textContent = `${items.length} skills on six cells. The lit one just learned something.`; place(); rest(); T.style.setProperty('--r', '0%'); setTimeout(() => light(last.a), 350); if (area(location.hash.slice(1))) show(location.hash.slice(1));
}).catch(() => { document.querySelector('#count').textContent = 'The neurons did not load. Please refresh.'; });

document.body.classList.remove('no-js');
requestAnimationFrame(() => setTimeout(() => document.body.classList.add('loaded'), 60));
document.getElementById('ano').textContent = new Date().getFullYear();

// palavras do título entram em sequência
document.querySelectorAll('.hero h1 .w>span').forEach((s, i) => s.style.transitionDelay = (0.15 + i * 0.07) + 's');

// header + barra de progresso + parallax
const header = document.querySelector('header'), bar = document.querySelector('.progress');
const par = document.querySelectorAll('[data-parallax]');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
function onScroll(){
  const y = scrollY, h = document.documentElement.scrollHeight - innerHeight;
  header.classList.toggle('scrolled', y > 10);
  bar.style.transform = `scaleX(${h > 0 ? y / h : 0})`;
  if (!reduce && innerWidth > 700) par.forEach(el => el.style.translate = `0 ${y * el.dataset.parallax}px`);
  else par.forEach(el => el.style.translate = '');
}
addEventListener('scroll', onScroll, {passive:true}); onScroll();

// menu mobile
const toggle = document.querySelector('.menu-toggle'), menu = document.getElementById('menu');
toggle.addEventListener('click', () => {
  const open = menu.classList.toggle('open');
  toggle.classList.toggle('open', open);
  toggle.setAttribute('aria-expanded', open);
  document.body.classList.toggle('menu-open', open);
});
menu.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
  menu.classList.remove('open'); toggle.classList.remove('open'); toggle.setAttribute('aria-expanded', false);
  document.body.classList.remove('menu-open');
}));

// WhatsApp
const wa = document.getElementById('wa'), waBtn = wa.querySelector('.wa-btn');
waBtn.addEventListener('click', e => { e.stopPropagation(); waBtn.setAttribute('aria-expanded', wa.classList.toggle('open')); });
document.addEventListener('click', () => { wa.classList.remove('open'); waBtn.setAttribute('aria-expanded', false); });

// revelar ao rolar (com escalonamento entre irmãos)
const io = new IntersectionObserver(entries => entries.forEach(e => {
  if (!e.isIntersecting) return;
  const sib = [...e.target.parentElement.children].filter(c => c.classList.contains('reveal'));
  e.target.style.transitionDelay = Math.max(0, sib.indexOf(e.target)) * 90 + 'ms';
  e.target.classList.add('in'); io.unobserve(e.target);
  setTimeout(() => e.target.style.transitionDelay = '', 1400);
}), {threshold:.12, rootMargin:'0px 0px -40px 0px'});
document.querySelectorAll('.reveal').forEach(el => io.observe(el));

// efeitos de cursor só em dispositivos com mouse
if (matchMedia('(hover:hover) and (pointer:fine)').matches && !reduce) {
  // inclinação 3D + brilho nos cards
  document.querySelectorAll('.tilt').forEach(c => {
    c.addEventListener('mousemove', e => {
      const r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      c.style.setProperty('--mx', x * 100 + '%'); c.style.setProperty('--my', y * 100 + '%');
      c.style.transform = `rotateY(${(x - .5) * 10}deg) rotateX(${(.5 - y) * 10}deg) translateY(-6px)`;
    });
    c.addEventListener('mouseleave', () => c.style.transform = '');
  });
  // borda luminosa que segue o mouse nas clínicas
  document.querySelectorAll('.glow').forEach(c => c.addEventListener('mousemove', e => {
    const r = c.getBoundingClientRect();
    c.style.setProperty('--mx', e.clientX - r.left + 'px'); c.style.setProperty('--my', e.clientY - r.top + 'px');
  }));
  // botões magnéticos
  document.querySelectorAll('.magnetic').forEach(b => {
    b.addEventListener('mousemove', e => {
      const r = b.getBoundingClientRect();
      b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * .25}px, ${(e.clientY - r.top - r.height / 2) * .35}px)`;
    });
    b.addEventListener('mouseleave', () => b.style.transform = '');
  });
}

// filtro de artigos
document.querySelectorAll('.filters .chip').forEach(chip => chip.addEventListener('click', () => {
  document.querySelectorAll('.filters .chip').forEach(c => c.classList.toggle('active', c === chip));
  const f = chip.dataset.filter;
  document.querySelectorAll('.posts-all .post').forEach(p => p.classList.toggle('hide', f !== 'all' && !p.dataset.cat.includes(f)));
}));

// destaque da seção atual na navegação de tratamentos
const tabLinks = document.querySelectorAll('.tabs-nav a');
if (tabLinks.length) {
  const spy = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting) tabLinks.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id));
  }), {rootMargin: '-45% 0px -50% 0px'});
  document.querySelectorAll('.treat').forEach(s => spy.observe(s));
}

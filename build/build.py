"""Gera as páginas estáticas do site do Centro Odontológico Danilo Marega.

Uso:  python build/build.py
Lê build/pages/*.html (corpo de cada página), build/posts.json (artigos)
e grava os .html prontos na raiz do projeto (e em artigos/).
Nos arquivos de página, {R} vira o caminho até a raiz ("" ou "../").
"""
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / 'build'

SITE = 'Centro Odontológico Danilo Marega'
WA_ASA = 'https://api.whatsapp.com/send?phone=5561998706064'
WA_GAMA = 'https://api.whatsapp.com/send?phone=5561998126064'

NAV = [
    ('index.html', 'Home', 'home'),
    ('sobre.html', 'Sobre', 'sobre'),
    ('clinicas.html', 'Nossas Clínicas', 'clinicas'),
    ('tratamentos.html', 'Tratamentos', 'tratamentos'),
    ('artigos.html', 'Artigos', 'artigos'),
    ('arquivos.html', 'Arquivos', 'arquivos'),
]

ICON = {
    'fb': '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M14 8.5V6.6c0-.9.6-1.1 1-1.1h2.6V1.6L14 1.6C10.1 1.6 9.2 4.5 9.2 6.4v2.1H6.9v4h2.3V22.4H14V12.5h3.2l.4-4H14z"/></svg>',
    'ig': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>',
    'wa': '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5 2.5 1 3 .8 3.6.8.6-.1 1.8-.7 2-1.5.2-.7.2-1.3.2-1.5-.1-.1-.3-.2-.6-.3zM12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2z"/></svg>',
    'pin': '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 21s-7-4.5-7-11a7 7 0 0 1 14 0c0 6.5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>',
    'building': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 21h18M5 21V7l7-4 7 4v14M9 9h1M14 9h1M9 13h1M14 13h1M10 21v-4h4v4"/></svg>',
    'phone': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>',
    'arrow': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    'mail': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="4" width="20" height="16" rx="3"/><path d="m3 6 9 7 9-7"/></svg>',
    'doc': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M9 13h6M9 17h6"/></svg>',
    'lock': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>',
}

CLINICS = [
    dict(id='asa-norte', kicker='Brasília · DF', name='Clínica da <b>Asa Norte</b>', end='Brasília Shopping, Torre Sul, Sala 614',
         tel='61 3326-8700', tel_href='tel:+556133268700', wa='61 9 9870-6064', wa_href=WA_ASA,
         map='https://www.google.com/maps/search/?api=1&query=Centro+Odontologico+Danilo+Marega+Brasilia+Shopping',
         embed='https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3839.327892553079!2d-47.89100788555507!3d-15.786655426969352!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x935a3b5b837fe4b1%3A0xcf68abe9d7451247!2sCentro%20Odontologico%20Danilo%20Marega!5e0!3m2!1spt-BR!2sbr!4v1580063073139!5m2!1spt-BR!2sbr'),
    dict(id='gama', kicker='Gama · DF', name='Clínica do <b>Gama</b>', end='Alternativo Center, Sala 107 – Setor Central do Gama',
         tel='61 3384-0450', tel_href='tel:+556133840450', wa='61 9 9812-6064', wa_href=WA_GAMA,
         map='https://www.google.com/maps/search/?api=1&query=Centro+Odontologico+Danilo+Marega+Gama',
         embed='https://www.google.com/maps/embed?pb=!1m14!1m8!1m3!1d15339.58944048809!2d-48.0679507!3d-16.0188577!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x0%3A0xc272b990fe7bdb61!2sCentro%20Odontologico%20Danilo%20Marega%20-%20Gama!5e0!3m2!1spt-BR!2sbr!4v1580063034465!5m2!1spt-BR!2sbr'),
]


def clinic_card(c, with_map=False):
    m = (f'<div class="map"><iframe src="{c["embed"]}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" '
         f'title="Mapa – {re.sub("<[^>]+>", "", c["name"])}" allowfullscreen></iframe></div>') if with_map else ''
    return f'''<article class="clinic reveal glow" id="{c["id"]}">
          <div class="clinic-top">
            <div><span class="kicker">{c["kicker"]}</span><h3>{c["name"]}</h3></div>
            <div class="pin">{ICON["pin"]}</div>
          </div>
          {m}
          <ul class="info">
            <li>{ICON["building"]}<span>{c["end"]}</span></li>
            <li>{ICON["phone"]}<span>Telefone Fixo: <a href="{c["tel_href"]}">{c["tel"]}</a></span></li>
            <li>{ICON["wa"]}<span>WhatsApp: <a href="{c["wa_href"]}" target="_blank" rel="noopener">{c["wa"]}</a></span></li>
          </ul>
          <div class="actions">
            <a class="btn btn-primary" href="{c["wa_href"]}" target="_blank" rel="noopener">Agendar pelo WhatsApp</a>
            <a class="btn btn-ghost" href="{c["map"]}" target="_blank" rel="noopener">Como chegar</a>
          </div>
        </article>'''


def atendimento(with_map=False, title_tag='h2'):
    cards = '\n        '.join(clinic_card(c, with_map) for c in CLINICS)
    return f'''<section id="atendimento">
    <div class="wrap">
      <div class="sec-head">
        <div class="reveal">
          <span class="eyebrow"><i></i>Nossas Clínicas</span>
          <{title_tag} class="h2"><b>Atendimento</b></{title_tag}>
        </div>
        <p class="lead reveal">Escolha uma de nossas clínicas e agende já sua consulta.</p>
      </div>
      <div class="clinics">
        {cards}
      </div>
      <p class="mail-strip reveal">Prefere e-mail? <a href="mailto:contato@danilomarega.com">contato@danilomarega.com</a></p>
    </div>
  </section>'''


def page_hero(title_html, eyebrow, lead, img, crumbs):
    crumb = ' <span>/</span> '.join(f'<a href="{h}">{t}</a>' if h else f'<span aria-current="page">{t}</span>' for h, t in crumbs)
    lead_html = f'<p class="lead reveal">{lead}</p>' if lead else ''
    return f'''<section class="page-hero">
    <div class="ph-bg" style="background-image:url('{img}')" data-parallax="0.25"></div>
    <div class="wrap">
      <nav class="crumbs reveal" aria-label="Você está em">{crumb}</nav>
      <span class="eyebrow light reveal"><i></i>{eyebrow}</span>
      <h1 class="reveal">{title_html}</h1>
      {lead_html}
    </div>
  </section>'''


def layout(R, active, title, desc, body, og_img='assets/img/header-tratamentos.webp'):
    act = ' class="active" aria-current="page"'
    nav = '\n      '.join(
        f'<li><a href="{R}{h}"{act if k == active else ""}>{t}</a></li>' for h, t, k in NAV)
    fnav = '\n          '.join(f'<li><a href="{R}{h}">{t}</a></li>' for h, t, k in NAV)
    full_title = f'{title} | {SITE}' if title else f'{SITE} | Asa Norte e Gama – DF'
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#20a550">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{R}{og_img}">
<meta property="og:locale" content="pt_BR">
<link rel="icon" href="{R}assets/dente.svg" type="image/svg+xml">
<link rel="icon" href="{R}assets/favicon.png" sizes="150x150">
<link rel="apple-touch-icon" href="{R}assets/favicon.png">
<link rel="preload" href="{R}assets/fonts/urbanist-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{R}assets/fonts.css">
<link rel="stylesheet" href="{R}assets/site.css">
</head>
<body class="no-js">
<div class="progress" aria-hidden="true"></div>

<header id="top">
  <div class="wrap nav">
    <a href="{R}index.html" class="logo" aria-label="{SITE} – início"><img src="{R}assets/logo.png" alt="{SITE}" width="131" height="66"></a>
    <ul id="menu">
      {nav}
      <li class="menu-cta"><a href="{R}clinicas.html" class="btn btn-primary">Agendar Consulta</a></li>
      <li class="menu-social">
        <a href="https://www.facebook.com/centroodontologicodanilomarega" target="_blank" rel="noopener" aria-label="Facebook">{ICON["fb"]}</a>
        <a href="https://www.instagram.com/centroodontologicodanilomarega/" target="_blank" rel="noopener" aria-label="Instagram">{ICON["ig"]}</a>
      </li>
    </ul>
    <div class="nav-right">
      <div class="social">
        <a href="https://www.facebook.com/centroodontologicodanilomarega" target="_blank" rel="noopener" aria-label="Facebook">{ICON["fb"]}</a>
        <a href="https://www.instagram.com/centroodontologicodanilomarega/" target="_blank" rel="noopener" aria-label="Instagram">{ICON["ig"]}</a>
      </div>
      <a href="{R}clinicas.html" class="btn btn-primary magnetic">Agendar Consulta</a>
      <button class="menu-toggle" aria-label="Abrir menu" aria-controls="menu" aria-expanded="false"><span></span><span></span><span></span></button>
    </div>
  </div>
</header>

<main>
{body}

  <div class="cta">
    <div class="wrap">
      <div class="cta-box reveal">
        <img class="deco" src="{R}assets/dente.svg" alt="" aria-hidden="true">
        <h2>Cuide do seu sorriso. <b>Agende já sua consulta.</b></h2>
        <a href="{R}clinicas.html" class="btn magnetic">Marcar consulta agora {ICON["arrow"]}</a>
      </div>
    </div>
  </div>
</main>

<footer>
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <span class="foot-logo"><img src="{R}assets/logo.png" alt="{SITE}" width="111" height="56"></span>
        <p>Apaixonado por ajudar a cuidar de seus dentes.</p>
        <div class="social" style="margin-top:1rem">
          <a href="https://www.facebook.com/centroodontologicodanilomarega" target="_blank" rel="noopener" aria-label="Facebook">{ICON["fb"]}</a>
          <a href="https://www.instagram.com/centroodontologicodanilomarega/" target="_blank" rel="noopener" aria-label="Instagram">{ICON["ig"]}</a>
        </div>
      </div>
      <div>
        <h4>Navegação</h4>
        <ul>
          {fnav}
        </ul>
      </div>
      <div>
        <h4>Asa Norte</h4>
        <ul>
          <li>Brasília Shopping, Torre Sul, Sala 614</li>
          <li><a href="tel:+556133268700">61 3326-8700</a></li>
          <li><a href="{WA_ASA}" target="_blank" rel="noopener">WhatsApp 61 9 9870-6064</a></li>
        </ul>
      </div>
      <div>
        <h4>Gama</h4>
        <ul>
          <li>Alternativo Center, Sala 107 – Setor Central do Gama</li>
          <li><a href="tel:+556133840450">61 3384-0450</a></li>
          <li><a href="{WA_GAMA}" target="_blank" rel="noopener">WhatsApp 61 9 9812-6064</a></li>
        </ul>
      </div>
    </div>
    <div class="copy">
      <span>© <span id="ano">2026</span> {SITE}. Todos os direitos reservados.</span>
      <a href="mailto:contato@danilomarega.com">contato@danilomarega.com</a>
      <span class="dev">Desenvolvido por <a href="https://www.ontrackagenciadigital.com.br/" target="_blank" rel="noopener">OnTrack</a></span>
    </div>
  </div>
</footer>

<div class="wa" id="wa">
  <div class="wa-menu" role="menu">
    <p>Fale com a clínica mais próxima:</p>
    <a href="{WA_ASA}" target="_blank" rel="noopener">Asa Norte <small>61 9 9870-6064</small></a>
    <a href="{WA_GAMA}" target="_blank" rel="noopener">Gama <small>61 9 9812-6064</small></a>
  </div>
  <button class="wa-btn" aria-label="Falar pelo WhatsApp" aria-expanded="false">{ICON["wa"]}</button>
</div>

<script src="{R}assets/site.js"></script>
</body>
</html>
'''


# ---------- artigos ----------
OLD = 'https://danilomarega.com.br/'
POST_COVER = {
    'saude-bucal-do-adulto': 'assets/img/art-adulto.webp',
    'saude-bucal-12-a-21-anos': 'assets/img/art-12a21.webp',
    'saude-bucal-6-a-12-anos': 'assets/img/art-6a12.webp',
    'saude-bucal-0-a-6-anos': 'assets/img/art-0a6.webp',
    'saude-bucal-em-evidencia': 'assets/saude-bucal.webp',
    'problemas-oclusais-e-ortopedia-funcional-dos-maxilares': 'assets/img/ortodontia-modelo.webp',
    'ortopedia-funcional-dos-maxilares-e-disfuncao-temporomandibular': 'assets/dtm.webp',
}
POST_CAT = {
    'saude-bucal-do-adulto': 'Saúde Bucal', 'saude-bucal-12-a-21-anos': 'Saúde Bucal',
    'saude-bucal-6-a-12-anos': 'Saúde Bucal', 'saude-bucal-0-a-6-anos': 'Saúde Bucal',
    'saude-bucal-em-evidencia': 'Saúde Bucal',
    'problemas-oclusais-e-ortopedia-funcional-dos-maxilares': 'Ortopedia Funcional',
    'ortopedia-funcional-dos-maxilares-e-disfuncao-temporomandibular': 'Ortopedia Funcional · DTM',
}
MESES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()


def fix_body(p, imgmap, R):
    b = p['body']
    b = re.sub(r'^<p>\s*<h2>.*?</h2>\s*', '', b, flags=re.S)          # título duplicado
    b = re.sub(r'<i>\s*</i>', '', b)
    b = re.sub(r'<li><p>(.*?)</p>\s*</li>', r'<li>\1</li>', b, flags=re.S)
    # imagens: arquivo local + legenda; remove o link em volta
    def img(m):
        src = html.unescape(m.group(1))
        local = imgmap.get(src)
        if not local:
            return ''
        return f'<figure class="reveal"><img src="{R}assets/artigos/{local}" alt="" loading="lazy"></figure>'
    b = re.sub(r'<a href="[^"]*">\s*(<img[^>]*>)\s*</a>', r'\1', b)
    b = re.sub(r'<img src="([^"]+)"[^>]*>', img, b)
    # listas com marcador "•" ou "–" viram <ul>
    lines = b.split('\n')
    out, buf = [], []
    for ln in lines:
        m = re.match(r'^<p>\s*[•–-]\s*(.*)</p>$', ln.strip(), flags=re.S)
        if m:
            buf.append(f'<li>{m.group(1)}</li>')
            continue
        if buf:
            out.append('<ul class="bullets">' + ''.join(buf) + '</ul>'); buf = []
        out.append(ln)
    if buf:
        out.append('<ul class="bullets">' + ''.join(buf) + '</ul>')
    b = '\n'.join(out)
    # links internos do site antigo -> páginas novas
    def link(m):
        url = html.unescape(m.group(1))
        if url.startswith(OLD):
            slug = url[len(OLD):].strip('/')
            if slug in POST_COVER:
                return f'href="{R}artigos/{slug}.html"'
        return f'href="{html.escape(url)}" target="_blank" rel="noopener"'
    b = re.sub(r'href="([^"]+)"', link, b)
    b = re.sub(r'<p>\s*</p>', '', b)
    # parágrafos curtos sem ponto final são subtítulos
    b = re.sub(r'<p>([^<.;:]{3,90})</p>', r'<h2>\1</h2>', b)
    return b


def date_br(d):
    y, m, dd = d.split('-')
    return f'{int(dd)} de {MESES[int(m) - 1]} de {y}'


def read_time(body):
    words = len(re.sub('<[^>]+>', ' ', body).split())
    return max(1, round(words / 200))


def post_card(p, R, extra=''):
    cover = POST_COVER[p['slug']]
    body_txt = re.sub('<[^>]+>', ' ', p['body_fixed'])
    body_txt = re.sub(r'\s+', ' ', body_txt).strip()
    exc = body_txt[:150].rsplit(' ', 1)[0] + '…'
    return f'''<a class="post reveal {extra}" data-cat="{POST_CAT[p["slug"]]}" href="{R}artigos/{p["slug"]}.html">
          <div class="post-img"><img src="{R}{cover}" alt="" loading="lazy"></div>
          <div class="post-body">
            <span class="post-cat">{POST_CAT[p["slug"]]}</span>
            <h3>{html.escape(p["title"])}</h3>
            <p>{html.escape(exc)}</p>
            <span class="post-meta">{read_time(p["body_fixed"])} min de leitura <i>→</i></span>
          </div>
        </a>'''


def main():
    posts = json.loads((B / 'posts.json').read_text(encoding='utf-8'))
    imgmap = json.loads((B / 'imgmap.json').read_text(encoding='utf-8'))
    order = ['saude-bucal-em-evidencia', 'saude-bucal-0-a-6-anos', 'saude-bucal-6-a-12-anos',
             'saude-bucal-12-a-21-anos', 'saude-bucal-do-adulto',
             'problemas-oclusais-e-ortopedia-funcional-dos-maxilares',
             'ortopedia-funcional-dos-maxilares-e-disfuncao-temporomandibular']
    by = {p['slug']: p for p in posts}
    posts = [by[s] for s in order]
    for p in posts:
        p['title'] = p['title'].replace(' – ', ' · ') if p['slug'].startswith('saude-bucal-') and 'anos' in p['slug'] else p['title']

    def render(R):
        for p in posts:
            p['body_fixed'] = fix_body(p, imgmap, R)

    pages = {
        'index': ('', 'home', '', 'Centro Odontológico Danilo Marega: clareamento dental, ortodontia, disfunção temporomandibular e ortopedia funcional dos maxilares. Clínicas na Asa Norte e no Gama – DF.'),
        'sobre': ('Sobre', 'sobre', '', 'Conheça o currículo, as especializações e a trajetória do Dr. Danilo Marega.'),
        'clinicas': ('Nossas Clínicas', 'clinicas', '', 'Clínicas na Asa Norte (Brasília Shopping) e no Gama. Endereços, telefones, WhatsApp e mapas para agendar sua consulta.'),
        'tratamentos': ('Tratamentos', 'tratamentos', '', 'Ortopedia Funcional dos Maxilares, Ortodontia (convencional e autoligada), Disfunção Temporomandibular, Clareamento Dental Monitorado e Laserterapia.'),
        'artigos': ('Artigos', 'artigos', '', 'Artigos do Dr. Danilo Marega sobre saúde bucal em cada fase da vida, ortopedia funcional dos maxilares e DTM.'),
        'arquivos': ('Arquivos', 'arquivos', '', 'Área de arquivos do Centro Odontológico Danilo Marega.'),
    }
    R = ''
    render(R)
    ctx = {
        'R': R,
        'ATENDIMENTO': atendimento(),
        'ATENDIMENTO_MAPAS': atendimento(with_map=True),
        'POSTS_ALL': '\n        '.join(post_card(p, R) for p in posts),
        'POSTS_HOME': '\n        '.join(post_card(p, R) for p in posts[1:5]),
        'WA_MANUAL_DTM': WA_ASA + '&text=' + quote('Olá! Gostaria de receber o Manual sobre orientações preventivas da DTM.'),
        'WA_MANUAL_CLAREAMENTO': WA_ASA + '&text=' + quote('Olá! Gostaria de receber o Manual sobre clareamento dentário.'),
        **{k: v for k, v in ICON.items()},
    }
    for name, (title, active, _, desc) in pages.items():
        src = (B / 'pages' / f'{name}.html').read_text(encoding='utf-8')
        body = render_tpl(src, ctx)
        (ROOT / f'{name}.html').write_text(layout(R, active, title, desc, body), encoding='utf-8')
        print('ok', name)

    # páginas de artigo
    R = '../'
    render(R)
    (ROOT / 'artigos').mkdir(exist_ok=True)
    for i, p in enumerate(posts):
        cover = POST_COVER[p['slug']]
        prev_p, next_p = posts[i - 1] if i > 0 else None, posts[i + 1] if i + 1 < len(posts) else None
        nav = '<nav class="post-nav">'
        nav += (f'<a class="prev" href="{prev_p["slug"]}.html"><small>← Anterior</small><span>{html.escape(prev_p["title"])}</span></a>' if prev_p else '<span></span>')
        nav += (f'<a class="next" href="{next_p["slug"]}.html"><small>Próximo →</small><span>{html.escape(next_p["title"])}</span></a>' if next_p else '<span></span>')
        nav += '</nav>'
        related = [q for q in posts if q is not p][:3] if not p['slug'].startswith('saude') else [q for q in posts if q is not p and q['slug'].startswith('saude')][:3]
        rel = '\n        '.join(post_card(q, R) for q in related)
        body = page_hero(html.escape(p['title']), POST_CAT[p['slug']], f'Dr. Danilo Marega · {read_time(p["body_fixed"])} min de leitura',
                         f'{R}{cover}', [(f'{R}index.html', 'Home'), (f'{R}artigos.html', 'Artigos'), (None, html.escape(p['title']))])
        body += f'''
  <section class="article-sec">
    <div class="wrap article-grid">
      <article class="prose">
        {p["body_fixed"]}
        {nav}
      </article>
      <aside class="article-side">
        <div class="side-card reveal">
          <img src="{R}assets/dente.svg" alt="" width="46">
          <h4>Agende sua avaliação</h4>
          <p>Tire suas dúvidas com o Dr. Danilo Marega em uma de nossas clínicas.</p>
          <a class="btn btn-primary" href="{WA_ASA}" target="_blank" rel="noopener">WhatsApp Asa Norte</a>
          <a class="btn btn-ghost" href="{WA_GAMA}" target="_blank" rel="noopener">WhatsApp Gama</a>
        </div>
      </aside>
    </div>
  </section>
  <section class="related">
    <div class="wrap">
      <div class="sec-head"><div class="reveal"><span class="eyebrow"><i></i>Continue lendo</span><h2>Outros <b>artigos</b></h2></div></div>
      <div class="posts">
        {rel}
      </div>
    </div>
  </section>'''
        desc = re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', p['body_fixed'])).strip()[:155]
        (ROOT / 'artigos' / f'{p["slug"]}.html').write_text(layout(R, 'artigos', p['title'], desc, body, og_img=cover), encoding='utf-8')
        print('ok artigo', p['slug'])


def render_tpl(src, ctx):
    def rep(m):
        k = m.group(1)
        if k.startswith('HERO:'):
            # {HERO:titulo|eyebrow|lead|imagem}
            t, e, l, img = k[5:].split('|')
            return page_hero(t, e, l, ctx['R'] + img, [(ctx['R'] + 'index.html', 'Home'), (None, e)])
        return str(ctx.get(k, m.group(0)))
    return re.sub(r'\{([A-Z_]+(?::[^}]*)?|R|[a-z]+)\}', rep, src)


if __name__ == '__main__':
    main()

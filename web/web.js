// Copiar ordres, obrir el vídeo només quan es demana (fins aleshores, res no va a YouTube)
// i filtrar l’índex d’una sèrie.
document.querySelectorAll('.copia').forEach(boto => {
  boto.addEventListener('click', async () => {
    await navigator.clipboard.writeText(boto.dataset.copia)
    boto.textContent = 'Copiat'
    setTimeout(() => { boto.textContent = 'Copia' }, 1500)
  })
})

const tema = document.getElementById('tema')
const pinta = () => { tema.textContent = document.documentElement.dataset.tema === 'fosc' ? 'Tema clar' : 'Tema fosc' }
pinta()
tema.addEventListener('click', () => {
  const nou = document.documentElement.dataset.tema === 'fosc' ? 'clar' : 'fosc'
  document.documentElement.dataset.tema = nou
  try { localStorage.setItem('tema', nou) } catch { /* sense desar: dura fins que es canvia de pàgina */ }
  pinta()
})

const cerca = document.getElementById('cerca')
if (cerca) {
  const pla = text => text.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
  const files = [...document.querySelectorAll('[data-cerca]')]
  files.forEach(fila => { fila.dataset.cerca = pla(fila.dataset.cerca) })
  cerca.addEventListener('input', () => {
    const paraules = pla(cerca.value).split(/\s+/).filter(Boolean)
    let visibles = 0
    files.forEach(fila => {
      fila.hidden = !paraules.every(paraula => fila.dataset.cerca.includes(paraula))
      visibles += fila.hidden ? 0 : 1
    })
    document.querySelectorAll('.grup').forEach(grup => {
      grup.hidden = !grup.querySelector('[data-cerca]:not([hidden])')
    })
    document.getElementById('sense').hidden = visibles > 0
  })
}

// Els exemples: cada marc fa l’alçada de la seva pàgina, i el que escriu a la consola surt a sota.
const prop = new IntersectionObserver(entrades => {
  entrades.filter(e => e.isIntersecting).forEach(e => {
    e.target.src = e.target.dataset.exemple
    prop.unobserve(e.target)
  })
}, { rootMargin: '600px' })

const ALCADA_MAXIMA = 640

function mesura (marc) {
  const alt = marc.contentDocument.documentElement.scrollHeight
  marc.style.height = `${Math.min(Math.max(alt, 120), ALCADA_MAXIMA)}px`
}

document.querySelectorAll('.navegador iframe').forEach(marc => {
  prop.observe(marc)
  marc.addEventListener('load', () => {
    try {
      marc.style.height = '120px' // scrollHeight mai no és més petit que el marc
      mesura(marc)
      // El que arriba més tard: fetch, una animació, un <details> que s’obre.
      const cos = marc.contentDocument.body
      new ResizeObserver(() => {
        if (marc.contentDocument?.documentElement.scrollHeight > marc.clientHeight) mesura(marc)
      }).observe(cos)
    } catch { /* una pàgina d’un altre lloc: es queda amb l’alçada de l’estil */ }
  })
})

window.addEventListener('message', event => {
  if (!event.data || !event.data.consola) return
  const marc = [...document.querySelectorAll('.navegador iframe')].find(m => m.contentWindow === event.source)
  if (!marc) return
  const figura = marc.closest('.navegador')
  let consola = figura.querySelector('.consola')
  if (!consola) {
    consola = document.createElement('pre')
    consola.className = 'consola'
    consola.setAttribute('aria-label', 'Consola')
    figura.append(consola)
  }
  const linia = document.createElement('span')
  linia.className = event.data.consola
  linia.textContent = event.data.text
  consola.append(linia)
})

// Patrons de disseny: la barra de progrés, les pestanyes de llenguatge i l’esquema animat.
const barra = document.querySelector('.progres-llico')
if (barra) {
  const trams = [...barra.querySelectorAll('a')]
  const seccions = trams.map(a => document.querySelector(a.getAttribute('href')))
  const etiqueta = barra.querySelector('p')
  const actualitza = () => {
    const ull = window.innerHeight * 0.4
    let actual = 0
    seccions.forEach((seccio, i) => {
      const caixa = seccio.getBoundingClientRect()
      const fet = Math.min(Math.max((ull - caixa.top) / caixa.height, 0), 1)
      trams[i].firstElementChild.style.width = `${fet * 100}%`
      if (caixa.top <= ull) actual = i
    })
    etiqueta.textContent = `Pas ${actual + 1} de ${trams.length} · ${trams[actual].title}`
  }
  addEventListener('scroll', actualitza, { passive: true })
  addEventListener('resize', actualitza)
  actualitza()
}

const trieLlengua = llengua => {
  document.querySelectorAll('.pestanyes').forEach(grup => {
    const botons = [...grup.querySelectorAll('[role="tab"]')]
    const quina = botons.some(b => b.dataset.llengua === llengua) ? llengua : botons[0].dataset.llengua
    botons.forEach(b => b.setAttribute('aria-selected', b.dataset.llengua === quina))
    grup.querySelectorAll('.panell').forEach(p => { p.hidden = p.dataset.llengua !== quina })
  })
}
if (document.querySelector('.pestanyes')) {
  let desada = null
  try { desada = localStorage.getItem('llengua') } catch { /* sense memòria: la primera pestanya */ }
  trieLlengua(desada)
  document.querySelectorAll('[role="tab"]').forEach(boto => boto.addEventListener('click', () => {
    trieLlengua(boto.dataset.llengua)
    try { localStorage.setItem('llengua', boto.dataset.llengua) } catch { /* només dura aquesta pàgina */ }
  }))
}

const SVG = 'http://www.w3.org/2000/svg'
const suau = t => 1 - (1 - t) ** 3
const entre = (a, b, p) => a + (b - a) * p
const quiet = matchMedia('(prefers-reduced-motion: reduce)').matches

function peca (nom, atributs, text) {
  const el = document.createElementNS(SVG, nom)
  Object.entries(atributs).forEach(([k, v]) => el.setAttribute(k, v))
  if (text !== undefined) el.textContent = text
  return el
}

function vora (r, x, y) {
  const cx = r.x + r.w / 2
  const cy = r.y + r.h / 2
  const dx = x - cx
  const dy = y - cy
  const s = Math.min(dx ? r.w / 2 / Math.abs(dx) : 9e9, dy ? r.h / 2 / Math.abs(dy) : 9e9)
  return [cx + dx * s, cy + dy * s]
}

function tram (a, b, marge = 8) {
  const [x1, y1] = vora(a, b.x + b.w / 2, b.y + b.h / 2)
  const [x2, y2] = vora(b, a.x + a.w / 2, a.y + a.h / 2)
  const llarg = Math.hypot(x2 - x1, y2 - y1) || 1
  const ux = (x2 - x1) / llarg
  const uy = (y2 - y1) / llarg
  return [x1 + ux * marge, y1 + uy * marge, x2 - ux * marge, y2 - uy * marge]
}

function caixa (svg, id, c, opacitat, actiu) {
  const g = peca('g', { class: `caixa t-${c.tipus || 'objecte'}${actiu ? ' encesa' : ''}`, opacity: opacitat })
  const mig = c.x + c.w / 2
  if (c.tipus === 'nota') {
    g.append(peca('text', { x: mig, y: c.y + c.h / 2, class: 'nota' }, c.text))
  } else if (c.tipus === 'grup') {
    g.append(peca('rect', { x: c.x, y: c.y, width: c.w, height: c.h, rx: 16 }), peca('text', { x: c.x + 20, y: c.y + 26, class: 'grup' }, c.text || ''))
  } else {
    g.append(peca('rect', { x: c.x, y: c.y, width: c.w, height: c.h, rx: c.tipus === 'funcio' && !c.camps ? c.h / 2 : 14 }))
    let y = c.y + 34
    g.append(peca('text', { x: mig, y, class: 'titol' }, c.text ?? ''))
    if (c.sub) { y += 30; g.append(peca('text', { x: mig, y, class: 'sub' }, c.sub)) }
    ;(c.camps || []).forEach((camp, i) => g.append(peca('text', { x: mig, y: y + 36 + i * 34, class: 'camp' }, camp)))
  }
  svg.append(g)
}

function dibuixa (svg, de, a, p, viatge) {
  svg.replaceChildren(peca('defs', {}), peca('rect', { x: -8, y: -8, width: 836, height: 760, fill: 'none' }))
  svg.firstChild.innerHTML = '<marker id="punta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="context-stroke"/></marker>'
  const posicio = {}
  const ids = [...new Set([...Object.keys(de?.caixes || {}), ...Object.keys(a.caixes)])]
  const ordenats = ids.sort((x, y) => ((a.caixes[y] || de.caixes[y]).tipus === 'grup') - ((a.caixes[x] || de.caixes[x]).tipus === 'grup'))
  const dibuixos = ordenats.map(id => {
    const v = de?.caixes[id]
    const n = a.caixes[id]
    const c = n ? (v ? { ...n, x: entre(v.x, n.x, p), y: entre(v.y, n.y, p), w: entre(v.w, n.w, p), h: entre(v.h, n.h, p) } : n) : v
    posicio[id] = c
    return () => caixa(svg, id, c, n ? (v ? 1 : p) : 1 - p, a.actiu.includes(id))
  })
  dibuixos.filter((_, i) => (a.caixes[ordenats[i]] || de.caixes[ordenats[i]]).tipus === 'grup').forEach(d => d())
  a.fletxes.forEach(f => {
    const [x1, y1, x2, y2] = tram(posicio[f.de], posicio[f.a])
    const classes = `fletxa${f.trencada ? ' trencada' : ''}${f.discontinua ? ' discontinua' : ''}`
    svg.append(peca('line', { x1, y1, x2, y2, class: classes, 'marker-end': 'url(#punta)' }))
    if (f.text) svg.append(peca('text', { x: (x1 + x2) / 2, y: (y1 + y2) / 2 - 8, class: 'text-fletxa' }, f.text))
    if (f.trencada) svg.append(peca('text', { x: (x1 + x2) / 2, y: (y1 + y2) / 2 + 12, class: 'creu' }, '✕'))
  })
  dibuixos.filter((_, i) => (a.caixes[ordenats[i]] || de.caixes[ordenats[i]]).tipus !== 'grup').forEach(d => d())
  if (viatge) {
    const { v, q } = viatge
    if (posicio[v.de] && posicio[v.a]) {
      const [x1, y1, x2, y2] = tram(posicio[v.de], posicio[v.a])
      const s = suau(q) * (v.ok === false ? 0.62 : 1)
      const x = entre(x1, x2, s)
      const y = entre(y1, y2, s)
      const w = (v.text || '').length * 12.5 + 32
      const g = peca('g', { class: 'missatge' })
      g.append(peca('rect', { x: x - w / 2, y: y - 20, width: w, height: 40, rx: 20 }), peca('text', { x, y: y + 7 }, v.text || ''))
      svg.append(g)
      if (v.ok === false && q > 0.7) svg.append(peca('text', { x: x + w / 2 + 22, y: y + 10, class: 'creu' }, '✕'))
    }
  }
}

document.querySelectorAll('.escena').forEach(figura => {
  const quadres = JSON.parse(figura.dataset.quadres)
  const svg = figura.querySelector('svg')
  const frase = figura.querySelector('.frase-escena')
  const compte = figura.querySelector('.compte')
  const boto = figura.querySelector('.reprodueix')
  let i = 0
  let torn = 0   // un moment nou atura l’animació que hi havia
  let enMarxa = false

  const pinta = () => {
    compte.textContent = `${i + 1} de ${quadres.length}`
    frase.textContent = quadres[i].frase
    boto.textContent = enMarxa ? 'Atura' : i === quadres.length - 1 ? 'Torna a començar' : 'Reprodueix'
  }
  const anima = (durada, cada) => new Promise(resol => {
    const inici = performance.now()
    const meu = torn
    const pas = ara => {
      if (meu !== torn) return resol(false)
      const p = Math.min((ara - inici) / durada, 1)
      cada(p)
      if (p < 1) requestAnimationFrame(pas); else resol(true)
    }
    requestAnimationFrame(pas)
  })
  const ves = async (nou, animat = true) => {
    torn += 1
    const de = quadres[i]
    i = nou
    const a = quadres[i]
    pinta()
    if (!animat || quiet) { dibuixa(svg, null, a, 1); return true }
    if (!await anima(700, p => dibuixa(svg, de, a, suau(p)))) return false
    for (const v of a.viatges) {
      if (!await anima(1100, q => dibuixa(svg, null, a, 1, { v, q }))) return false
    }
    dibuixa(svg, null, a, 1)
    return true
  }
  const espera = ms => new Promise(resol => setTimeout(resol, ms))
  const reprodueix = async () => {
    enMarxa = true
    const meu = ++figura.torn
    if (i === quadres.length - 1) await ves(0, false)
    pinta()
    await espera(1400)
    while (enMarxa && meu === figura.torn && i < quadres.length - 1) {
      if (!await ves(i + 1)) break
      await espera(1800)
    }
    if (meu === figura.torn) { enMarxa = false; pinta() }
  }
  figura.torn = 0
  const atura = () => { enMarxa = false; figura.torn += 1; pinta() }
  boto.addEventListener('click', () => { if (enMarxa) atura(); else reprodueix() })
  figura.querySelector('.enrere').addEventListener('click', () => { atura(); if (i) ves(i - 1) })
  figura.querySelector('.endavant').addEventListener('click', () => { atura(); if (i < quadres.length - 1) ves(i + 1) })
  dibuixa(svg, null, quadres[0], 1)
  pinta()
  if (quadres.length === 1) figura.querySelector('.controls').hidden = true
  else if (!quiet) {
    new IntersectionObserver((entrades, vigia) => {
      if (entrades.some(e => e.isIntersecting)) { vigia.disconnect(); reprodueix() }
    }, { threshold: 0.6 }).observe(figura)
  }
})

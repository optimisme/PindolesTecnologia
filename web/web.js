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

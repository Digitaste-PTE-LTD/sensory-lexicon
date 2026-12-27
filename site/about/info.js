/* Draws the information text into an element: about the author, download, licence, credit, data and contact.
   t is data/about-<code>.json, written by tools/build_about.py. Used by the panel in the atlas and by about/. */
function renderInfo(el, t, code) {
 const SITE = 'https://lexicon.digitaste.ai/', REPO = 'https://github.com/Digitaste-PTE-LTD/sensory-lexicon';
 const LINK = {'WorldCuisines': 'https://github.com/worldcuisines/worldcuisines', 'v0.8.1': 'https://sensorydb.org/'};
 const mk = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
 const out = (txt, href, cls) => { const a = mk('a', cls, txt); a.href = href; a.target = '_blank'; a.rel = 'noopener'; return a; };
 const say = (e, s) => { const k = Object.keys(LINK).find(x => s.includes(x)); if (!k) e.textContent = s; else e.append(s.slice(0, s.indexOf(k)), out(k, LINK[k]), s.slice(s.indexOf(k) + k.length)); return e; };
 const p = (s, c) => say(mk('p', c), s), ul = ks => { const u = mk('ul'); ks.forEach(k => u.append(say(mk('li'), t[k]))); return u; };
 const sec = (h, ...x) => { const s = mk('section'); s.append(mk('h2', '', h), ...x); el.append(s); return s; }, h3 = s => mk('h3', '', s);
 const box = (s, ltr) => { const b = mk('div', 'box'), d = mk('div', '', s), c = mk('button', 'cp', t.cp); if (ltr) d.dir = 'ltr'; c.type = 'button';
  c.onclick = async () => { let ok = false; try { await navigator.clipboard.writeText(s); ok = true; } catch (e) { const r = document.createRange(); r.selectNodeContents(d); const q = getSelection(); q.removeAllRanges(); q.addRange(r); try { ok = document.execCommand('copy'); } catch (x) {} }
   if (ok) { c.textContent = t.cpd; setTimeout(() => { c.textContent = t.cp; }, 1800); } }; b.append(d, c); return b; };
 const row = (...b) => { const r = mk('div', 'bt'); r.append(...b); return r; };
 el.textContent = '';
 el.append(mk('h1', '', t.inf), p(t.p1, 'ld'));
 sec(t.hU, ul(['u1', 'u2', 'u3', 'u4', 'u5'])).id = 'guide';
 sec(t.hA, ul(['a1', 'a2']));
 const dl = out(t.b1, SITE + 'download/' + t.zip, 'btn pri'); if (/(^|\.)digitaste\.ai$/.test(location.hostname)) dl.removeAttribute('target');
 sec(t.hG, ul(['g1', 'g2', 'g3', ...(t.gh ? ['g4'] : [])]), row(dl, ...(t.gh ? [out(t.b2, REPO, 'btn')] : [])));
 sec(t.hL, p(t.l0), h3(t.hY), ul(['y1', 'y2', 'y3']), h3(t.hO), ul(['o1', 'o2', 'o3', 'o4']), h3(t.hX), ul(['x1', 'x2', 'x3', 'x4', 'x5', 'x6']), row(out(t.full, 'https://creativecommons.org/licenses/by-sa/4.0/legalcode', 'btn'))).id = 'licence';
 const own = code === 'eng' || code === 'arb' ? '' : t.title + ' / ';
 sec(t.hC, h3(t.c1), box(`Digitaste. ${own}Atlas of sensory words. Version ${t.v}. 2026. ${SITE.slice(0, -1)}. CC BY-SA 4.0.`, true),
  box(`@misc{digitaste2026lexicon,\n  author = {{Digitaste}},\n  title = {Atlas of sensory words},\n  version = {${t.v}},\n  year = {2026},\n  url = {${SITE.slice(0, -1)}},\n  note = {CC BY-SA 4.0}\n}`, true), h3(t.c2), box(t.s2), h3(t.c3), box(t.s3));
 sec(t.hD, ul(['d1', 'd5', 'd2', 'd3', 'd4', 'd6'])); sec(t.hN, ul(['n1', 'n2', 'n3', 'n4']));
 sec(t.hK, p(t.k3), p(t.k1), row(out(t.k2, 'https://www.digitaste.ai/contact/', 'btn')));
 el.append(mk('div', 'ft', `${t.title} · ${t.ver} · Digitaste`));
}

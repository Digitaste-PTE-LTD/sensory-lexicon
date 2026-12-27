/* Information page: one text file per language, ../data/about-<code>.json, written by tools/build_about.py */
(() => {
const $ = s => document.querySelector(s), D = document.documentElement, STORE = 'atlas-of-sensory-words';
const LANG = {cmn: ['zh-CN', '普通话'], eng: ['en', 'English'], jpn: ['ja', '日本語'], kor: ['ko', '한국어'], spa: ['es', 'Español'], fra: ['fr', 'Français'], ita: ['it', 'Italiano'], hin: ['hi', 'हिन्दी'], arb: ['ar', 'العربية'], ind: ['id', 'Bahasa Indonesia'], tha: ['th', 'ไทย'], por: ['pt', 'Português'], rus: ['ru', 'Русский'], deu: ['de', 'Deutsch'], tur: ['tr', 'Türkçe']};
let mem = {}, seq = 0; try { mem = JSON.parse(localStorage.getItem(STORE) || '{}') || {}; } catch (e) {}
const keep = () => { try { localStorage.setItem(STORE, JSON.stringify(mem)); } catch (e) {} };
async function load(c) {
 const n = ++seq; let t; try { const r = await fetch(`../data/about-${c}.json`); if (!r.ok) throw 0; t = await r.json(); } catch (e) { return; } if (n !== seq) return;
 mem.lang = c; keep(); D.lang = LANG[c][0]; D.dir = c === 'arb' ? 'rtl' : 'ltr'; $('#lg').value = c; document.title = `${t.ti} · ${t.title}`;
 $('#back').textContent = t.back; $('#back').href = '../?lang=' + c; $('#m').lang = LANG[c][0]; renderInfo($('#m'), t, c); $('#m').hidden = false;
}
for (const [c, [, n]] of Object.entries(LANG)) $('#lg').add(new Option(n, c));
$('#lg').onchange = e => load(e.target.value);
$('#sk').onclick = () => { const k = D.dataset.skin === 'dark' ? 'light' : 'dark'; D.dataset.skin = k; mem.skin = k; keep(); $('meta[name=theme-color]').content = k === 'dark' ? '#232425' : '#F4F4F2'; };
const q = new URLSearchParams(location.search).get('lang') || mem.lang;
load(LANG[q] ? q : (navigator.languages || []).map(l => Object.keys(LANG).find(c => LANG[c][0].slice(0, 2) === l.slice(0, 2).toLowerCase())).find(Boolean) || 'eng');
})();

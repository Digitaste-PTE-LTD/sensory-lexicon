// Writes site/ask/setup.json: the instructions and look-ups of the chat, taken from app.js so that both copies of the site say the same.
const fs = require('fs'), path = require('path'), R = path.dirname(__dirname), s = fs.readFileSync(path.join(R, 'site/app.js'), 'utf8');
const cut = (a, b) => { const i = s.indexOf(a), j = s.indexOf(b, i); if (i < 0 || j < 0) throw new Error('not found: ' + a); return s.slice(i, j + b.length); };
const LANGS = JSON.parse(fs.readFileSync(path.join(R, 'site/data/languages.json'), 'utf8'));
const code = [cut('const MODS = [', '];'), cut('const HOWS = [', '];'), cut('const CLS = [', '];'), cut('const LOCS = [', '];'), cut('const aTools = [', '\n];'), cut('function aPrompt() {', '\n}')].join('\n');
const f = new Function('LANGS', 'LEX', 'foc', 'N', 'liveCodes', code + '\nreturn {aTools, prompt: aPrompt()};');
const live = LANGS.filter(l => l.status === 'live'), r = f(LANGS, {code: '{code}', lang: {en: '{lang}'}}, 0, [{id: '{at}', k: '', d: {en: ''}}], () => live.map(l => l.code));
fs.writeFileSync(path.join(R, 'site/ask/setup.json'), JSON.stringify({prompt: r.prompt, languages: Object.fromEntries(live.map(l => [l.code, l.en])), tools: r.aTools.map(t => ({type: 'function', function: {name: t.name, description: t.description, parameters: t.inputSchema}}))}));
console.log('chat setup:', r.aTools.length, 'look-ups,', r.prompt.length, 'characters');

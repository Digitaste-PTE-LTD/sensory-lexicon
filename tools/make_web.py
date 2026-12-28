#!/usr/bin/env python3
"""Copy of the site for lexicon.digitaste.ai -> out/web and out/lexicon-web.zip.
The chat there asks ask/ask.php; its button shows only when that answers that a key is set."""
import json, os, re, shutil, zipfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.join(R, 'out', 'web')
import subprocess; subprocess.run(['node', os.path.join(R, 'tools', 'ask_setup.js')], check=True)
shutil.rmtree(W, ignore_errors=True); shutil.copytree(os.path.join(R, 'site'), W)
p = os.path.join(W, 'index.html'); h = open(p, encoding='utf-8').read()
h = re.sub(r'<meta name="\w+:search"[^>]*>\n?', '', h).replace('<script src="host.js"></script>\n', '')
if os.path.exists(os.path.join(W, 'host.js')): os.remove(os.path.join(W, 'host.js'))
D = 'How 15 languages describe the taste, texture and aroma of foods: 9,200 words, open data by Digitaste.'
V = re.search(r"VERSION, DATE = '([^']+)', '([^']+)'", open(os.path.join(R, 'tools', 'build_about.py'), encoding='utf-8').read())
LD = json.dumps({'@context': 'https://schema.org', '@type': 'Dataset', 'name': 'Atlas of sensory words', 'description': D, 'url': 'https://lexicon.digitaste.ai/', 'version': V[1], 'dateModified': V[2],
    'license': 'https://creativecommons.org/licenses/by-sa/4.0/', 'isAccessibleForFree': True, 'inLanguage': ['zh', 'en', 'ja', 'ko', 'es', 'fr', 'it', 'hi', 'ar', 'id', 'th', 'pt', 'ru', 'de', 'tr'],
    'creator': {'@type': 'Organization', 'name': 'Digitaste', 'legalName': 'Digitaste Pte. Ltd.', 'url': 'https://digitaste.ai'}, 'sameAs': 'https://github.com/Digitaste-PTE-LTD/sensory-lexicon',
    'creditText': f'Digitaste. Atlas of sensory words. Version {V[1]}. 2026. https://lexicon.digitaste.ai. CC BY-SA 4.0.',
    'distribution': {'@type': 'DataDownload', 'encodingFormat': 'application/zip', 'contentUrl': f'https://lexicon.digitaste.ai/download/atlas-of-sensory-words-{V[1]}.zip'}}, ensure_ascii=False)
h = re.sub(r'<meta name="description"[^>]*>', f'<meta name="description" content="{D}">\n<link rel="canonical" href="https://lexicon.digitaste.ai/">\n<meta property="og:title" content="Atlas of sensory words">\n<meta property="og:description" content="{D}">\n<meta property="og:url" content="https://lexicon.digitaste.ai/">\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="Digitaste">\n<meta property="og:image" content="https://lexicon.digitaste.ai/share.png">\n<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">\n<script type="application/ld+json">{LD}</script>\n<link rel="apple-touch-icon" href="icon.png">\n<style>html:not(.hasask) :is(#aOpen,#ask){{display:none!important}}</style>', h, count=1)
h = re.sub(r'<link rel="icon"[^>]*>', '<link rel="icon" href="icon.png" type="image/png">', h, count=1)
# WeChat takes the first large picture of a page as the thumbnail of a shared link
h = h.replace('<body>', '<body>\n<div style="display:none"><img src="icon.png" alt="" width="512" height="512"></div>', 1)
open(p, 'w', encoding='utf-8').write(h)
open(os.path.join(W, '.htaccess'), 'w').write('AddType font/woff2 .woff2\n<IfModule mod_deflate.c>\nAddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml\n</IfModule>\n<IfModule mod_headers.c>\nHeader set Cache-Control "no-cache"\n<FilesMatch "\\.(woff2)$">\nHeader set Cache-Control "public, max-age=86400"\n</FilesMatch>\nHeader set X-Content-Type-Options "nosniff"\n</IfModule>\n')
open(os.path.join(W, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: https://lexicon.digitaste.ai/sitemap.xml\n')
open(os.path.join(W, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n<url><loc>https://lexicon.digitaste.ai/</loc></url>\n<url><loc>https://lexicon.digitaste.ai/about/</loc></url>\n</urlset>\n')
z = os.path.join(R, 'out', 'lexicon-web.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
    for r, d, n in os.walk(W):
        for x in n: q = os.path.join(r, x); f.write(q, os.path.relpath(q, W))
print(os.path.getsize(z))

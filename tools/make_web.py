#!/usr/bin/env python3
"""Copy of the site for lexicon.digitaste.ai -> out/web and out/lexicon-web.zip.
The chat there asks ask/ask.php; its button shows only when that answers that a key is set."""
import os, re, shutil, zipfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.join(R, 'out', 'web')
import subprocess; subprocess.run(['node', os.path.join(R, 'tools', 'ask_setup.js')], check=True)
shutil.rmtree(W, ignore_errors=True); shutil.copytree(os.path.join(R, 'site'), W)
p = os.path.join(W, 'index.html'); h = open(p, encoding='utf-8').read()
h = re.sub(r'<meta name="\w+:search"[^>]*>\n?', '', h).replace('<script src="host.js"></script>\n', '')
if os.path.exists(os.path.join(W, 'host.js')): os.remove(os.path.join(W, 'host.js'))
D = '以食物为底，看 15 种语言怎样形容它们的味道，哪里有词，哪里没有。An open atlas of sensory words in 15 languages, built on foods.'
h = re.sub(r'<meta name="description"[^>]*>', f'<meta name="description" content="{D}">\n<link rel="canonical" href="https://lexicon.digitaste.ai/">\n<meta property="og:title" content="感官词语图鉴 · Atlas of sensory words">\n<meta property="og:description" content="{D}">\n<meta property="og:url" content="https://lexicon.digitaste.ai/">\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="Digitaste">\n<meta property="og:image" content="https://lexicon.digitaste.ai/share.png">\n<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">\n<link rel="apple-touch-icon" href="icon.png">\n<style>html:not(.hasask) :is(#aOpen,#ask){{display:none!important}}</style>', h, count=1)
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

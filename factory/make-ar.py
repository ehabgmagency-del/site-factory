#!/usr/bin/env python3
"""Build an Arabic static version of a project at <project>/ar/.

Reads the project's index.html, takes the Arabic copy that already lives in the
data-ar attributes, and writes ar/index.html with:
  - lang="ar" dir="rtl" and the Arabic text inlined (so a crawler sees Arabic)
  - the Arabic title and description from factory/ar-meta.tsv
  - canonical -> /projects/<slug>/ar/
  - hreflang alternates (en, ar, x-default) in both the Arabic and English pages
The calculator itself is untouched: ar/ gets a copy of every asset.
"""
import os, re, shutil, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get('AR_BASE', 'https://ehabgmagency-del.github.io/projects/')
VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
TEXTY = {'h1','h2','h3','h4','p','span','div','label','option','a','li','strong','em','small','b','i','button','td','th','title'}


def meta_for(slug):
    p = os.path.join(HERE, 'ar-meta.tsv')
    if not os.path.exists(p):
        return None
    for line in open(p, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line.startswith('#'):
            continue
        parts = line.split('\t')
        if parts[0] == slug and len(parts) >= 3:
            return parts[1].strip(), parts[2].strip()
    return None


class ArRewriter(HTMLParser):
    """Inline the Arabic text of every element that carries data-ar."""

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.out = []
        self.skip = []          # stack of tag names whose children we drop
        self.pending = []       # arabic text to emit when the skipped tag closes

    def _attrs(self, attrs):
        d = {}
        for k, v in attrs:
            d[k.lower()] = v if v is not None else ''
        return d

    def _emit_tag(self, tag, attrs, closed):
        bits = [tag]
        for k, v in attrs:
            if v is None:
                bits.append(k)
            else:
                bits.append('%s="%s"' % (k, v))
        return '<' + ' '.join(bits) + (' />' if closed else '>')

    def handle_starttag(self, tag, attrs):
        if self.skip:
            if tag == self.skip[-1][0] and tag not in VOID:
                self.skip.append((tag, ''))
            return
        d = self._attrs(attrs)
        if 'data-ar' in d and tag in TEXTY and tag not in VOID:
            ar = re.sub(r'<[^>]+>', '', d['data-ar']).strip()
            self.out.append(self._emit_tag(tag, attrs, False))
            self.out.append(ar)
            self.skip.append((tag, ar))
        else:
            self.out.append(self._emit_tag(tag, attrs, False))

    def handle_startendtag(self, tag, attrs):
        if not self.skip:
            self.out.append(self._emit_tag(tag, attrs, True))

    def handle_endtag(self, tag):
        if self.skip:
            if tag == self.skip[-1][0]:
                self.skip.pop()
                self.out.append('</%s>' % tag)
            return
        self.out.append('</%s>' % tag)

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)

    def handle_entityref(self, name):
        if not self.skip:
            self.out.append('&%s;' % name)

    def handle_charref(self, name):
        if not self.skip:
            self.out.append('&#%s;' % name)

    def handle_comment(self, data):
        if not self.skip:
            self.out.append('<!--%s-->' % data)

    def handle_decl(self, decl):
        self.out.append('<!%s>' % decl)


def hreflang_block(slug):
    en = BASE + slug + '/'
    ar = BASE + slug + '/ar/'
    return ('<link rel="alternate" hreflang="en" href="%s">\n'
            '<link rel="alternate" hreflang="ar" href="%s">\n'
            '<link rel="alternate" hreflang="x-default" href="%s">\n' % (en, ar, en))


def strip_alternates(s):
    return re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]*">\s*', '', s)


def main(proj_dir):
    proj_dir = os.path.abspath(proj_dir)
    slug = os.path.basename(proj_dir.rstrip('/'))
    meta = meta_for(slug)
    if not meta:
        print('no ar-meta row for %s - skipped' % slug)
        return 1
    title_ar, desc_ar = meta
    src = os.path.join(proj_dir, 'index.html')
    s = open(src, encoding='utf-8').read()

    # --- the English page gets the alternates too (idempotent)
    s_en = strip_alternates(s)
    s_en = s_en.replace('</head>', hreflang_block(slug) + '</head>', 1)
    open(src, 'w', encoding='utf-8').write(s_en)

    # --- copy the project into ar/
    ar_dir = os.path.join(proj_dir, 'ar')
    if os.path.isdir(ar_dir):
        shutil.rmtree(ar_dir)
    os.makedirs(ar_dir)
    for name in os.listdir(proj_dir):
        if name == 'ar':
            continue
        p = os.path.join(proj_dir, name)
        if os.path.isfile(p):
            shutil.copy2(p, os.path.join(ar_dir, name))

    # --- rewrite the Arabic page
    p = ArRewriter()
    p.feed(s_en)
    p.close()
    ar = ''.join(p.out)

    ar = re.sub(r'<html[^>]*>', '<html lang="ar" dir="rtl" data-lang="ar">', ar, count=1)
    ar = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title_ar, ar, count=1, flags=re.S)
    ar = re.sub(r'<meta name="description" content="[^"]*">',
                '<meta name="description" content="%s">' % desc_ar, ar, count=1)
    ar = re.sub(r'<meta property="og:title" content="[^"]*">',
                '<meta property="og:title" content="%s">' % title_ar, ar, count=1)
    ar = re.sub(r'<meta property="og:description" content="[^"]*">',
                '<meta property="og:description" content="%s">' % desc_ar, ar, count=1)
    ar = re.sub(r'<meta property="og:url" content="[^"]*">',
                '<meta property="og:url" content="%s">' % (BASE + slug + '/ar/'), ar, count=1)
    ar = re.sub(r'<link rel="canonical" href="[^"]*">',
                '<link rel="canonical" href="%s">' % (BASE + slug + '/ar/'), ar, count=1)
    open(os.path.join(ar_dir, 'index.html'), 'w', encoding='utf-8').write(ar)

    # --- Arabic FAQPage from <project>/faq-ar.json, when the project ships one
    faq = os.path.join(proj_dir, 'faq-ar.json')
    if os.path.exists(faq):
        arfaq = open(faq, encoding='utf-8').read().strip()
        def _swap(m):
            return m.group(0) if 'FAQPage' not in m.group(1) else '<script type="application/ld+json">\n' + arfaq + '\n</script>'
        ar, n = re.subn(r'<script type="application/ld\+json">(.*?)</script>', _swap, ar, flags=re.S)
        print('  faq-ar applied (%d ld blocks scanned)' % n)
    open(os.path.join(ar_dir, 'index.html'), 'w', encoding='utf-8').write(ar)

    # --- the Arabic copy must default to Arabic whatever is in localStorage
    i18n = os.path.join(ar_dir, 'i18n.js')
    if os.path.exists(i18n):
        js = open(i18n, encoding='utf-8').read()
        js = js.replace("apply(q||saved||'en');",
                        "apply(q||document.documentElement.getAttribute('data-lang')||saved||'en');")
        open(i18n, 'w', encoding='utf-8').write(js)
    print('built %s/ar/  (%d bytes)' % (slug, len(ar)))
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('usage: make-ar.py <project-dir> [...]')
        sys.exit(2)
    rc = 0
    for d in sys.argv[1:]:
        rc |= main(d)
    sys.exit(rc)

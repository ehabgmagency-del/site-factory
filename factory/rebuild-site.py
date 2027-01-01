#!/usr/bin/env python3
"""Rebuild the projects hub as an Arabic-first tools directory, add the SEO
graph, byline and related links to every tool page, and write sitemap + llms.txt.

Run against a checkout of ehabgmagency-del/projects after the tool folders are
copied in.  Everything is idempotent: blocks are replaced between markers.
"""
import os, re, sys, json, html

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
BASE = 'https://ehabgmagency-del.github.io/projects/'
AGENCY = 'https://www.ehabgmagency.online'
WHATS = 'https://wa.me/201022679250'

SAME_AS = ['https://www.tiktok.com/@ehabgm']  # only links verified live; never add an unconfirmed one

CATS = {
 'water-power': ('مية وكهربا', 'Water & power'),
 'build':       ('بناء وتشطيب', 'Building & finishing'),
 'print':       ('مطبعة وتصميم', 'Print & design'),
 'farm':        ('مزرعة وصنعة', 'Farm & craft'),
 'money':       ('فلوس وشغل', 'Money & work'),
 'health':      ('صحة ورياضة', 'Health & sport'),
 'travel':      ('سفر وعربيات', 'Travel & cars'),
 'home':        ('البيت والأكل', 'Home & food'),
 'study':       ('دراسة ونت', 'Study & web'),
}

# slug -> (category, arabic name, arabic one-liner)
TOOLS = {
 'appliance-cost': ('water-power', 'حاسبة استهلاك الأجهزة', 'الجهاز بيسحب كام كيلوواط في الشهر وبيكلف كام في الفاتورة.'),
 'cold-box':       ('water-power', 'حاسبة التبريد', 'حجم التبريد المطلوب للغرفة والقدرة الكهربائية اللي محتاجها.'),
 'generator':      ('water-power', 'حاسبة المولد', 'مقاس المولد بالكيلوفولت أمبير، بنزينه في الشهر، وتكلفة الكيلوواط.'),
 'solar-sizing':   ('water-power', 'حاسبة الطاقة الشمسية', 'كام لوح شمسي محتاج وكام بطارية عشان حمل البيت.'),
 'wall-insulation':('water-power', 'حاسبة عزل الحوائط', 'قيمة U للحيطة والوفر في الكهربا وسنين رجوع التكلفة.'),
 'water-filter':   ('water-power', 'حاسبة فلتر المية', 'الفلتر بيكفي كام لتر وتكلفة اللتر النضيف.'),
 'water-heater':   ('water-power', 'حاسبة السخان', 'السخان بياخد قد إيه وكام كيلوواط ساعة وكلفة الشور.'),
 'water-softener': ('water-power', 'حاسبة منقّي المية', 'الراتنج والملح والأيام بين كل تنشيط وتكلفة المتر الناعم.'),
 'water-tank':     ('water-power', 'حاسبة خزان المية', 'حجم الخزان اللي يكفي البيت والمضخة المناسبة.'),
 'well-pump':      ('water-power', 'حاسبة طرمبة البئر', 'الطرمبة المناسبة للعمق والمسافة وتكلفة الكهربا.'),
 'wire-size':      ('water-power', 'حاسبة مقاس السلك', 'مقاس السلك والقطاعة للحمل والمسافة.'),
 'rain-tank':      ('water-power', 'حاسبة تجميع المطر', 'مية المطر اللي تتجمع من السطح وحجم الخزان.'),
 'aluminium-window':('build', 'حاسبة شباك الألوميتال', 'كيلو القطاع والزجاج والمصنعية وتكلفة المتر.'),
 'block-wall':     ('build', 'حاسبة الطوب والبلوك', 'عدد البلوك والأسمنت والرمل وتكلفة المتر.'),
 'concrete-slab':  ('build', 'حاسبة الخرسانة', 'مية الخلطة والشكاير والرمل والزلط لسقف أو أرضية.'),
 'glass-pane':     ('build', 'حاسبة الزجاج', 'مساحة الزجاج وتكلفة اللوح والمتر.'),
 'gypsum-ceiling': ('build', 'حاسبة الجبسوم بورد', 'الألواح والحديد والسلك والمسامير وتكلفة المتر.'),
 'interlock':      ('build', 'حاسبة الانترلوك', 'المتر بياخد كام بلاطة، البالات، والرمل وتكلفة المتر.'),
 'paint-calculator':('build', 'حاسبة الدهان', 'لتر الدهان اللي يكفي الأوضة وعدد العلب.'),
 'paint-walls':    ('build', 'حاسبة دهان الحوائط', 'المساحة والدهان والبرايمر والمصنعية للمتر.'),
 'roof-membrane':  ('build', 'حاسبة عزل السطح', 'الرولات والبرايمر وتكلفة المتر لعزل السطح.'),
 'tile-calculator':('build', 'حاسبة السيراميك', 'عدد البلاط والكراتين واللزق والترويبة.'),
 'duct-air':       ('build', 'حاسبة مجرى الهوا', 'مقاس المجرى والسرعة والتصرف للمكيف.'),
 'lift-sizing':    ('build', 'حاسبة المصعد', 'عدد المصاعد وسرعتها على عدد الأدوار والزحمة.'),
 'plot-area':      ('build', 'حاسبة مساحة الأرض', 'مساحة القطعة من أطوال أضلاعها والأقطار.'),
 'book-binding':   ('print', 'حاسبة التجليد', 'الفرخ والغلاف والتجليد وتكلفة النسخة.'),
 'camera-planner': ('print', 'حاسبة تصوير', 'المسافة والبعد البؤري والدقة للصورة اللي عايزها.'),
 'carton-loading': ('print', 'حاسبة تحميل الكراتين', 'الكراتين اللي تدخل في الطبلية أو الكونتنر.'),
 'paper-weight':   ('print', 'حاسبة وزن الورق', 'الجرام للمتر إلى كيلو في الرزمة وتكلفة الفرخ.'),
 'print-cost':     ('print', 'حاسبة تكلفة الطباعة', 'الورق والحبر والمصنعية وتكلفة النسخة.'),
 'sign-legibility':('print', 'حاسبة مقاس اللافتة', 'حجم الحرف والمسافة اللي تقرا منها والمساحة.'),
 'printcheck':     ('print', 'فحص ملف الطباعة', 'تأكد إن ملفك جاهز للطباعة: الدقة والهوامش واللون.'),
 'stockpicker':    ('print', 'اختيار ورق الطباعة', 'اختار ورق مناسب لشغلك من الوزن واللمعة والاستخدام.'),
 'labelsize':      ('print', 'مقاس الاستيكر', 'الشيت بياخد كام استيكر ومقاس كل واحد.'),
 'flyer-sizes':    ('print', 'مقاسات الفلاير', 'مقاسات الفلاير والطيات والتوزيع على الشيت.'),
 'cheese-batch':   ('farm', 'حاسبة الجبنة', 'لتر اللبن يديك كام كيلو جبنة وتكلفة الكيلو.'),
 'egg-cost':       ('farm', 'حاسبة تكلفة البيض', 'تكلفة البيضة من العلف والدجاج والإنتاج.'),
 'fish-pond':      ('farm', 'حاسبة المزرعة السمكية', 'الحوض بيشيل كام سمكة والعلف وتكلفة كيلو السمك.'),
 'honey-harvest':  ('farm', 'حاسبة حصاد العسل', 'العسل من البراويز وعدد البرطمانات والفلوس.'),
 'incubator':      ('farm', 'حاسبة المفرخة', 'كام كتكوت من البيض والصواني وتكلفة الكتكوت.'),
 'leather-tanning':('farm', 'حاسبة دباغة الجلد', 'التانين والملح وأيام الحوض وتكلفة القدم.'),
 'olive-press':    ('farm', 'حاسبة معصرة الزيتون', 'كيلو الزيتون بيدي كام لتر وتكلفة اللتر.'),
 'pottery-planner':('farm', 'حاسبة ورشة الفخار', 'الطين والحرق والتكلفة للقطعة.'),
 'roast-loss':     ('farm', 'حاسبة تحميص القهوة', 'البن بيخسر كام في التحميص وتكلفة الكيلو.'),
 'spray-mix':      ('farm', 'حاسبة خلط المبيد', 'المركز والماية وعدد التانكات للرش.'),
 'weld-cost':      ('farm', 'حاسبة تكلفة اللحام', 'السلك والإلكترود والوقت وتكلفة المتر.'),
 'key-bitting':    ('farm', 'حاسبة نظام المفاتيح', 'عدد الاحتمالات والمفاتيح اللي تغطي نظام أقفال.'),
 'lye-calc':       ('farm', 'حاسبة الصابون', 'الصودا والزيت ونسبة الزيادة الآمنة.'),
 'ac-sizing':      ('home', 'حاسبة التكييف', 'قدرة التكييف بالوحدة اللي تناسب الأوضة والكهربا في الشهر.'),
 'fabric-yardage': ('farm', 'حاسبة قماش الخياطة', 'أمتار القماش المطلوبة لقطعة من المقاس والباترون.'),
 'falcon-weight':  ('farm', 'حاسبة وزن الصقر', 'غذاء الصقر اليومي والأيام لحد وزن الطيران.'),
 'break-even':     ('money', 'حاسبة نقطة التعادل', 'كام وحدة تبيعها عشان تغطي التكاليف.'),
 'loan-payment':   ('money', 'حاسبة القرض', 'القسط الشهري وإجمالي الفوايد على المبلغ.'),
 'working-days':   ('money', 'حاسبة أيام العمل', 'بين تاريخين كام يوم عمل ولو عايز ميعاد بعد كام يوم.'),
 'kid-growth':     ('health', 'حاسبة نمو الطفل', 'الطول والوزن المتوقع لعمر الطفل.'),
 'one-rep-max':    ('health', 'حاسبة أقصى وزن', 'أقصى وزن ترفعه مرة واحدة من تكراراتك.'),
 'pace-calculator':('health', 'حاسبة السرعة', 'السرعة والوقت للمسافة اللي بتحب تجريها.'),
 'sleep-planner':  ('health', 'حاسبة النوم', 'مواعيد النوم والصحى على دورات النوم.'),
 'lens-power':     ('health', 'حاسبة النظارة', 'قراءة الوصفة وتحويلها لمقاس عدسة.'),
 'weather-feels':  ('health', 'حاسبة الإحساس بالحرارة', 'الحرارة اللي بتحسها من الحرارة والرطوبة والهوا.'),
 'anchor-rode':    ('travel', 'حاسبة مرساة المركب', 'طول الحبل ومسافة السلسلة للرسو الآمن.'),
 'flight-arrival': ('travel', 'حاسبة وصول الطيارة', 'وصولك بالساعة المحلية وفارق التوقيت.'),
 'fuel-cost':      ('travel', 'حاسبة البنزين', 'تكلفة المشوار واللترات والفرق بين العربيات.'),
 'moto-gearing':   ('travel', 'حاسبة تروس الموتوسيكل', 'التروس والسرعة على كل نقلة.'),
 'tyre-cost':      ('travel', 'حاسبة تكلفة الكاوتش', 'تكلفة الكيلومتر والفرق بين الكاوتش الجديد والمفروز.'),
 'aquarium-planner':('home', 'حاسبة حوض السمك', 'حجم الحوض والسخان والفلتر المناسب.'),
 'bread-dough':    ('home', 'حاسبة عجين العيش', 'الدقيق والماية والخميرة لعدد الأرغفة.'),
 'curtain-fabric': ('home', 'حاسبة قماش الستائر', 'أمتار القماش والتفصيل للشبابيك.'),
 'gas-cylinder':   ('home', 'حاسبة أنبوبة البوتاجاز', 'الأنبوبة بتقعد قد إيه وتكلفة الطبخ.'),
 'pan-converter':  ('home', 'حاسبة مقاسات الصواني', 'تحويل مقاس الصينية والكمية والوقت.'),
 'pet-planner':    ('home', 'حاسبة أكل الحيوانات', 'كمية الأكل اليومية وسعرها للقطة أو الكلب.'),
 'sofa-recover':   ('home', 'حاسبة تجديد الكنب', 'القماش والإسفنج والمصنعية لتجديد الكنب.'),
 'tv-distance':    ('home', 'حاسبة مسافة التلفزيون', 'المسافة المناسبة لمقاس الشاشة والدقة.'),
 'room-reverb':    ('home', 'حاسبة صدى الصوت', 'زمن الصدى ومعالجة الصوت في الأوضة.'),
 'download-time':  ('study', 'حاسبة وقت التحميل', 'الملف بياخد قد إيه على سرعة النت عندك.'),
 'final-grade':    ('study', 'حاسبة الدرجة النهائية', 'الدرجة اللي محتاجها في الامتحان النهائي.'),
 'language-hours': ('study', 'حاسبة ساعات اللغة', 'كام ساعة محتاج توصل لمستوى معين في لغة.'),
 'music-practice': ('study', 'حاسبة تدريب الموسيقى', 'خطة تدريب على الآلة بالمقاطع والسرعة.'),
 'unit-switch':    ('study', 'حاسبة تحويل الوحدات', 'تحويل بين وحدات الطول والوزن والحجم.'),
 'plant-spacing':  ('farm', 'حاسبة مسافات الزرع', 'عدد الشتلات في المساحة والمسافة بينهم.'),
}

ORDER = ['water-power', 'build', 'print', 'farm', 'money', 'home', 'health', 'travel', 'study']

EXTERNAL = {'printcheck', 'stockpicker', 'labelsize', 'flyer-sizes'}
EXTERNAL_TITLES = {'printcheck': 'PrintCheck', 'stockpicker': 'StockPicker', 'labelsize': 'LabelSize', 'flyer-sizes': 'Flyer sizes'}


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def write(path, s):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(s)


def title_of(slug):
    p = os.path.join(ROOT, slug, 'index.html')
    if not os.path.exists(p):
        return slug
    m = re.search(r'<title>(.*?)</title>', read(p), re.S)
    t = html.unescape(m.group(1)).strip() if m else slug
    return t


def url_of(slug):
    return (BASE + slug + '/') if slug not in EXTERNAL else ('https://ehabgmagency-del.github.io/' + slug + '/')


def related(slug):
    cat = TOOLS[slug][0]
    same = [s for s in TOOLS if TOOLS[s][0] == cat and s != slug and (s in existing or s in EXTERNAL)]
    if not same:
        return []
    i = list(TOOLS).index(slug) if slug in TOOLS else 0
    same.sort(key=lambda s: (list(TOOLS).index(s) - i) % len(TOOLS))
    return same[:4]


def graph(slug, name_ar, desc_ar, en_title, ar_title):
    cat = TOOLS[slug][0]
    url = url_of(slug)
    rel = [{'@type': 'WebApplication', 'name': TOOLS[s][1] or s, 'url': url_of(s)} for s in related(slug)]
    g = [{
        '@type': 'Organization', '@id': AGENCY + '/#org', 'name': 'EhabGM & El7elm',
        'alternateName': 'EhabGM Agency', 'url': AGENCY,
        'founder': {'@id': AGENCY + '/#ehab'},
        'contactPoint': {'@type': 'ContactPoint', 'telephone': '+201022679250', 'contactType': 'customer service', 'areaServed': 'EG'},
        'sameAs': [AGENCY] + SAME_AS,
    }, {
        '@type': 'Person', '@id': AGENCY + '/#ehab', 'name': 'Ehab Mohamed',
        'jobTitle': 'Founder, EhabGM Agency', 'url': AGENCY,
        'worksFor': {'@id': AGENCY + '/#org'},
        'sameAs': SAME_AS,
    }, {
        '@type': 'WebApplication', 'name': en_title, 'alternateName': ar_title,
        'url': url, 'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Any',
        'inLanguage': ['ar', 'en'],
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EGP'},
        'description': desc_ar,
        'author': {'@id': AGENCY + '/#ehab'}, 'publisher': {'@id': AGENCY + '/#org'},
        'isPartOf': {'@type': 'WebSite', 'name': 'EhabGM tools', 'url': BASE},
        'about': rel,
    }, {
        '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'أدوات EhabGM', 'item': BASE},
            {'@type': 'ListItem', 'position': 2, 'name': CATS[cat][0], 'item': BASE + '#' + cat},
            {'@type': 'ListItem', 'position': 3, 'name': name_ar, 'item': url},
        ],
    }]
    return '<script type="application/ld+json">\n' + json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False) + '\n</script>'


def links_block(slug, ar=False):
    cat = TOOLS[slug][0]
    rel = related(slug)
    suffix = 'ar/' if ar else ''
    def href_of(s):
        if s in EXTERNAL:
            return 'https://ehabgmagency-del.github.io/%s/%s' % (s, suffix)
        return '../%s/%s' % (s, suffix)
    def en_name_of(s):
        return EXTERNAL_TITLES.get(s) or title_of(s).split(' · ')[0]
    items = ''.join(
        '<a href="%s" data-en="%s" data-ar="%s">%s</a>' % (
            href_of(s), html.escape(en_name_of(s)), html.escape(TOOLS[s][1] or s), html.escape(TOOLS[s][1] or s))
        for s in rel)
    back = ('<a href="../" data-en="All tools" data-ar="كل الأدوات">كل الأدوات</a>'
            '<a href="../#%s" data-en="Category: %s" data-ar="القسم: %s">القسم: %s</a>' % (
                cat, html.escape(CATS[cat][1]), html.escape(CATS[cat][0]), html.escape(CATS[cat][0])))
    return ('<!--seo-links-->'
            '<section class="byline" style="margin:34px 0 0;padding:18px 20px;border:1px solid var(--line);border-radius:14px;background:#fbfbfd">'
            '<h2 style="margin:0 0 10px;font-size:16px" data-en="More tools in this category" data-ar="أدوات تانية في نفس القسم">أدوات تانية في نفس القسم</h2>'
            '<p style="margin:0 0 14px;font-size:14.5px;line-height:1.7;display:flex;gap:16px;flex-wrap:wrap">%s</p>'
            '<p style="margin:0 0 12px;font-size:14px;line-height:1.7;display:flex;gap:16px;flex-wrap:wrap">%s</p>'
            '<p style="margin:0;font-size:14.5px;line-height:1.6" '
            'data-en="Made by EhabGM, the print and design studio in Helwan, Cairo that builds these tools between jobs. Every number is computed in your browser: nothing is sent anywhere and there is no signup." '
            'data-ar="الأداة دي صنعها EhabGM، مطبعة واستوديو تصميم في حلوان، القاهرة، وبيعمل الأدوات دي بين الشغل. كل رقم بيتحسب جوه المتصفح: مفيش حاجة بتتبعت ولا فيه تسجيل.">'
            'Made by EhabGM, the print and design studio in Helwan, Cairo that builds these tools between jobs. Every number is computed in your browser: nothing is sent anywhere and there is no signup.</p>'
            '</section><!--/seo-links-->' % (items, back))


def inject(slug, path, ar):
    s = read(path)
    ar_title = TOOLS.get(slug, ('', slug, ''))[1]
    en_title = title_of(slug)
    desc = TOOLS.get(slug, ('', '', ''))[2]
    g = graph(slug, ar_title, desc, en_title, ar_title)
    s = re.sub(r'<!--seo-graph-->.*?<!--/seo-graph-->', '', s, flags=re.S)
    s = s.replace('</head>', '<!--seo-graph-->' + g + '<!--/seo-graph-->\n</head>', 1)
    s = re.sub(r'<!--seo-links-->.*?<!--/seo-links-->', '', s, flags=re.S)
    block = links_block(slug, ar)
    if '<footer class="site">' in s:
        s = s.replace('<footer class="site">', block + '\n\n<footer class="site">', 1)
    else:
        s = s.replace('</body>', block + '\n</body>', 1)
    write(path, s)


existing = [d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)) and os.path.exists(os.path.join(ROOT, d, 'index.html'))]
changed = []
for slug in TOOLS:
    if slug not in existing:
        continue
    inject(slug, os.path.join(ROOT, slug, 'index.html'), False)
    arp = os.path.join(ROOT, slug, 'ar', 'index.html')
    if os.path.exists(arp):
        inject(slug, arp, True)
    changed.append(slug)

# ---------------- hub ----------------
def esc(x):
    return html.escape(x, quote=True)


def present(slug):
    return slug in existing or slug in EXTERNAL


rows = []
for slug in TOOLS:
    if not present(slug):
        continue
    cat, ar_name, ar_desc = TOOLS[slug]
    if not ar_name:
        continue
    en_title = title_of(slug)
    en_name = en_title.split(' · ')[0]
    has_ar = slug not in EXTERNAL and os.path.exists(os.path.join(ROOT, slug, 'ar', 'index.html'))
    rows.append(dict(slug=slug, cat=cat, ar_name=ar_name, ar_desc=ar_desc, en_name=en_name,
                     ar=url_of(slug) + ('ar/' if has_ar else ''), en=url_of(slug), has_ar=has_ar,
                     hay=(ar_name + ' ' + ar_desc + ' ' + en_name + ' ' + slug).lower()))

sections = []
for cat in ORDER:
    items = [r for r in rows if r['cat'] == cat]
    if not items:
        continue
    cards = []
    for r in items:
        ar_link = ('<a class="go" href="%s" data-en="عربي" data-ar="عربي">عربي</a>' % r['ar']) if r['has_ar'] else '<span class="only" data-en="English only" data-ar="إنجليزي">إنجليزي</span>'
        cards.append(
            '<article class="card" data-hay="%s">'
            '<h3><a href="%s" data-en="%s" data-ar="%s">%s</a></h3>'
            '<p data-en="%s" data-ar="%s">%s</p>'
            '<div class="links">%s<a class="go" href="%s" data-en="English" data-ar="English">English</a></div>'
            '</article>' % (
                esc(r['hay']), r['en'], esc(r['en_name']), esc(r['ar_name']), esc(r['ar_name']),
                esc(r['ar_desc']), esc(r['ar_desc']), esc(r['ar_desc']),
                ar_link, r['en']))
    ar_anchor = CATS[cat][0].replace(' ', '-')
    sections.append('<a id="%s"></a><section id="%s" class="sec"><h2><span data-en="%s" data-ar="%s">%s</span>'
                    '<small>%d</small></h2><div class="cards">%s</div></section>' % (
                        ar_anchor, cat, CATS[cat][1], CATS[cat][0], CATS[cat][0], len(items), ''.join(cards)))

item_list = [{'@type': 'ListItem', 'position': i + 1, 'name': r['ar_name'], 'url': r['en']}
             for i, r in enumerate(rows)]
hub_schema = json.dumps({'@context': 'https://schema.org', '@graph': [
    {'@type': 'WebSite', 'name': 'أدوات EhabGM', 'alternateName': 'EhabGM tools', 'url': BASE,
     'inLanguage': 'ar',
     'potentialAction': {'@type': 'SearchAction',
                         'target': {'@type': 'EntryPoint', 'urlTemplate': BASE + '?q={search_term_string}'},
                         'query-input': 'required name=search_term_string'}},
    {'@type': 'Organization', 'name': 'EhabGM & El7elm', 'url': AGENCY,
     'sameAs': SAME_AS,
     'founder': {'@type': 'Person', 'name': 'Ehab Mohamed', 'sameAs': SAME_AS},
     'contactPoint': {'@type': 'ContactPoint', 'telephone': '+201022679250', 'contactType': 'customer service'}},
    {'@type': 'ItemList', 'name': 'أدوات EhabGM', 'numberOfItems': len(item_list), 'itemListElement': item_list},
]}, ensure_ascii=False)

hub = '''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>أدوات EhabGM · %d حاسبة عربية مجانية بأرقام محسوبة</title>
<meta name="description" content="%d أداة عربية مجانية من EhabGM: حاسبات للطباعة والبناء والمية والكهربا والمزرعة والفلوس والصحة، كل رقم بيتحسب جوه المتصفح من غير تسجيل.">
<meta name="robots" content="index,follow">
<link rel="canonical" href="%s">
<meta property="og:title" content="أدوات EhabGM · %d حاسبة عربية مجانية">
<meta property="og:description" content="حاسبات عربية للطباعة والبناء والمية والكهربا والمزرعة والفلوس، كل رقم محسوب جوه المتصفح.">
<meta property="og:type" content="website">
<meta property="og:url" content="%s">
<meta property="og:locale" content="ar_EG">
<link rel="alternate" hreflang="ar" href="%s">
<link rel="alternate" hreflang="x-default" href="%s">
<link rel="stylesheet" href="style.css">
<style>
  .hero{margin:26px 0 0}
  .search{display:flex;gap:10px;margin:20px 0 0;flex-wrap:wrap}
  .search input{flex:1 1 260px;padding:13px 16px;border:1px solid var(--line);border-radius:12px;font:inherit;background:#fff}
  .search input:focus{outline:2px solid var(--acc);outline-offset:1px}
  .count{font-size:13.5px;color:var(--mut);margin:10px 0 0}
  .sec{margin:34px 0 0;scroll-margin-top:20px}
  .sec h2{font-size:17px;margin:0 0 14px;display:flex;align-items:baseline;gap:10px}
  .sec h2 small{font-size:12px;color:var(--mut);font-weight:600}
  .cards{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(280px,1fr))}
  article.card{border:1px solid var(--line);border-radius:14px;padding:16px 18px;background:#fff}
  article.card h3{margin:0 0 6px;font-size:16.5px;line-height:1.35}
  article.card h3 a{color:inherit;text-decoration:none}
  article.card p{margin:0;color:var(--ink2);font-size:14px;line-height:1.6}
  article.card .links{display:flex;gap:12px;margin:12px 0 0;font-size:13px}
  article.card .links .go{color:var(--acc);font-weight:700;text-decoration:none}
  .hidden{display:none}
  article.card .only{color:var(--mut);font-weight:600}
  .empty{display:none;margin:26px 0;padding:18px;border:1px dashed var(--line);border-radius:12px;color:var(--mut)}
</style>
<!--seo-graph--><script type="application/ld+json">
%s
</script><!--/seo-graph-->
</head>
<body>
<header class="bar"><div class="wrap">
  <a class="logo" href="./"><i></i> EhabGM tools</a>
  <nav>
    <a href="https://www.ehabgmagency.online" data-en="EhabGM" data-ar="EhabGM">EhabGM</a>
    <button class="lang" id="langBtn">English</button>
  </nav>
</div></header>

<main class="wrap">
  <div class="hero">
    <h1 data-en="EhabGM tools · %d Arabic calculators that compute real numbers" data-ar="أدوات EhabGM · %d حاسبة عربية بأرقام محسوبة">أدوات EhabGM · %d حاسبة عربية بأرقام محسوبة</h1>
    <p class="sub" data-en="Calculators for the questions people actually ask: what a print job costs, how many blocks a wall takes, how many fish a pond carries, what a loan really costs. Every one is Arabic and English, every number is computed in your browser, nothing is uploaded and there is no signup." data-ar="حاسبات للأسئلة اللي الناس بتسألها فعلاً: الطباعة بتكلف كام، الحيطة بتاخد كام بلوك، الحوض بيشيل كام سمكة، القرض بيكلف كام. كل أداة عربي وإنجليزي، وكل رقم بيتحسب جوه المتصفح، مفيش حاجة بتترفع ومفيش تسجيل.">حاسبات للأسئلة اللي الناس بتسألها فعلاً: الطباعة بتكلف كام، الحيطة بتاخد كام بلوك، الحوض بيشيل كام سمكة، القرض بيكلف كام. كل أداة عربي وإنجليزي، وكل رقم بيتحسب جوه المتصفح، مفيش حاجة بتترفع ومفيش تسجيل.</p>
    <div class="search">
      <input id="q" type="search" autocomplete="off" placeholder="دوّر على أداة: طباعة، سيراميك، قرض، سمك…" aria-label="بحث في الأدوات">
    </div>
    <p class="count" id="count"></p>
  </div>
  <p class="empty" id="empty" data-en="Nothing matches that. Try a shorter word." data-ar="مفيش أداة بالاسم ده. جرّب كلمة أقصر.">مفيش أداة بالاسم ده. جرّب كلمة أقصر.</p>
%s
  <section class="byline" style="margin:40px 0 0;padding:20px;border:1px solid var(--line);border-radius:14px;background:#fbfbfd">
    <p style="margin:0;font-size:14.5px;line-height:1.7" data-en="These tools are made by EhabGM, a print, design and digital services studio in Helwan, Cairo, run by Ehab Mohamed. They exist because the same questions come up in the shop every week: what a job costs, what size a file has to be, how much material to buy. If you need the job done rather than the sum, the studio does that too." data-ar="الأدوات دي بيعملها EhabGM، مطبعة واستوديو تصميم وخدمات رقمية في حلوان، القاهرة، بيديرها إيهاب محمد. موجودة لأن نفس الأسئلة بتتكرر في المطبعة كل أسبوع: الشغل بيكلف كام، الملف مقاسه إيه، الخامة تكفي كام. ولو محتاج الشغل نفسه مش الحساب، الاستوديو بيعمله.">الأدوات دي بيعملها EhabGM، مطبعة واستوديو تصميم وخدمات رقمية في حلوان، القاهرة، بيديرها إيهاب محمد. موجودة لأن نفس الأسئلة بتتكرر في المطبعة كل أسبوع: الشغل بيكلف كام، الملف مقاسه إيه، الخامة تكفي كام. ولو محتاج الشغل نفسه مش الحساب، الاستوديو بيعمله.</p>
  </section>
</main>

<footer class="site"><div class="wrap">
  <div class="row">
    <div><b>EhabGM &amp; El7elm</b> · <span data-en="printing, advertising, marketing and digital services, Helwan, Cairo." data-ar="طباعة وإعلان وتسويق وخدمات رقمية، حلوان، القاهرة.">طباعة وإعلان وتسويق وخدمات رقمية، حلوان، القاهرة.</span></div>
    <div><a href="https://www.ehabgmagency.online/order" data-en="Get a quote →" data-ar="اطلب عرض سعر ←">اطلب عرض سعر ←</a></div>
  </div>
  <div style="margin-top:14px;font-size:13px"><a href="https://www.ehabgmagency.online">ehabgmagency.online</a> · <span>WhatsApp <a href="https://wa.me/201022679250">+20 1022679250</a></span> · <a href="mailto:ehab@ehabgm.space">ehab@ehabgm.space</a></div>
  <div class="credit" data-en="Made by EhabGM" data-ar="صنع بواسطة EhabGM">صنع بواسطة EhabGM</div>
</div></footer>
<script>
(function(){
  var KEY='ehabgm-lang';
  function apply(lang){
    var ar = lang==='ar';
    document.documentElement.lang = ar?'ar':'en';
    document.documentElement.dir = ar?'rtl':'ltr';
    document.querySelectorAll('[data-en]').forEach(function(el){
      var v = el.getAttribute(ar?'data-ar':'data-en');
      if(v!==null) el.innerHTML = v;
    });
    var btn=document.getElementById('langBtn');
    if(btn) btn.textContent = ar?'English':'العربية';
    var q=document.getElementById('q');
    if(q) q.placeholder = ar?'دوّر على أداة: طباعة، سيراميك، قرض، سمك…':'Search a tool: print, tiles, loan, fish…';
    try{localStorage.setItem(KEY,lang);}catch(e){}
    document.dispatchEvent(new CustomEvent('langchange',{detail:{lang:lang}}));
  }
  window.setLang=apply;
  document.addEventListener('DOMContentLoaded',function(){
    var saved=null; try{saved=localStorage.getItem(KEY);}catch(e){}
    var qq=new URLSearchParams(location.search).get('lang');
    apply(qq||saved||'ar');
    var btn=document.getElementById('langBtn');
    if(btn) btn.addEventListener('click',function(){
      apply(document.documentElement.lang==='ar'?'en':'ar');
    });
  });
})();
</script>
<script>
(function(){
  var q=document.getElementById('q'), count=document.getElementById('count'), empty=document.getElementById('empty');
  var cards=[].slice.call(document.querySelectorAll('article.card'));
  var secs=[].slice.call(document.querySelectorAll('section.sec'));
  var total=cards.length;
  function label(n){ var ar=document.documentElement.lang!=='en'; count.textContent = ar ? (n+' أداة'+(n===1?'':' من '+total)) : (n+' tool'+(n===1?'':'s')+' of '+total); }
  function filter(){
    var v=(q.value||'').trim().toLowerCase();
    var shown=0;
    cards.forEach(function(c){
      var hit = !v || c.getAttribute('data-hay').indexOf(v)>=0;
      c.classList.toggle('hidden', !hit); if(hit) shown++;
    });
    secs.forEach(function(s){
      var any=s.querySelector('article.card:not(.hidden)');
      s.classList.toggle('hidden', !any);
    });
    empty.style.display = shown? 'none':'block';
    label(shown);
  }
  q.addEventListener('input', filter);
  document.addEventListener('langchange', filter);
  filter();
  var m=/[?&]q=([^&]*)/.exec(location.search);
  if(m){ q.value=decodeURIComponent(m[1].replace(/\\+/g,' ')); filter(); }
})();
</script>
</body>
</html>
''' % (len(rows), len(rows), BASE, len(rows), BASE, BASE, BASE, hub_schema, len(rows), len(rows), len(rows), '\n'.join(sections))

write(os.path.join(ROOT, 'index.html'), hub)

# ---------------- sitemap ----------------
entries = []
for slug in TOOLS:
    if not present(slug):
        continue
    u = url_of(slug)
    ar = slug not in EXTERNAL and os.path.exists(os.path.join(ROOT, slug, 'ar', 'index.html'))
    alt = ('\n    <xhtml:link rel="alternate" hreflang="en" href="%s"/>\n    <xhtml:link rel="alternate" hreflang="ar" href="%sar/"/>\n    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % (u, u, u)) if ar else ''
    entries.append('  <url><loc>%s</loc>%s</url>' % (u, alt))
    if ar:
        entries.append('  <url><loc>%sar/</loc>%s</url>' % (u, alt))
entries.append('  <url><loc>%s</loc></url>' % BASE)
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(entries) + '\n</urlset>\n'
write(os.path.join(ROOT, 'sitemap.xml'), sm)

# ---------------- llms.txt ----------------
lines = ['# أدوات EhabGM / EhabGM tools', '',
         '> حاسبات عربية وإنجليزية مجانية من EhabGM (مطبعة واستوديو تصميم في حلوان، القاهرة). كل رقم بيتحسب جوه المتصفح، مفيش تسجيل ومفيش رفع بيانات.',
         '> Free Arabic and English calculators from EhabGM, a print and design studio in Helwan, Cairo. Every number is computed in the browser; no signup, nothing uploaded.', '',
         'المالك / Owner: Ehab Mohamed (EhabGM Agency) — %s' % AGENCY,
         'اللغات / Languages: ar, en', 'عدد الأدوات / Tools: %d' % len(rows), '']
for cat in ORDER:
    items = [r for r in rows if r['cat'] == cat]
    if not items:
        continue
    lines.append('## %s / %s' % (CATS[cat][0], CATS[cat][1]))
    for r in items:
        lines.append('- [%s](%s): %s' % (r['ar_name'], r['en'], r['ar_desc']))
    lines.append('')
lines.append('## ملاحظات / Notes')
lines.append('- كل أداة صفحة عربي على /ar/ لما تكون متاحة، والإنجليزي على المسار الأساسي.')
lines.append('- الأرقام كلها من صيغ مكتوبة في الكود، ومفيش وعود أو أرقام مخترعة.')
write(os.path.join(ROOT, 'llms.txt'), '\n'.join(lines) + '\n')

print('tools in hub:', len(rows), '| pages touched:', len(changed), '| sitemap urls:', len(entries))

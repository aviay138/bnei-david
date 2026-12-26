"""Builds shop.html and shop-en.html from BOOKS, reusing the header, footer and styles of index.html / en.html.
Add a book: put its photo in img/, add an entry to BOOKS, run `python3 tools/shop.py`.
price: number in shekels, or None while unknown. img: (file, width, height), or None."""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://bneidavid.avihaydigital.com/'
BOOKS = [
    dict(id='tzinorot', price=None, img=None,
         he=('מגילת הצינורות', 'מגילת אסתר עם ציורים של אברהם גיא', 'הוצאת המעבר'),
         en=('The Scroll of Pipes', 'The Book of Esther with paintings by Avraham Guy (Megillat HaTzinorot)', 'HaMaavar Publishing')),
]
TXT = {
 'he': dict(src='index.html', out='shop.html', other='shop-en.html', title='חנות הספרים | בני דוד פלורנטין', h='החנות',
    lead='הספרים של אברהם גיא, ישר מבני דוד בפלורנטין.', desc='חנות הספרים של בני דוד: ספרים מצוירים של אברהם גיא, בהזמנה ישירה מבית הכנסת בפלורנטין, תל אביב.',
    buy='להזמנה בוואטסאפ', ask='המחיר יתווסף בקרוב', photo='תמונת הספר תתווסף כאן', how='איך מזמינים?', steps='לוחצים על ״להזמנה בוואטסאפ״ ליד הספר, ואנחנו חוזרים אליכם לתאם תשלום ומסירה.', cover='כריכת הספר'),
 'en': dict(src='en.html', out='shop-en.html', other='shop.html', title='Book shop | Bnei David Florentin', h='The shop',
    lead='Avraham Guy’s books, straight from Bnei David in Florentin.', desc='The Bnei David book shop: illustrated books by Avraham Guy, ordered directly from the synagogue in Florentin, Tel Aviv.',
    buy='Order on WhatsApp', ask='Price coming soon', photo='Book photo goes here', how='How do I order?', steps='Tap “Order on WhatsApp” next to the book and we’ll get back to you to arrange payment and delivery.', cover='Cover of'),
}
CSS = """<style>
#shop{padding-top:clamp(40px,5vw,72px)}
#shop .lead{margin-top:22px;font-size:1.375rem}
#shop h1{margin:0;font:900 clamp(4rem,11vw,9rem)/.95 Dfus,Ruhl,serif}
.books{display:grid;gap:64px;margin:64px 0 0;padding:0;list-style:none}
.book{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:36px clamp(32px,6vw,90px);align-items:center}
.book h2{font-size:clamp(2.5rem,5vw,4.25rem)}.book .sub{font-size:1.375rem;margin-top:14px}.book .pub{margin-top:4px}
.price{font:900 3.25rem/1 Dfus,Ruhl,serif;font-variant-numeric:lining-nums;margin:26px 0 24px}.price.soon{font-size:1.75rem;color:var(--red)}
.book .pic img{object-fit:contain;max-height:620px}
.empty{aspect-ratio:4/3;display:grid;place-items:center;text-align:center;padding:20px;border:2px dashed var(--ink)}
.how{background:var(--sun)}
@media(max-width:760px){.book{grid-template-columns:minmax(0,1fr)}}
</style>
"""
def one(pat, s):
    m = re.search(pat, s, re.S); assert m, pat; return m.group(0)
def book(b, l, t, i):
    name, sub, pub = b[l]
    if b['img']:
        f, w, h = b['img']; pic = f'<img src="img/{f}" width="{w}" height="{h}" alt="{t["cover"]} {name}">'
    else: pic = f'<div class="empty hand">{t["photo"]}</div>'
    price = f'<p class="price">₪{b["price"]}</p>' if b['price'] else f'<p class="price soon">{t["ask"]}</p>'
    col = ('var(--blue)', 'var(--red)', 'var(--sun)')[i % 3]
    return f'''<li class="book" id="{b['id']}"><div class="layer"><div class="scrap" style="background:{col};width:62%;height:70%;top:-26px;left:-20px;transform:rotate(-5deg)"></div><div class="scrap dots" style="width:32%;height:34%;bottom:-24px;right:-14px;transform:rotate(6deg)"></div><figure class="pic" style="--r:1.4deg">{pic}</figure></div>
<div><h2>{name}</h2><p class="sub">{sub}</p><p class="pub">{pub}</p>{price}<a class="btn wa" data-he="היי, אשמח להזמין את הספר ״{b['he'][0]}״" data-en="Hi, I’d like to order the book “{b['en'][0]}”" href="https://wa.me/972587943647">{t["buy"]}</a></div></li>'''
for l, t in TXT.items():
    s = (ROOT/t['src']).read_text('utf8')
    head = s[:s.index('<header>')]
    head = re.sub(r'<title>.*?</title>', f'<title>{t["title"]}</title>', head)
    head = re.sub(r'<meta name="(claude:search|google-site-verification)"[^>]*>\n', '', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1]+t['desc'], head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m[1]+t['desc'], head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1]+t['title'], head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1]+SITE+t['out'], head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m[1]+SITE+t['out'], head)
    head = re.sub(r'<link rel="alternate".*?\n', f'<link rel="alternate" hreflang="he" href="{SITE}shop.html"><link rel="alternate" hreflang="en" href="{SITE}shop-en.html">\n', head)
    home = t['src']
    def fix(x): return re.sub(r'href="#(?!main)', f'href="{home}#', x)
    header = fix(one(r'<header>.*?</header>', s))
    header = re.sub(r'(<a class="lang" href=")[^"]*', lambda m: m[1]+t['other'], header)
    header = header.replace(f'class="shop" href="{t["out"]}"', f'class="shop" aria-current="page" href="{t["out"]}"')
    foot = one(r'<style>\s*footer\{.*?</style>', s) if re.search(r'<style>\s*footer\{', s) else '<style>'+one(r'footer\{display:flex[^\n]*', s)+'</style>'
    foot += ''.join('<style>'+x+'</style>' for x in re.findall(r'^(?:@media[^\n]*)?\.bar\{[^\n]*', s, re.M) if x not in foot)
    tail = fix(s[s.index('<footer>'):s.index('<script>', s.index('<footer>'))])
    js = one(r"document\.querySelectorAll\('\.wa'\)[^\n]*", s)
    menu = s[s.index('/* תפריט / menu */'):s.index('times(); wall();')]
    main = f'''<main id="main" tabindex="-1">
{CSS}<section id="shop"><div class="in"><h1>{t["h"]}</h1><p class="lead">{t["lead"]}</p>
<ul class="books">
{chr(10).join(book(b, l, t, i) for i, b in enumerate(BOOKS))}
</ul></div></section>
<section class="how t b" style="--tear:url(img/tear-paper.svg);--flip:1"><div class="in two"><h2>{t["how"]}</h2><p style="font-size:1.25rem">{t["steps"]}</p></div></section>
</main>
'''
    page = head+header+'\n'+main+foot+'\n'+tail+f"<script>\n{{\nconst $=i=>document.getElementById(i), root=document.documentElement;\n{js}\n{menu}}}\n</script>\n</body>\n</html>\n"
    (ROOT/t['out']).write_text(page, 'utf8'); print(t['out'], len(page))

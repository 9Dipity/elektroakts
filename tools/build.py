"""Writes every page of the site. Run from the repo root: python tools/build.py

Change these settings, run it again, then commit.
"""
import json, html
from pathlib import Path

NAME = "Elektroakts"
DOMAIN = ""              # "elektroakts.lv" once it is bought. Writes CNAME.
LIVE = False             # True lets Google index the site. Needs DOMAIN.
PHONE = "+371 20032927"
EMAIL = "arturs@datacraft.lv"
GOOGLE_VERIFY = ""       # Search Console code, if verified by meta tag
CLOUDFLARE_TOKEN = ""    # Cloudflare Web Analytics
UMAMI_ID = ""            # Umami website id

# group -> (name, price in EUR, unit). Work only, materials are extra.
PRICES = {
    "Rozetes un slēdži": [
        ("Rozetes nomaiņa", 12, "gab."), ("Slēdža nomaiņa", 12, "gab."),
        ("Rozete vai slēdzis sagatavotā kārbā", 9, "gab."),
        ("Pārslēdzis vai krustslēdzis", 14, "gab."), ("Gaismas regulators (dimmeris)", 15, "gab."),
        ("Rozete elektriskajai plītij", 18, "gab."), ("Interneta vai TV rozete", 18, "gab."),
        ("Kustības vai krēslas sensors", 20, "gab.")],
    "Gaismekļi": [
        ("Lustra vai griestu gaismeklis gatavā vietā", 30, "gab."), ("Sienas lampa", 20, "gab."),
        ("Iebūvēts griestu gaismeklis", 12, "gab."), ("Āra gaismeklis vai prožektors", 25, "gab."),
        ("LED lente", 10, "m"), ("Lustras salikšana", 15, "gab."), ("Vecā gaismekļa noņemšana", 10, "gab.")],
    "Sadalne": [
        ("Automātslēdža nomaiņa", 12, "gab."), ("Noplūdes strāvas aizsardzība", 18, "gab."),
        ("Impulsa vai cits relejs", 15, "gab.")],
    "Sadzīves tehnika": [
        ("Plīts virsma vai cepeškrāsns", 40, "gab."), ("Tvaika nosūcējs", 35, "gab."),
        ("Elektriskais dvieļu žāvētājs", 45, "gab."), ("Durvju zvans ar pogu", 20, "kompl.")],
    "Jauns punkts esošajā instalācijā": [
        ("Jauna rozete vai slēdzis, pieslēgšana", 20, "gab."), ("Kārbas vieta ģipškartonā", 7, "gab."),
        ("Kārbas vieta ķieģelī vai betonā", 10, "gab."), ("Rieva ķieģelī", 7, "m"), ("Rieva betonā", 10, "m"),
        ("Kabeļa ieguldīšana", 2, "m")],
    "Bojājumi un stundu darbs": [
        ("Bojājuma meklēšana, pirmā stunda", 45, ""), ("Cits darbs, pirmā stunda", 45, ""), ("Katra nākamā stunda", 35, "")],
}
MINIMUM = 45             # smallest order, trip within Riga included
# breakers on the front page: name in PRICES -> short label. The first one starts switched on.
PANEL = {"Rozetes nomaiņa": "Rozetes nomaiņa", "Slēdža nomaiņa": "Slēdža nomaiņa",
         "Lustra vai griestu gaismeklis gatavā vietā": "Lustra", "Iebūvēts griestu gaismeklis": "Iebūvēts gaismeklis",
         "Automātslēdža nomaiņa": "Automāt\u00adslēdzis", "Plīts virsma vai cepeškrāsns": "Plīts vai cepeškrāsns",
         "Durvju zvans ar pogu": "Durvju zvans"}

assert not LIVE or DOMAIN, "LIVE needs DOMAIN"
BASE = f"https://{DOMAIN}/" if DOMAIN else ""
TEL = PHONE.replace(" ", "")
NAV = [("sikie-elektrodarbi.html", "Ko daru"), ("cenas.html", "Cenas"), ("kontakti.html", "Kontakti")]
ACTIONS = f'<div class="actions"><a class="btn" href="tel:{TEL}">Zvanīt {PHONE}</a><a class="btn plain" href="mailto:{EMAIL}">Rakstīt e-pastu</a></div>'

def page(file, title, desc, body, faq=()):
    url = BASE + ("" if file == "index.html" else file)
    ld = [{"@context": "https://schema.org", "@type": "Electrician", "name": NAME, "legalName": "DataCraft Consulting SIA",
           "telephone": TEL, "email": EMAIL, "areaServed": ["Rīga", "Pierīga"], "priceRange": "€€",
           "address": {"@type": "PostalAddress", "addressLocality": "Rīga", "addressCountry": "LV"}, **({"url": BASE} if BASE else {})}]
    if faq:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
        body += '<section><div class="wrap"><h2>Biežāk jautātais</h2>' + "".join(
            f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq) + "</div></section>"
    head = [f'<meta name="description" content="{html.escape(desc)}">']
    if not LIVE: head.append('<meta name="robots" content="noindex">')
    if BASE: head += [f'<link rel="canonical" href="{url}">', f'<meta property="og:url" content="{url}">', f'<meta property="og:image" content="{BASE}assets/og.png">']
    head += [f'<meta property="og:title" content="{html.escape(title)}">', f'<meta property="og:description" content="{html.escape(desc)}">',
             '<meta property="og:type" content="website">', '<meta property="og:locale" content="lv_LV">']
    if GOOGLE_VERIFY: head.append(f'<meta name="google-site-verification" content="{GOOGLE_VERIFY}">')
    stats = ""
    if CLOUDFLARE_TOKEN: stats += f"<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{\"token\": \"{CLOUDFLARE_TOKEN}\"}}'></script>\n"
    if UMAMI_ID: stats += f'<script defer src="https://cloud.umami.is/script.js" data-website-id="{UMAMI_ID}"></script>\n'
    nav = "".join(f'<a href="{f}"{" aria-current=page" if f == file else ""}>{t}</a>' for f, t in NAV)
    Path(file).write_text(f'''<!DOCTYPE html>
<html lang="lv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
{chr(10).join(head)}
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/fonts.css">
<link rel="stylesheet" href="assets/style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#saturs">Pāriet uz saturu</a>
<header class="top"><div class="wrap"><a class="brand" href="index.html"><img src="favicon.svg" alt="">{NAME}</a><nav aria-label="Galvenā izvēlne">{nav}</nav></div></header>
<main id="saturs">
{body}
</main>
<footer><div class="wrap"><p>{NAME}, Rīga un Pierīga<br><a href="tel:{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
<p>Pakalpojumus sniedz DataCraft Consulting SIA<br>Reģistrācijas Nr. 40203758082</p></div></footer>
<script src="assets/panel.js" defer></script>
{stats}</body>
</html>
''', encoding="utf-8", newline="\n")

def intro(h, p, extra=""):
    return f'<section class="intro"><div class="wrap"><h1>{h}</h1><p>{p}</p>{extra}</div></section>'

cost = {n: p for rows in PRICES.values() for n, p, _ in rows}
mcbs = "".join(f'<label class="mcb"><input type="checkbox" value="{cost[n]}" data-name="{n}"{" checked" if i == 0 else ""}>'
               f'<span class="case"><span class="screw"></span><span class="slot"><span class="lever"></span></span><span class="price">{cost[n]} €</span></span>'
               f'<span class="wire"></span><span class="tag">{s}</span></label>' for i, (n, s) in enumerate(PANEL.items()))
panel = f'''<div class="wrap"><div class="board" data-min="{MINIMUM}"><fieldset class="panel"><legend>Ieslēdziet vajadzīgos darbus</legend><div class="rail">{mcbs}</div></fieldset>
<div class="sheet"><h2>Jūsu darbi</h2><ul></ul><p class="small">Materiāli nav iekļauti. Mazākais pasūtījums ir {MINIMUM} €, un tajā jau ir izbraukums Rīgā.</p>
<p class="sum"><span>Orientējoši</span><output aria-live="polite">{MINIMUM} €</output></p><div class="actions"><a class="btn" data-mail="{EMAIL}" href="mailto:{EMAIL}">Pieteikt darbu</a></div></div></div></div>'''

page("index.html", f"Elektriķis sīkiem darbiem Rīgā, cenas par gabalu | {NAME}",
     "Rozešu, slēdžu un gaismekļu nomaiņa, plīts pieslēgšana un bojājumu meklēšana Rīgā un Pierīgā. Cena par katru darbu ir redzama uzreiz.",
     intro("Elektriķis sīkiem darbiem Rīgā un Pierīgā", "Rozetes, slēdži, lampas un sadzīves tehnika. Cenu par katru darbu redzat jau tagad.") + panel + f'''
<section class="white"><div class="wrap two"><div><h2>Kā tas notiek</h2><ol class="steps"><li>Jūs atsūtāt darbu sarakstu un, ja var, fotogrāfijas.</li><li>Vienojamies par laiku un cenu.</li><li>Es atslēdzu strāvu, paveicu darbu un pārbaudu, vai viss strādā.</li><li>Jūs samaksājat pēc rēķina.</li></ol></div>
<div><h2>Zvaniet uzreiz, ja</h2><ul class="plainlist"><li>rozete, slēdzis vai vads silst;</li><li>jūtama deguma smaka;</li><li>pieskaroties ierīcei, jūtat strāvu.</li></ul><p>Ja tas ir droši, vispirms izslēdziet automātslēdzi. Ja kaut kas deg vai dūmo, zvaniet 112.</p></div></div></section>
<section><div class="wrap"><h2>Kas brauks pie jums</h2><p>Artūrs Irbītis, elektrotehniķis ar ceturtā līmeņa profesionālo kvalifikāciju un Bz elektrodrošības grupu. Kvalifikācijas eksāmenu 2026. gadā nokārtoju ar vērtējumu 10 (izcili).</p>{ACTIONS}</div></section>''')

page("sikie-elektrodarbi.html", f"Sīkie elektrodarbi dzīvoklī un mājā Rīgā | {NAME}",
     "Kādus sīkos elektrodarbus veicu Rīgā un Pierīgā: rozetes, slēdži, gaismekļi, automātslēdži, plītis un bojājumu meklēšana.",
     intro("Sīkie elektrodarbi dzīvoklī un mājā", "Nelieli darbi esošā elektroinstalācijā, bez liela remonta.", ACTIONS) + '''
<section class="white"><div class="wrap two"><div><h2>Ko daru</h2><ul class="plainlist"><li>nomainu rozetes, slēdžus un gaismekļus;</li><li>nomainu automātslēdzi vai noplūdes strāvas aizsardzību;</li><li>pievienoju plīti, cepeškrāsni un citu sadzīves tehniku;</li><li>ierīkoju papildu rozeti vai slēdzi;</li><li>meklēju, kāpēc izslēdzas aizsardzība vai nav strāvas.</li></ul></div>
<div><h2>Ko nedaru</h2><ul class="plainlist"><li>pilnu elektroinstalāciju jaunbūvē;</li><li>darbus pie skaitītāja un pirms tā, jo par tiem atbild elektrotīkla operators.</li></ul></div></div></section>''',
     [("Vai materiālus pērku es vai jūs?", "Var abējādi. Ja vēlaties konkrētu rozešu vai lampu modeli, nopērciet to pats. Pārējo varu atvest es, un materiālus rēķinā norādu atsevišķi."),
      ("Man jānomaina tikai viena rozete. Vai brauksiet?", f"Jā. Mazākais pasūtījums ir {MINIMUM} €, tāpēc izdevīgāk ir vienā reizē paveikt vairākus darbus."),
      ("Vai varat nezemētu rozeti nomainīt pret zemētu?", "Tikai tad, ja līdz rozetei ir ievilkts zemējuma vads. Ja tā nav, zemēta rozete radītu maldīgu drošības sajūtu, tāpēc vispirms jāievelk jauns kabelis.")])

rows = lambda xs: "".join(f'<tr><td>{n}</td><td>{p} €{" / " + u if u else ""}</td></tr>' for n, p, u in xs)
page("cenas.html", f"Elektriķa cenas Rīgā: rozetes, slēdži, lampas | {NAME}",
     "Elektriķa cenrādis Rīgā: rozetes un slēdža nomaiņa, lustras uzstādīšana, automātslēdža nomaiņa, plīts pieslēgšana un citi darbi.",
     intro("Cenas", f"Cenas ir par darbu, materiāli ir atsevišķi. Mazākais pasūtījums ir {MINIMUM} €, un tajā jau ir izbraukums Rīgā.") + '<div class="wrap prices">' +
     "".join(f"<div><h2>{g}</h2><table>{rows(xs)}</table></div>" for g, xs in PRICES.items()) + f'''</div>
<section><div class="wrap"><h2>Kas var mainīt cenu</h2><p>Bojāti vai pārāk īsi vadi, vecas alumīnija dzīslas, augsti griesti vai grūti pieejama vieta. Par to pateikšu pirms darba sākšanas. Ārpus Rīgas var būt maksa par ceļu, un to nosaukšu jau pirms izbraukuma.</p>{ACTIONS}</div></section>''')

page("kontakti.html", f"Kontakti | {NAME}", "Piesakiet sīkus elektrodarbus Rīgā un Pierīgā.",
     intro("Kontakti", "Zvaniet vai rakstiet. Lai uzreiz varētu nosaukt cenu, atsūtiet:", ACTIONS) + '''
<div class="wrap"><ul class="plainlist"><li>adresi;</li><li>darbu sarakstu un skaitu;</li><li>rozetes, lampas vai sadalnes fotogrāfiju;</li><li>jums ērtu laiku.</li></ul></div>''')

page("404.html", f"Lapa nav atrasta | {NAME}", "Lapa nav atrasta.", intro("Šādas lapas nav", '<a href="index.html">Atgriezties sākumā</a>'))

pages = ["index.html"] + [f for f, _ in NAV]
if BASE:
    Path("CNAME").write_text(DOMAIN + "\n", newline="\n")
    Path("sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{BASE}{'' if f == 'index.html' else f}</loc></url>\n" for f in pages) + "</urlset>\n", newline="\n")
    Path("robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", newline="\n")
print("pages:", len(pages) + 1, "| live:", LIVE, "| domain:", DOMAIN or "none")

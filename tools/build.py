"""Writes every page of the site. Run from the repo root: python tools/build.py

Change these settings, run it again, then commit.
"""
import json, html
from pathlib import Path

NAME = "Elektroakts"
DOMAIN = ""              # "elektroakts.lv" once it is bought. Writes CNAME.
LIVE = False             # True lets Google index the site. Needs DOMAIN.
CERTIFIED = False        # True only after the elektrospeciālists certificate is issued.
PHONE = "+371 20032927"
EMAIL = "arturs@datacraft.lv"
GOOGLE_VERIFY = ""       # Search Console code, if verified by meta tag
CLOUDFLARE_TOKEN = ""    # Cloudflare Web Analytics
UMAMI_ID = ""            # Umami website id

# name, short label on the breaker, price in EUR, group ("home" = choose one, "" = add-on)
PRICES = [
    ("Dzīvoklis, 1–2 istabas", "Dzīvoklis 1–2 ist.", 120, "home"),
    ("Dzīvoklis, 3 un vairāk istabas", "Dzīvoklis 3+ ist.", 150, "home"),
    ("Māja līdz 150 m²", "Māja līdz 150 m²", 240, "home"),
    ("Māja 150–250 m²", "Māja līdz 250 m²", 290, "home"),
    ("Palīgēka: pirts, garāža vai cita", "Palīgēka", 50, ""),
    ("Papildu sadalne", "Papildu sadalne", 30, ""),
    ("Zibensaizsardzība", "Zibens­aizsardzība", 60, ""),
]
SMALL = [("Izbraukums Rīgā un pirmā darba stunda", 45), ("Katra nākamā stunda", 35)]

assert not LIVE or DOMAIN, "LIVE needs DOMAIN"
BASE = f"https://{DOMAIN}/" if DOMAIN else ""
TEL = PHONE.replace(" ", "")
NAV = [("nodosana-ekspluatacija.html", "Jaunbūvēm"), ("parbaude-reizi-10-gados.html", "Reizi 10 gados"),
       ("sikie-elektrodarbi.html", "Sīkie darbi"), ("cenas.html", "Cenas"), ("kontakti.html", "Kontakti")]
NOTE = "" if CERTIFIED else ('<p class="note">Pārbaudes aktus sākšu izsniegt pēc elektrospeciālista sertifikāta saņemšanas. '
        'Pieteikties var jau tagad, un es sazināšos, tiklīdz varēšu veikt mērījumus.</p>')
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

mcbs = "".join(f'<label class="mcb"><input type="{"radio" if g else "checkbox"}" name="{g or "extra%d" % i}" value="{p}" data-name="{n}"{" checked" if i == 2 else ""}>'
               f'<span class="case"><span class="screw"></span><span class="slot"><span class="lever"></span></span><span class="price">{p} €</span></span>'
               f'<span class="wire"></span><span class="tag">{s}</span></label>' for i, (n, s, p, g) in enumerate(PRICES))
panel = f'''<div class="wrap"><div class="board"><fieldset class="panel"><legend>Ieslēdziet to, kas jāpārbauda</legend><div class="rail">{mcbs}</div></fieldset>
<div class="sheet"><h2>Jūsu pārbaude</h2><ul></ul><p class="small">Cenā ir mērījumi, kontaktu pārbaude ar termokameru un pārbaudes akti.</p>
<p class="sum"><span>Orientējoši</span><output aria-live="polite">240 €</output></p><div class="actions"><a class="btn" data-mail="{EMAIL}" href="mailto:{EMAIL}">Pieteikt pārbaudi</a></div></div></div></div>'''

page("index.html", f"{NAME}: elektroinstalācijas pārbaude un mērījumi Rīgā",
     "Elektroinstalācijas mērījumi un pārbaudes akts jaunbūvei vai dzīvoklim Rīgā un Pierīgā. Orientējošā cena uzreiz redzama.",
     intro("Elektroinstalācijas pārbaude un mērījumu akts", "Jaunai mājai pirms nodošanas ekspluatācijā un katram mājoklim reizi 10 gados. Rīgā un Pierīgā.", NOTE) + panel + f'''
<section class="white"><div class="wrap"><h2>Ko tieši mēra</h2><ul class="measures">
<li class="l"><h3>Izolācijas pretestība</h3><p>Vai vadu izolācija ir vesela un strāva nenoplūst tur, kur tai nevajadzētu.</p></li>
<li class="n"><h3>Cilpa „fāze–nulle”</h3><p>Vai īssavienojuma brīdī automātslēdzis atslēgsies pietiekami ātri.</p></li>
<li class="pe"><h3>Zemējums un savienojumi</h3><p>Vai zemējums strādā un vai metāla daļas ar to ir droši savienotas.</p></li>
</ul></div></section>
<section><div class="wrap two"><div><h2>Kā tas notiek</h2><ol class="steps"><li>Jūs atsūtāt adresi, platību un, ja ir, elektroinstalācijas shēmu.</li><li>Vienojamies par cenu un laiku. Mērījumu laikā elektrība uz brīdi jāatslēdz.</li><li>Es veicu mērījumus un parādu, ja kaut kas jālabo.</li><li>Jūs saņemat aktu ar rezultātiem.</li></ol></div>
<div><h2>Kas jums vajadzīgs?</h2><div class="links"><div><h3><a href="nodosana-ekspluatacija.html">Nododu māju ekspluatācijā</a></h3><p>Mērījumu atzinumi, kas jāpievieno pieņemšanas dokumentiem.</p></div>
<div><h3><a href="parbaude-reizi-10-gados.html">Pārbaudu dzīvokli vai māju</a></h3><p>Obligātā pārbaude reizi 10 gados, ko var prasīt arī apdrošinātājs.</p></div>
<div><h3><a href="sikie-elektrodarbi.html">Jāsalabo kaut kas neliels</a></h3><p>Rozete, slēdzis, gaismeklis vai bojājuma meklēšana.</p></div></div></div></div></section>
<section><div class="wrap"><h2>Kas brauks pie jums</h2><p>Artūrs Irbītis, elektrotehniķis ar ceturtā līmeņa profesionālo kvalifikāciju un Bz elektrodrošības grupu. Kvalifikācijas eksāmenu 2026. gadā nokārtoju ar vērtējumu 10 (izcili).</p>{ACTIONS}</div></section>''')

page("nodosana-ekspluatacija.html", f"Elektrības mērījumi mājas nodošanai ekspluatācijā | {NAME}",
     "Kādi elektroinstalācijas mērījumi vajadzīgi, nododot jaunbūvi ekspluatācijā, kas tos drīkst veikt un cik tie maksā.",
     intro("Elektrības mērījumi jaunbūves nodošanai", "Bez apstiprinātiem mērījumu atzinumiem ēku ar elektroinstalāciju ekspluatācijā nepieņem.", NOTE + ACTIONS) + '''
<section class="white"><div class="wrap two"><div><h2>Kas jāpārbauda</h2><p>Būvnormatīva LBN 261-15 53.4. apakšpunkts prasa atzinumus par:</p><ul class="plainlist"><li>vadu un kabeļu izolācijas pretestību;</li><li>cilpas „fāze–nulle” pilno pretestību;</li><li>zemējuma kontūra pretestību;</li><li>savienojumu pretestību starp zemētāju un sazemējamajām daļām.</li></ul></div>
<div><h2>Sagatavojiet pirms mērījumiem</h2><ul class="plainlist"><li>Sadalne ir pilnībā nokomplektēta.</li><li>Rozetes, slēdži un gaismekļi ir uzstādīti.</li><li>Pie sadalnes un zemējuma var brīvi piekļūt.</li><li>Ir pieejama elektroinstalācijas shēma.</li></ul></div></div></section>''',
     [("Kas drīkst veikt šos mērījumus?", "No 2025. gada 1. jūlija tos veic sertificēts elektrospeciālists, kuru sertificējusi Latvijā akreditēta institūcija. To nosaka LBN 261-15 55. punkts."),
      ("Elektroinstalāciju ierīkoju pats. Vai mērījumus tomēr var veikt?", "Jā, uzaiciniet sertificētu elektrospeciālistu. Par pārējiem dokumentiem jautājiet savas pašvaldības būvvaldei, jo elektroinstalācija jaunbūvē jāierīko sertificēta būvspeciālista vadībā."),
      ("Vai jūs parakstāt arī pašus elektromontāžas darbus?", "Nē. Es veicu mērījumus. Par elektroinstalācijas ierīkošanu atbild sertificēts būvspeciālists.")])

page("parbaude-reizi-10-gados.html", f"Elektroinstalācijas pārbaude dzīvoklim reizi 10 gados | {NAME}",
     "Elektroinstalācija dzīvoklī un mājā jāpārbauda reizi 10 gados. Ko pārbauda, kādus aktus saņemsiet un cik tas maksā.",
     intro("Elektroinstalācijas pārbaude reizi 10 gados", "Ugunsdrošības noteikumi to prasa katrā dzīvoklī un mājā. Par pārbaudi atbild īpašnieks.", NOTE + ACTIONS) + '''
<section class="white"><div class="wrap two"><div><h2>Ko saņemsiet</h2><p>Noteikumi Nr. 238 paredz divus aktus:</p><ul class="plainlist"><li>izolācijas, cilpas „fāze–nulle” un zemējuma mērījumu aktu;</li><li>kontaktu savienojumu aktu, ko sagatavo pēc pārbaudes ar termokameru.</li></ul></div>
<div><h2>Negaidiet 10 gadus, ja</h2><ul class="plainlist"><li>bieži izslēdzas automātslēdzis;</li><li>rozete, slēdzis vai vads silst;</li><li>gaisma raustās, kad ieslēdzat jaudīgu ierīci;</li><li>pieskaroties ierīcei, jūtat strāvu.</li></ul></div></div></section>''',
     [("Kā uzzināt, kad pārbaude veikta pēdējo reizi?", "Atrodiet pēdējo pārbaudes aktu. Ja akta nav vai tas ir vecāks par 10 gadiem, pārbaude jāveic."),
      ("Vai mājas pārvaldnieks pārbauda arī manu dzīvokli?", "Nē. Pārvaldnieks atbild par koplietošanas telpām, bet dzīvokļa īpašnieks par savu dzīvokli."),
      ("Kas notiek, ja atrodat bojājumu?", "Parādu, kas jālabo un cik tas ir steidzami. Pēc labojuma attiecīgo mērījumu veic vēlreiz.")])

page("sikie-elektrodarbi.html", f"Sīkie elektrodarbi un elektriķis Rīgā | {NAME}",
     "Rozešu, slēdžu un gaismekļu nomaiņa un bojājumu meklēšana dzīvokļos un mājās Rīgā un Pierīgā.",
     intro("Sīkie elektrodarbi dzīvoklī un mājā", "Nelieli darbi esošā elektroinstalācijā, bez liela remonta.", ACTIONS) + '''
<section class="white"><div class="wrap two"><div><h2>Ko daru</h2><ul class="plainlist"><li>nomainu rozetes, slēdžus un gaismekļus;</li><li>nomainu bojātu automātslēdzi vai noplūdes strāvas aizsardzību;</li><li>meklēju, kāpēc izslēdzas aizsardzība vai nav strāvas;</li><li>pievienoju sadzīves tehniku.</li></ul></div>
<div><h2>Ko nedaru</h2><ul class="plainlist"><li>pilnu elektroinstalāciju jaunbūvē, jo to vada sertificēts būvspeciālists;</li><li>darbus pirms skaitītāja, jo par tiem atbild elektrotīkla operators.</li></ul></div></div></section>''')

rows = lambda xs: "".join(f"<tr><td>{n}</td><td>{p}</td></tr>" for n, p in xs)
page("cenas.html", f"Cik maksā elektroinstalācijas pārbaude | {NAME}",
     "Elektroinstalācijas pārbaudes cenas dzīvoklim un mājai, kā arī sīko elektrodarbu izmaksas Rīgā un Pierīgā.",
     intro("Cenas", "Orientējošas cenas. Galīgo cenu apstiprinu rakstiski, pirms sāku darbu.", NOTE) + f'''
<div class="wrap two"><div><h2>Pārbaude un akti</h2><table><tr><th>Objekts</th><th>Cena</th></tr>{rows([(n, ("" if g else "+ ") + f"{p} €") for n, _, p, g in PRICES])}</table></div>
<div><h2>Sīkie darbi</h2><table><tr><th>Darbs</th><th>Cena</th></tr>{rows([(n, f"{p} €") for n, p in SMALL])}</table><p>Materiāli ir atsevišķi. Ārpus Rīgas var būt maksa par ceļu, un to pateikšu jau pirms izbraukuma.</p></div></div>
<section><div class="wrap"><h2>Lielāks objekts?</h2><p>Birojam, veikalam vai vairākiem dzīvokļiem cenu aprēķinu atsevišķi. Atsūtiet adresi, platību un sadalņu skaitu.</p>{ACTIONS}</div></section>''')

page("kontakti.html", f"Kontakti | {NAME}", "Piesakiet elektroinstalācijas pārbaudi vai sīkus elektrodarbus Rīgā un Pierīgā.",
     intro("Kontakti", "Zvaniet vai rakstiet. Lai uzreiz varētu nosaukt cenu, pastāstiet:", ACTIONS) + '''
<div class="wrap"><ul class="plainlist"><li>adresi un platību;</li><li>vai tā ir jaunbūve, māja vai dzīvoklis;</li><li>cik ir sadalņu;</li><li>līdz kuram datumam vajadzīgs akts.</li></ul></div>''')

page("404.html", f"Lapa nav atrasta | {NAME}", "Lapa nav atrasta.", intro("Šādas lapas nav", '<a href="index.html">Atgriezties sākumā</a>'))

pages = ["index.html"] + [f for f, _ in NAV]
if BASE:
    Path("CNAME").write_text(DOMAIN + "\n", newline="\n")
    Path("sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{BASE}{'' if f == 'index.html' else f}</loc></url>\n" for f in pages) + "</urlset>\n", newline="\n")
    Path("robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", newline="\n")
print("pages:", len(pages) + 1, "| live:", LIVE, "| certified:", CERTIFIED, "| domain:", DOMAIN or "none")

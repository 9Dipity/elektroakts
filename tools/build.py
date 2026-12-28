"""Writes every page of the site. Run from the repo root: python tools/build.py

Change these settings, run it again, then commit.
"""
import json, html
from pathlib import Path

NAME = "DC Elektro"
DOMAIN = "dcelektro.lv"  # DNS is at NIC.lv. Writes CNAME.
LIVE = True             # True lets Google index the site. Needs DOMAIN.
PHONE = "+371 20032927"
EMAIL = "arturs@datacraft.lv"  # change when the dcelektro.lv mailbox works
PHOTO = ""               # e.g. "assets/arturs.jpg". Replaces the drawing at the top.
GOOGLE_VERIFY = ""       # Search Console code, if verified by meta tag
CLOUDFLARE_TOKEN = "7b51398782ee43fcaede3463a6c08830"    # Cloudflare Web Analytics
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
# Added once per visit, on top of the normal prices.
URGENT = [("Darba dienā, parastā laikā", 0), ("Steidzami, tajā pašā dienā", 25), ("Vakarā, brīvdienā vai svētku dienā", 35)]
MINIMUM = 45             # smallest order, trip within Riga included
# breakers on the front page: name in PRICES -> short label. The first one starts switched on.
PANEL = {"Rozetes nomaiņa": "Rozetes nomaiņa", "Slēdža nomaiņa": "Slēdža nomaiņa",
         "Lustra vai griestu gaismeklis gatavā vietā": "Lustra", "Iebūvēts griestu gaismeklis": "Iebūvēts gaismeklis",
         "Automātslēdža nomaiņa": "Automāt\u00adslēdzis", "Plīts virsma vai cepeškrāsns": "Plīts vai cepeškrāsns",
         "Durvju zvans ar pogu": "Durvju zvans"}

# Drawings, one per price group. Same white plates, blue and copper as the rest of the site.
def art(inner): return f'<svg viewBox="0 0 320 200" aria-hidden="true">{inner}</svg>'
def socket(x, y, s=1): return (f'<g transform="translate({x} {y}) scale({s})"><rect width="100" height="100" rx="10" fill="#fff" stroke="#c4d2de" stroke-width="2"/>'
    '<circle cx="50" cy="50" r="34" fill="#e3ebf2" stroke="#c4d2de" stroke-width="2"/><circle cx="37" cy="50" r="5" fill="#10273f"/><circle cx="63" cy="50" r="5" fill="#10273f"/>'
    '<path d="M44 17h12v8H44zM44 75h12v8H44z" fill="#b9622b"/></g>')
def switch(x, y, s=1): return (f'<g transform="translate({x} {y}) scale({s})"><rect width="100" height="100" rx="10" fill="#fff" stroke="#c4d2de" stroke-width="2"/>'
    '<rect x="18" y="18" width="64" height="64" rx="5" fill="#f5f8fb" stroke="#c4d2de" stroke-width="2"/><path d="M18 50h64v27a5 5 0 0 1-5 5H23a5 5 0 0 1-5-5z" fill="#e3ebf2"/><path d="M44 30h12" stroke="#1459a8" stroke-width="4" stroke-linecap="round"/></g>')
def lamp(x, y, s=1): return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-46 62-96 190H96L46 62z" fill="#fff3cf"/><path d="M0-60V22" stroke="#10273f" stroke-width="3"/>'
    '<path d="M-14 22h28l34 40h-96z" fill="#1459a8"/><path d="M-16 62a16 13 0 0 0 32 0z" fill="#ffd766"/></g>')
ART = {
    "Rozetes un slēdži": art(socket(56, 50) + switch(164, 50)),
    "Gaismekļi": art(lamp(160, 38)),
    "Sadalne": art('<path d="M20 92h280v18H20z" fill="#b4c2ce"/>' + "".join(
        f'<g transform="translate({x} 40)"><rect width="50" height="120" rx="5" fill="#fff" stroke="#c4d2de" stroke-width="2"/><rect x="14" y="36" width="22" height="48" rx="4" fill="#dbe3e9"/><rect x="17" y="{39 if on else 60}" width="16" height="21" rx="2" fill="{"#1459a8" if on else "#b9622b"}"/></g>'
        for x, on in ((52, 1), (106, 1), (160, 0), (214, 1)))),
    "Sadzīves tehnika": art('<rect x="60" y="34" width="200" height="132" rx="10" fill="#10273f"/>' + "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c}" stroke-width="3"/>' for x, y, r, c in ((112, 72, 25, "#e58a4c"), (112, 72, 15, "#e58a4c"), (204, 76, 30, "#6f8aa5"), (112, 128, 21, "#6f8aa5"), (204, 134, 17, "#6f8aa5")))),
    "Jauns punkts esošajā instalācijā": art('<g stroke="#d3dee8" stroke-width="3">' + "".join(f'<path d="M0 {y}h320"/>' for y in (40, 80, 120, 160)) + "".join(
        f'<path d="M{x + (40 if r % 2 else 0)} {r * 40}v40"/>' for r in range(5) for x in range(0, 320, 80)) + '</g><path d="M160 0v88" stroke="#c4d2de" stroke-width="22"/><path d="M160 0v88" stroke="#b9622b" stroke-width="7"/>' + socket(112, 84, .96)),
    "Bojājumi un stundu darbs": art('<path d="M138 150c-6 40-84 34-90-14M182 150c6 40 84 34 90-14" fill="none" stroke="#b9622b" stroke-width="5"/><path d="M182 150c6 40 84 34 90-14" fill="none" stroke="#10273f" stroke-width="5"/>'
        '<path d="M48 138V92M272 138V92" stroke="#10273f" stroke-width="9" stroke-linecap="round"/><path d="M48 90V68M272 90V68" stroke="#93a1ab" stroke-width="4" stroke-linecap="round"/><rect x="112" y="24" width="96" height="134" rx="12" fill="#1459a8"/><rect x="124" y="36" width="72" height="34" rx="4" fill="#e3ebf2"/>'
        '<text x="160" y="62" text-anchor="middle" font-family="Sofia Sans,sans-serif" font-weight="700" font-size="24" fill="#10273f">230</text><circle cx="160" cy="112" r="24" fill="#fff"/><path d="M160 112V94" stroke="#10273f" stroke-width="5" stroke-linecap="round"/>'),
}
HERO = ('<svg viewBox="0 0 560 460" aria-hidden="true"><rect width="560" height="460" fill="#edf3f8"/><g transform="translate(168 0)"><path d="M-62 158-190 460H190L62 158z" fill="#fff6dc"/><path d="M0 0v104" stroke="#10273f" stroke-width="4"/>'
        '<path d="M-20 104h40l48 54H-68z" fill="#1459a8"/><path d="M-23 158a23 18 0 0 0 46 0z" fill="#ffd766"/></g><path d="M430 0v232" stroke="#b9622b" stroke-width="6"/>'
        + switch(192, 232, 1.0) + socket(296, 232, 1.0) + socket(400, 232, 1.0) + '<path d="M0 402h560v58H0z" fill="#d3dee8"/><path d="M0 402h560" stroke="#b4c2ce" stroke-width="3"/></svg>')

# One page per job type, so each can be found in Google on its own.
# price group -> (file, h1, title, description, lead, left heading, left list, right heading, right text, questions)
SERVICES = {
    "Rozetes un slēdži": ("rozetes-un-sledzi.html", "Rozešu un slēdžu nomaiņa Rīgā", "Rozetes un slēdža nomaiņa Rīgā, cena no 9 €",
        "Rozetes vai slēdža nomaiņa Rīgā un Pierīgā: 12 € par gabalu. Arī dimmeri, plīts rozetes, interneta rozetes un kustības sensori.",
        "Nomainu vecas, vaļīgas vai bojātas rozetes un slēdžus un uzlieku jaunus pēc remonta.",
        "Laiks nomainīt, ja", ["rozete kustas sienā vai dakša tajā neturas;", "ap kontaktiem ir brūni vai izkusuši plankumi;", "rozete vai slēdzis silst, sprakšķ vai ož;", "slēdzis nostrādā tikai ar otro reizi."],
        "Pirms atbraucu", "Atsūtiet rozetes fotogrāfiju un pasakiet, cik to ir. Ja pērkat pats, pārbaudiet, vai mehānisms un rāmītis ir no vienas sērijas, jo dažādu ražotāju detaļas parasti neder kopā.",
        [("Cik ilgi jāmaina viena rozete?", "Ja vadi ir labā stāvoklī, parasti mazāk par pusstundu. Ilgāk ir tad, ja vadi ir īsi, trausli vai kārba sienā ir vaļīga."),
         ("Vai varat nezemētu rozeti nomainīt pret zemētu?", "Tikai tad, ja līdz rozetei ir ievilkts zemējuma vads. Ja tā nav, vispirms jāievelk jauns kabelis, citādi zemētā rozete jūs neaizsargās.")]),
    "Gaismekļi": ("gaismekli.html", "Lustras un gaismekļu uzstādīšana Rīgā", "Lustras uzstādīšana Rīgā, cena 30 €",
        "Lustras uzstādīšana Rīgā un Pierīgā: 30 € gatavā vietā. Arī sienas lampas, iebūvēti griestu gaismekļi, LED lentes un āra prožektori.",
        "Pielieku un pievienoju lustras, sienas lampas, griestu gaismekļus, LED lentes un āra apgaismojumu.",
        "Atsūtiet, pirms vienojamies par cenu", ["lampas fotogrāfiju vai saiti uz veikalu;", "griestu augstumu;", "no kā ir griesti: betons, ģipškartons vai koks;", "vai vecā lampa ir jānoņem."],
        "Smagām lustrām", "Smagai lustrai vajadzīgs stiprinājums pašos griestos, nevis tikai ģipškartona plāksnē. Uzrakstiet lustras svaru, un es pateikšu, kas jāsagatavo.",
        [("Vai lustra jums jāsaliek pašam?", "Nē. Ja lustra ir izjaukta, varu to salikt par 15 €."),
         ("Kāpēc LED lampa mirgo ar dimmeri?", "Visbiežāk dimmeris un lampa nav saderīgi. Vajadzīga lampa, kuras jaudu drīkst regulēt, un dimmeris, kas paredzēts LED.")]),
    "Sadalne": ("sadalne.html", "Automātslēdža nomaiņa un sadalnes darbi Rīgā", "Automātslēdža nomaiņa Rīgā, cena 12 €",
        "Automātslēdža nomaiņa Rīgā un Pierīgā: 12 €. Noplūdes strāvas aizsardzības uzstādīšana: 18 €. Darbs esošā dzīvokļa vai mājas sadalnē.",
        "Nomainu automātslēdžus un uzstādu noplūdes strāvas aizsardzību jūsu dzīvokļa vai mājas sadalnē.",
        "Rakstiet, ja", ["automātslēdzis izslēdzas atkal un atkal;", "automātslēdzis silst, dūc vai neturas ieslēgts;", "vannas istabas rozetēm nav noplūdes aizsardzības;", "sadalnē vēl ir vecie skrūvējamie drošinātāji."],
        "Neuzlieciet jaudīgāku automātslēdzi", "Automātslēdzis sargā vadu sienā. Ja 16 A vietā ieliek 25 A, vads var pārkarst, pirms aizsardzība nostrādā. Tāpēc vispirms noskaidroju, kāpēc tas izslēdzas.",
        [("Ko dara noplūdes strāvas aizsardzība?", "Tā ātri atslēdz strāvu, ja daļa strāvas aizplūst citur, piemēram, caur cilvēku vai bojātu ierīci. Parasts automātslēdzis to nedara."),
         ("Vai strādājat arī pie skaitītāja?", "Nē. Par skaitītāju un tīklu pirms tā atbild elektrotīkla operators.")]),
    "Sadzīves tehnika": ("sadzives-tehnika.html", "Plīts un cepeškrāsns pieslēgšana Rīgā", "Plīts un cepeškrāsns pieslēgšana Rīgā, cena 40 €",
        "Elektriskās plīts virsmas vai cepeškrāsns pieslēgšana Rīgā un Pierīgā: 40 €. Arī tvaika nosūcēji, dvieļu žāvētāji un durvju zvani.",
        "Pieslēdzu elektriskās un indukcijas plītis, cepeškrāsnis, tvaika nosūcējus un dvieļu žāvētājus.",
        "Atsūtiet man", ["plīts vai cepeškrāsns modeli;", "vietas fotogrāfiju, kur redzams kabelis vai rozete;", "sadalnes fotogrāfiju ar automātslēdžu uzrakstiem."],
        "Vai jūsu vadi to izturēs?", "Indukcijas plītij bieži vajag atsevišķu līniju no sadalnes. No fotogrāfijām varu novērtēt, vai esošais pieslēgums der, un to pateikt, pirms braucu.",
        [("Vai pieslēdzat arī gāzes plītis?", "Nē. Gāzes pieslēgumu drīkst veikt tikai gāzes speciālists. Elektrisko daļu varu pieslēgt es."),
         ("Kas man jāsaglabā garantijai?", "Saglabājiet pirkuma čeku un manu rēķinu. Izlasiet arī ražotāja garantijas noteikumus, jo daži ražotāji prasa apliecinājumu par pieslēgšanu.")]),
    "Bojājumi un stundu darbs": ("elektrikis-steidzami.html", "Elektriķis steidzami un brīvdienās Rīgā", "Elektriķis steidzami Rīgā, arī brīvdienās, no 70 €",
        "Nav strāvas vai izsit automātslēdzi? Elektriķis Rīgā un Pierīgā: steidzams izbraukums ar pirmo stundu 70 €, brīvdienās un svētkos 80 €.",
        "Meklēju, kāpēc nav strāvas vai izslēdzas aizsardzība. Ja varu, atbraucu tajā pašā dienā.",
        "Ko pārbaudīt vispirms", ["Vai strāva ir kaimiņiem? Ja nav, zvaniet Sadales tīklam 8404.", "Vai sadalnē kāds slēdzis ir izslēgts?", "Atvienojiet visas ierīces un ieslēdziet to vienu reizi.", "Ja tas izslēdzas atkal, atstājiet izslēgtu un rakstiet man."],
        "Kad zvanīt 112", "Ja kaut kas deg vai dūmo vai kādu ir ķērusi strāva, zvaniet 112. Neaiztieciet cilvēku, kamēr strāva nav atslēgta.",
        [("Cik maksā steidzams izbraukums?", f"Tajā pašā dienā ar pirmo darba stundu {MINIMUM + URGENT[1][1]} €. Vakarā, brīvdienā vai svētku dienā {MINIMUM + URGENT[2][1]} €. Katra nākamā stunda maksā 35 €, materiāli ir atsevišķi."),
         ("Vai strādājat visu diennakti?", "Nē, strādāju viens. Uzrakstiet WhatsApp „steidzami”, un es atbildēšu, vai un kad varu atbraukt.")]),
}

assert not LIVE or DOMAIN, "LIVE needs DOMAIN"
BASE = f"https://{DOMAIN}/" if DOMAIN else ""
TEL = PHONE.replace(" ", "")
NAV = [("pakalpojumi.html", "Pakalpojumi"), ("cenas.html", "Cenas"), ("kontakti.html", "Kontakti")]
WA = f"https://wa.me/{TEL[1:]}"
WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>'
ACTIONS = f'''<div class="actions"><a class="btn" href="{WA}">{WA_ICON}Rakstīt WhatsApp</a><a class="btn plain" href="tel:{TEL}">Zvanīt {PHONE}</a></div>
<p class="phone-note">Darba laikā ne vienmēr varu pacelt klausuli. Atsūtiet ziņu, un es atbildēšu, tiklīdz būšu brīvs.</p>'''

FOOT = [(n, SERVICES[g]) for g, n in (("Rozetes un slēdži", "Rozetes un slēdži"), ("Gaismekļi", "Lustras un gaismekļi"), ("Sadalne", "Sadalne"), ("Sadzīves tehnika", "Plīts pieslēgšana"), ("Bojājumi un stundu darbs", "Steidzami un brīvdienās"))]

def page(file, title, desc, body, faq=()):
    url = BASE + ("" if file == "index.html" else file)
    ld = [{"@context": "https://schema.org", "@type": "Electrician", "name": NAME, "legalName": "DataCraft Consulting SIA",
           "telephone": TEL, "email": EMAIL, "areaServed": ["Rīga", "Pierīga"], "priceRange": "€€",
           "address": {"@type": "PostalAddress", "addressLocality": "Rīga", "addressCountry": "LV"}, **({"url": BASE} if BASE else {})}]
    if faq:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
        body += '<section class="block"><div class="wrap"><h2>Biežāk jautātais</h2>' + "".join(
            f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq) + "</div></section>"
    head = [f'<meta name="description" content="{html.escape(desc)}">']
    if not LIVE: head.append('<meta name="robots" content="noindex">')
    if BASE: head += [f'<link rel="canonical" href="{url}">', f'<meta property="og:url" content="{url}">', f'<meta property="og:image" content="{BASE}assets/og.png">']
    head += [f'<meta property="og:title" content="{html.escape(title)}">', f'<meta property="og:description" content="{html.escape(desc)}">',
             '<meta property="og:type" content="website">', '<meta property="og:locale" content="lv_LV">']
    if GOOGLE_VERIFY: head.append(f'<meta name="google-site-verification" content="{GOOGLE_VERIFY}">')
    stats = ""
    if CLOUDFLARE_TOKEN: stats += f"<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{\"token\": \"{CLOUDFLARE_TOKEN}\"}}'></script>\n"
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
<header class="top"><div class="wrap"><a class="brand" href="index.html"><img src="favicon.svg" alt="">{NAME}</a><nav aria-label="Galvenā izvēlne">{nav}</nav><a class="btn" href="{WA}">{WA_ICON}WhatsApp</a></div></header>
<main id="saturs">
{body}
</main>
<footer><div class="wrap"><p>{NAME}, Rīga un Pierīga<br><a href="{WA}">WhatsApp {PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
<p>Pakalpojumus sniedz DataCraft Consulting SIA<br>Reģistrācijas Nr. 40203758082</p>
<p>{"<br>".join(f'<a href="{s[0]}">{g}</a>' for g, s in FOOT)}</p></div></footer>
<div class="bar"><a class="btn" href="{WA}">{WA_ICON}Rakstīt WhatsApp</a><a class="btn plain" href="tel:{TEL}">Zvanīt</a></div>
<script src="assets/panel.js" defer></script>
{stats}</body>
</html>
''', encoding="utf-8", newline="\n")

def intro(h, p, extra=""):
    return f'<section class="intro"><div class="wrap"><h1>{h}</h1><p class="lead">{p}</p>{extra}</div></section>'

cost = {n: p for rows in PRICES.values() for n, p, _ in rows}
mcbs = "".join(f'<label class="mcb"><input type="checkbox" value="{cost[n]}" data-name="{n}"{" checked" if i == 0 else ""}>'
               f'<span class="case"><span class="screw"></span><span class="slot"><span class="lever"></span></span><span class="price">{cost[n]} €</span></span>'
               f'<span class="wire"></span><span class="tag">{s}</span></label>' for i, (n, s) in enumerate(PANEL.items()))
when = "".join(f'<option value="{p}">{n}{f" (+{p} €)" if p else ""}</option>' for n, p in URGENT)
panel = f'''<div class="board" data-min="{MINIMUM}"><fieldset class="panel"><legend>Ieslēdziet vajadzīgos darbus</legend><div class="rail">{mcbs}</div></fieldset>
<div class="sheet"><h3>Jūsu darbi</h3><ul></ul><p class="small">Materiāli nav iekļauti. Mazākais pasūtījums ir {MINIMUM} €, un tajā jau ir izbraukums Rīgā.</p>
<label class="when">Kad vajadzīgs?<select>{when}</select></label>
<p class="sum"><span>Orientējoši</span><output aria-live="polite">{MINIMUM} €</output></p><div class="actions"><a class="btn" data-send="{WA}?text=" href="{WA}">{WA_ICON}Nosūtīt WhatsApp</a><a class="btn plain" data-send="mailto:{EMAIL}?subject=Elektrodarbi&amp;body=" href="mailto:{EMAIL}">E-pasts</a></div></div></div>'''

slug = {g: f"cenas-{i}" for i, g in enumerate(PRICES, 1)}
TILES = [("Rozetes un slēdži", "Rozetes un slēdži", "Nomaiņa, dimmeri, sensori"), ("Gaismekļi", "Gaismekļi", "Lustras, sienas un griestu lampas"),
         ("Sadalne", "Sadalne", "Automātslēdži un noplūdes aizsardzība"), ("Sadzīves tehnika", "Sadzīves tehnika", "Plīts, cepeškrāsns, tvaika nosūcējs"),
         ("Jauns punkts esošajā instalācijā", "Jauna rozete vai slēdzis", "Vieta sienā, kabelis un pieslēgšana"), ("Bojājumi un stundu darbs", "Bojājuma meklēšana", "Kad nav strāvas vai izsit aizsardzību")]
FROM = {"Rozetes un slēdži": 9, "Gaismekļi": 10, "Sadalne": 12, "Sadzīves tehnika": 20, "Jauns punkts esošajā instalācijā": 20, "Bojājumi un stundu darbs": 45}
tiles = "".join(f'<a class="tile" href="{SERVICES[g][0] if g in SERVICES else "cenas.html#" + slug[g]}">{ART[g]}<h3>{h}</h3><p>{p}<br><b>no {FROM[g]} €</b></p></a>' for g, h, p in TILES)
hero_art = f'<img src="{PHOTO}" alt="Artūrs Irbītis, elektrotehniķis">' if PHOTO else HERO

page("index.html", f"Elektriķis Rīgā un Pierīgā, cenas par katru darbu | {NAME}",
     "Elektriķis Rīgā un Pierīgā: rozetes, slēdži, gaismekļi, sadalnes, sadzīves tehnika un bojājumu meklēšana. Cena par katru darbu ir redzama uzreiz.",
     f'''<section class="hero"><div class="wrap"><div><h1>Elektriķis Rīgā un Pierīgā</h1><p class="lead">Rozetes, gaismekļi, sadalnes un sadzīves tehnika jūsu dzīvoklī vai mājā. Cenu zināsiet, pirms sāku darbu.</p>{ACTIONS}</div><div class="hero-art">{hero_art}</div></div></section>
<div class="facts"><div class="wrap"><ul><li><b>Elektrotehniķis</b>4. līmeņa profesionālā kvalifikācija</li><li><b>Bz grupa</b>elektrodrošības apliecība</li><li><b>Cena pirms darba</b>bez pārsteigumiem beigās</li><li><b>Rēķins no SIA</b>par katru darbu</li></ul></div></div>
<section class="block"><div class="wrap"><h2>Ar ko varu palīdzēt</h2><div class="tiles">{tiles}</div></div></section>
<section class="tint"><div class="wrap"><h2>Aprēķiniet cenu</h2><p>Izvēlieties darbus un skaitu, pēc tam nosūtiet sarakstu man.</p>{panel}</div></section>
<section class="block"><div class="wrap"><h2>Kā tas notiek</h2><ol class="steps"><li><h3>Atsūtiet ziņu</h3><p>Uzrakstiet, kas jādara, un pievienojiet fotogrāfiju. Tā varu precīzāk nosaukt cenu.</p></li><li><h3>Vienojamies</h3><p>Apstiprinu cenu un laiku rakstiski.</p></li><li><h3>Paveicu darbu</h3><p>Atslēdzu strāvu, paveicu darbu un kopā ar jums pārbaudu, vai viss strādā.</p></li></ol></div></section>
<section class="block"><div class="wrap two"><div><h2>Kas brauks pie jums</h2><p>Artūrs Irbītis, elektrotehniķis ar ceturtā līmeņa profesionālo kvalifikāciju un Bz elektrodrošības grupu. Uz jūsu ziņu atbildu, un darbu veicu es pats.</p></div>
<div id="steidzami"><h2>Steidzami vai brīvdienā</h2><p>Ja varu atbraukt tajā pašā dienā, parastajai cenai pieskaitu {URGENT[1][1]} €. Vakaros, brīvdienās un svētku dienās pieskaitu {URGENT[2][1]} €. Tātad izbraukums ar pirmo darba stundu svētkos maksā {MINIMUM + URGENT[2][1]} €.</p><p>Uzrakstiet „steidzami”, un es atbildēšu, vai varu atbraukt. Ja kaut kas deg, zvaniet 112. Ja strāvas nav visā mājā vai ielā, zvaniet Sadales tīklam 8404.</p></div></div></section>''',
     [("Vai materiālus pērku es vai jūs?", "Var abējādi. Ja vēlaties konkrētu rozešu vai lampu modeli, nopērciet to pats. Pārējo varu atvest es, un materiālus rēķinā norādu atsevišķi."),
      ("Man jānomaina tikai viena rozete. Vai brauksiet?", f"Jā. Mazākais pasūtījums ir {MINIMUM} €, tāpēc izdevīgāk ir vienā reizē paveikt vairākus darbus."),
      ("Vai varat nezemētu rozeti nomainīt pret zemētu?", "Tikai tad, ja līdz rozetei ir ievilkts zemējuma vads. Ja tā nav, vispirms jāievelk jauns kabelis, citādi zemētā rozete jūs neaizsargās.")])

page("pakalpojumi.html", f"Elektriķa pakalpojumi dzīvoklī un mājā Rīgā | {NAME}",
     "Elektriķa pakalpojumi Rīgā un Pierīgā: rozetes, slēdži, gaismekļi, automātslēdži, plītis, jauni pieslēguma punkti un bojājumu meklēšana.",
     intro("Pakalpojumi", "Elektrodarbi esošā instalācijā dzīvokļos, mājās un nelielos birojos.") + f'''<div class="wrap"><div class="tiles" style="margin-top:0">{tiles}</div></div>
<section class="tint"><div class="wrap two"><div><h2>Ko daru</h2><ul class="plainlist"><li>nomainu rozetes, slēdžus un gaismekļus;</li><li>nomainu automātslēdzi vai noplūdes strāvas aizsardzību;</li><li>pievienoju plīti, cepeškrāsni un citu sadzīves tehniku;</li><li>ierīkoju papildu rozeti vai slēdzi;</li><li>meklēju, kāpēc izslēdzas aizsardzība vai nav strāvas;</li><li>ja esmu pieejams, <a href="cenas.html#steidzami">braucu arī steidzami, vakaros un svētku dienās</a>.</li></ul></div>
<div><h2>Ko nedaru</h2><ul class="plainlist"><li>pilnu elektroinstalāciju jaunbūvē;</li><li>darbus pie skaitītāja un pirms tā, jo par tiem atbild elektrotīkla operators.</li></ul></div></div></section>
<section class="block"><div class="wrap"><h2>Neatrodat savu darbu?</h2><p>Atsūtiet fotogrāfiju un īsu aprakstu, un es pateikšu, vai varu palīdzēt.</p>{ACTIONS}</div></section>''')

rows = lambda xs: "".join(f'<tr><td>{n}</td><td>{p} €{" / " + u if u else ""}</td></tr>' for n, p, u in xs)
for g, (file, h1, title, desc, lead, lh, ll, rh, rt, qs) in SERVICES.items():
    extra = [(n, f"+ {p}", "") for n, p in URGENT[1:]] if g.startswith("Bojājumi") else []
    page(file, f"{title} | {NAME}", desc, intro(h1, lead, ACTIONS) + f'''<div class="wrap two"><div><h2>Cenas</h2><table>{rows(PRICES[g] + extra)}</table><p class="small">Materiāli ir atsevišķi. Mazākais pasūtījums ir {MINIMUM} €, un tajā jau ir izbraukums Rīgā. <a href="cenas.html">Visas cenas</a></p></div><div class="hero-art">{ART[g]}</div></div>
<section class="tint"><div class="wrap two"><div><h2>{lh}</h2><ul class="plainlist">{"".join(f"<li>{x}</li>" for x in ll)}</ul></div><div><h2>{rh}</h2><p>{rt}</p></div></div></section>''', qs)

page("cenas.html", f"Elektriķa cenas Rīgā: rozetes, slēdži, lampas | {NAME}",
     "Elektriķa cenrādis Rīgā: rozetes un slēdža nomaiņa, lustras uzstādīšana, automātslēdža nomaiņa, plīts pieslēgšana un citi darbi.",
     intro("Cenas", f"Cenas ir par darbu, materiāli ir atsevišķi. Mazākais pasūtījums ir {MINIMUM} €, un tajā jau ir izbraukums Rīgā.") + '<div class="wrap prices">' +
     "".join(f'<div id="{slug[g]}"><h2>{g}</h2><table>{rows(xs)}</table></div>' for g, xs in PRICES.items()) + f'''<div id="steidzami"><h2>Steidzami un brīvdienās</h2><table><tr><td>{URGENT[1][0]}</td><td>+ {URGENT[1][1]} €</td></tr><tr><td>{URGENT[2][0]}</td><td>+ {URGENT[2][1]} €</td></tr></table><p class="small">Pieskaita vienu reizi par izbraukumu. Izbraukums ar pirmo darba stundu tad maksā {MINIMUM + URGENT[1][1]} vai {MINIMUM + URGENT[2][1]} €.</p></div></div>
<section class="tint" style="margin-top:2rem"><div class="wrap"><h2>Kas var mainīt cenu</h2><p>Bojāti vai pārāk īsi vadi, vecas alumīnija dzīslas, augsti griesti vai grūti pieejama vieta. Par to pateikšu pirms darba sākšanas. Ārpus Rīgas var būt maksa par ceļu, un to nosaukšu jau pirms izbraukuma.</p>{ACTIONS}</div></section>''')

page("kontakti.html", f"Elektriķis Rīgā, kontakti un WhatsApp | {NAME}", "Sazinieties ar elektriķi Rīgā un Pierīgā: WhatsApp, tālrunis vai e-pasts. Atsūtiet darba aprakstu un fotogrāfiju, un es nosaukšu cenu.",
     intro("Kontakti", "Visātrāk mani sasniegsiet ar ziņu WhatsApp.", ACTIONS) + '<div class="wrap"><h2>Ko atsūtīt, lai uzreiz nosauktu cenu</h2><ul class="plainlist"><li>adresi;</li><li>darbu sarakstu un skaitu;</li><li>rozetes, lampas vai sadalnes fotogrāfiju;</li><li>jums ērtu laiku.</li></ul><p>E-pasts: <a href="mailto:' + EMAIL + '">' + EMAIL + '</a></p></div>')

page("404.html", f"Lapa nav atrasta | {NAME}", "Lapa nav atrasta.", intro("Šādas lapas nav", '<a href="index.html">Atgriezties sākumā</a>'))

pages = ["index.html"] + [f for f, _ in NAV] + [s[0] for s in SERVICES.values()]
if BASE:
    Path("CNAME").write_text(DOMAIN + "\n", newline="\n")
    Path("sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{BASE}{'' if f == 'index.html' else f}</loc></url>\n" for f in pages) + "</urlset>\n", newline="\n")
    Path("robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", newline="\n")
print("pages:", len(pages) + 1, "| live:", LIVE, "| domain:", DOMAIN or "none")

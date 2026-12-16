#!/usr/bin/env python3
"""Build one standalone page per program (plus homestays) from index.html.

index.html stays the single source of truth for each program's price, duration,
descriptions (English + Spanish) and photos. This script copies that content into
its own crawlable page, so Google can rank e.g. "Ometepe cooking class" against a
page that is about exactly that.

Run from the repository root after changing a program on the homepage:

    python3 tools/build_program_pages.py

Requires BeautifulSoup (pip install beautifulsoup4).
"""
import html
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://visitlosramos.com/"
EMAIL = "losramoscommunity@gmail.com"
PHONE = "+505 5786 3680"

# Search-facing copy per page: the <title>, meta description, the H1 (EN / ES)
# and the file name. Everything else comes from the program card in index.html.
PAGES = [
    {
        "id": "cooking-class",
        "file": "nicaraguan-cooking-class-ometepe.html",
        "title": "Nicaraguan Cooking Class on Ometepe Island — Nacatamales | Los Ramos",
        "description": "Learn to make traditional Nicaraguan nacatamales with local women in Los Ramos, Ometepe Island. 3-hour hands-on cooking class, meal included, $20 per person.",
        "h1": ("Nicaraguan Cooking Class on Ometepe Island", "Clase de Cocina Nicaragüense en la Isla de Ometepe"),
        "kind": "class",
    },
    {
        "id": "mirador-horseback",
        "file": "ometepe-horseback-tour.html",
        "title": "Horseback Riding Tour on Ometepe Island — Lake Nicaragua Views | Los Ramos",
        "description": "Ride horseback to two miradors over Lake Nicaragua with a local guide from Los Ramos, Ometepe Island. 3 hours, $20 per person, monkeys and parrots along the way.",
        "h1": ("Horseback Riding Tour on Ometepe Island", "Tour a Caballo en la Isla de Ometepe"),
        "kind": "tour",
    },
    {
        "id": "by-land-and-by-sea",
        "file": "ometepe-kayak-istian-river-tour.html",
        "title": "Istian River Kayak & Panga Boat Tour, Ometepe Island | Los Ramos",
        "description": "Ride a panga across Lake Nicaragua and kayak the Istian River on Ometepe Island with local guides from Los Ramos. Half-day tour, $30 per person.",
        "h1": ("Istian River Kayak & Boat Tour, Ometepe", "Tour en Kayak y Panga por el Río Istián, Ometepe"),
        "kind": "tour",
    },
    {
        "id": "nourishing-nicaragua",
        "file": "ometepe-farm-to-table-tour.html",
        "title": "Farm-to-Table & Traditional Fishing Tour, Ometepe Island | Los Ramos",
        "description": "Visit two family farms on Ometepe Island, harvest fresh food, learn traditional cast-net fishing on Lake Nicaragua and share a home-cooked meal. Half-day, $25 per person.",
        "h1": ("Nourishing Nicaragua: Farm-to-Table & Fishing Tour", "Nutriendo Nicaragua: Tour de la Finca a la Mesa y Pesca"),
        "kind": "tour",
    },
    {
        "id": "spanish-lessons",
        "file": "ometepe-spanish-lessons.html",
        "title": "Spanish Lessons on Ometepe Island — Immersion with a Local Family | Los Ramos",
        "description": "Learn Spanish on Ometepe Island, Nicaragua with a bilingual community member in Los Ramos. Personalized immersion lessons for every level, $10 per hour.",
        "h1": ("Spanish Immersion Lessons on Ometepe Island", "Clases de Español por Inmersión en la Isla de Ometepe"),
        "kind": "class",
    },
    {
        "id": "beekeeping",
        "file": "ometepe-beekeeping-class.html",
        "title": "Beekeeping Class on Ometepe Island, Nicaragua — Honey Harvest | Los Ramos",
        "description": "Suit up with local beekeepers on Ometepe Island, learn bee conservation and taste honey straight from the hive. Full-day beekeeping class, meal included, $25 per person.",
        "h1": ("Beekeeping Class on Ometepe Island", "Clase de Apicultura en la Isla de Ometepe"),
        "kind": "class",
    },
    {
        "id": "bird-banding",
        "file": "ometepe-bird-banding-birdwatching.html",
        "title": "Bird Banding & Birdwatching on Ometepe Island, Nicaragua | Los Ramos",
        "description": "Spend a day with local bird researchers on Ometepe Island: identify species, birdwatch in the forest and take part in hands-on bird banding. Meal included, $20 per person.",
        "h1": ("Bird Banding & Birdwatching on Ometepe Island", "Anillamiento y Observación de Aves en la Isla de Ometepe"),
        "kind": "tour",
    },
    {
        "id": "milking-tour",
        "file": "ometepe-farm-milking-tour.html",
        "title": "Traditional Farm & Cow Milking Tour, Ometepe Island | Los Ramos",
        "description": "Visit a family farm in Los Ramos, Ometepe Island and learn to hand-milk a cow the traditional way. Family-friendly half-day farm tour, $10 per person.",
        "h1": ("Traditional Farm & Milking Tour on Ometepe", "Tour de Finca y Ordeño Tradicional en Ometepe"),
        "kind": "tour",
    },
    {
        "id": "los-ramos-theater",
        "file": "los-ramos-community-theater.html",
        "title": "Los Ramos Community Theater — Cultural Show on Ometepe Island",
        "description": "Watch the people of Los Ramos, from children to elders, perform the history and indigenous culture of Ometepe Island. 1-hour cultural show, $10 per person.",
        "h1": ("Los Ramos Community Theater on Ometepe Island", "Teatro Comunitario de Los Ramos en la Isla de Ometepe"),
        "kind": "show",
    },
]

HOMESTAY = {
    "file": "ometepe-homestay.html",
    "title": "Ometepe Island Homestay with a Local Family — $10/night | Los Ramos",
    "description": "Stay with a family in Los Ramos, an indigenous community on Ometepe Island, Nicaragua. $10 per room per night, $15 per day for three home-cooked meals, paid directly to your host family.",
    "h1": ("Homestays with Local Families on Ometepe Island", "Hospedaje con Familias Locales en la Isla de Ometepe"),
}

# Facts repeated on every page (all taken from the homepage FAQ).
GOOD_TO_KNOW = [
    ("Los Ramos is on Ometepe Island in Lake Nicaragua, 16 km south of Moyogalpa port. We can help arrange transport from the ferry.",
     "Los Ramos está en la Isla de Ometepe, en el Lago de Nicaragua, a 16 km al sur del puerto de Moyogalpa. Podemos ayudarte a organizar el transporte desde el ferry."),
    ("Book by email or on WhatsApp (+505 5786 3680). No deposit is needed; pay in cash (US dollars or córdobas) when you arrive.",
     "Reserva por correo o por WhatsApp (+505 5786 3680). No se necesita depósito; pagas en efectivo (dólares o córdobas) al llegar."),
    ("Every program can be booked on its own as a day visit. An overnight homestay is optional.",
     "Cada programa se puede reservar por separado como visita de un día. El hospedaje es opcional."),
    ("Every dollar goes directly to the families of Los Ramos.",
     "Cada dólar va directamente a las familias de Los Ramos."),
]


def esc(text):
    return html.escape(text, quote=True)


def text_and_es(el):
    """Return (english_inner_html, spanish_or_None) for an element."""
    return el.decode_contents().strip(), el.get("data-es")


def data_es(es):
    return f' data-es="{esc(es)}"' if es else ""


def booking_links(name, homestay=False):
    from urllib.parse import quote
    if homestay:
        subject = "Homestay Reservation Request"
        body = "Hi Los Ramos!\n\nI'd like to reserve a homestay for ____ people from ____ to ____ (dates).\n\nThank you!"
    else:
        subject = f"Booking Request – {name}"
        body = f"Hi Los Ramos!\n\nI'd like to book {name} for ____ people on ____ (date).\n\nThank you!"
    q = f"subject={quote(subject)}&body={quote(body)}"
    mailto = f"mailto:{EMAIL}?{q}"
    gmail = f"https://mail.google.com/mail/?view=cm&to={EMAIL}&su={quote(subject)}&body={quote(body)}"
    return mailto, gmail


def img_tag(img, eager=False, extra=""):
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="{img["src"]}" alt="{esc(img["alt"])}" {loading} class="lightbox-trigger" '
            f'width="{img["width"]}" height="{img["height"]}"{extra}>')


def head(page, canonical, og_image, jsonld):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <!-- Generated by tools/build_program_pages.py from index.html. Edit the program on the homepage, then rerun the script. -->

  <!-- Google Analytics 4 -->
  <link rel="preconnect" href="https://www.googletagmanager.com">
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-G204EQWS47"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'G-G204EQWS47');
  </script>

  <title>{esc(page["title"])}</title>
  <meta name="description" content="{esc(page["description"])}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="canonical" href="{canonical}">

  <meta name="geo.region" content="NI-RS">
  <meta name="geo.placename" content="Los Ramos, Ometepe Island, Rivas, Nicaragua">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Los Ramos">
  <meta property="og:url" content="{canonical}">
  <meta property="og:title" content="{esc(page["title"])}">
  <meta property="og:description" content="{esc(page["description"])}">
  <meta property="og:image" content="{SITE}{og_image["src"]}">
  <meta property="og:image:alt" content="{esc(og_image["alt"])}">
  <meta property="og:locale" content="en_US">
  <meta property="og:locale:alternate" content="es_NI">
  <meta name="twitter:card" content="summary_large_image">

  <meta name="theme-color" content="#2d5016">
  <link rel="icon" type="image/x-icon" href="favicon.ico">
  <link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="16x16" href="favicon-16x16.png">
  <link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=DM+Serif+Display&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="css/style.css">

  <script type="application/ld+json">
{json.dumps(jsonld, indent=2, ensure_ascii=False)}
  </script>
</head>
"""


NAV = """<body>

  <a href="#main" class="skip-link">Skip to main content</a>

  <nav class="nav scrolled" role="navigation" aria-label="Main navigation">
    <div class="nav-inner">
      <a href="index.html" class="nav-logo" aria-label="Los Ramos — Home">
        <img src="images/logo.png" alt="Los Ramos logo" width="44" height="44">
      </a>
      <button class="nav-toggle" aria-label="Toggle navigation menu" aria-expanded="false">
        <span></span><span></span><span></span>
      </button>
      <ul class="nav-links">
        <li><a href="index.html#about" data-es="Nosotros">About</a></li>
        <li><a href="index.html#programs" data-es="Programas">Programs</a></li>
        <li><a href="ometepe-homestay.html" data-es="Hospedaje">Homestays</a></li>
        <li><a href="index.html#faq" data-es="Preguntas">FAQ</a></li>
        <li><a href="ferry.html" data-es="Ferry">Ferry</a></li>
        <li><a href="index.html#contact" class="nav-cta" data-es="Reservar">Book Now</a></li>
      </ul>
      <button class="lang-toggle" aria-label="Switch language" title="Cambiar idioma">
        <span class="lang-toggle-en">ES</span>
        <span class="lang-toggle-es" style="display:none;">EN</span>
      </button>
    </div>
    <div class="nav-overlay" aria-hidden="true"></div>
  </nav>
"""

FOOTER = """
  <footer class="footer">
    <div class="container">
      <div class="footer-inner">
        <a href="index.html" class="footer-logo" aria-label="Back to home">
          <img src="images/logo.png" alt="Los Ramos logo" width="500" height="500">
        </a>
        <ul class="footer-links">
          <li><a href="index.html#about" data-es="Nosotros">About</a></li>
          <li><a href="index.html#programs" data-es="Programas">Programs</a></li>
          <li><a href="ometepe-homestay.html" data-es="Hospedaje">Homestays</a></li>
          <li><a href="ferry.html" data-es="Horario del Ferry">Ferry Schedule</a></li>
          <li><a href="index.html#contact" data-es="Contacto">Contact</a></li>
        </ul>
      </div>
      <p class="footer-copy">&copy; 2026 Los Ramos Community, Ometepe Island, Nicaragua. All rights reserved.</p>
    </div>
  </footer>

  <script src="js/main.js"></script>
</body>
</html>
"""


def good_to_know_html():
    items = "\n".join(f'            <li data-es="{esc(es)}">{esc(en)}</li>' for en, es in GOOD_TO_KNOW)
    return f"""          <div class="pp-box">
            <h2 data-es="Bueno Saber">Good to Know</h2>
            <ul>
{items}
            </ul>
            <p><a href="ferry.html" data-es="Ver el horario del ferry a Ometepe &rarr;">See the Ometepe ferry schedule &rarr;</a></p>
          </div>"""


def related_html(current_file, programs):
    links = []
    for p in programs:
        if p["file"] == current_file:
            continue
        links.append(f'          <li><a href="{p["file"]}"{data_es(p["name_es"])}>{esc(p["name"])}</a> <span class="pp-related-price">{esc(p["price_text"])}</span></li>')
    if current_file != HOMESTAY["file"]:
        links.append(f'          <li><a href="{HOMESTAY["file"]}" data-es="Hospedaje con familias">Homestays with local families</a> <span class="pp-related-price">$10/night</span></li>')
    return f"""      <section class="pp-related" aria-labelledby="more-programs">
        <h2 id="more-programs" data-es="Más Experiencias en Los Ramos">More Experiences in Los Ramos</h2>
        <ul>
{chr(10).join(links)}
        </ul>
      </section>"""


def breadcrumb(name, url):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Los Ramos", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": "Programs", "item": SITE + "#programs"},
            {"@type": "ListItem", "position": 3, "name": name, "item": url},
        ],
    }


def page_body(h1, label, meta_items, lead, body_paras, imgs, mailto, gmail, whatsapp, book_label, current_file, programs, main_img_style=""):
    meta = "\n".join(f'            <span{data_es(es)}>{en}</span>' for en, es in meta_items)
    paras = "\n".join(f'          <p{data_es(es)}>{en}</p>' for en, es in body_paras)
    gallery = "\n".join("            " + img_tag(i) for i in imgs[1:])
    gallery_html = f"""
          <div class="pp-gallery">
{gallery}
          </div>""" if imgs[1:] else ""
    return f"""{NAV}
  <main id="main" class="pp-page">
    <div class="container">
      <nav class="pp-breadcrumb" aria-label="Breadcrumb">
        <a href="index.html">Los Ramos</a> &rsaquo; <a href="index.html#programs" data-es="Programas">Programs</a> &rsaquo; <span>{esc(label[0])}</span>
      </nav>

      <div class="pp-hero">
        <div class="pp-hero-image">
          {img_tag(imgs[0], eager=True, extra=main_img_style)}
        </div>
        <div class="pp-hero-text">
          <span class="about-label"{data_es(label[1])}>{esc(label[0])}</span>
          <h1{data_es(h1[1])}>{esc(h1[0])}</h1>
          <div class="pp-meta">
{meta}
          </div>
          <p class="pp-lead"{data_es(lead[1])}>{lead[0]}</p>
          <a href="{esc(mailto)}" class="btn-book"{data_es("Reservar por Correo")}>{esc(book_label)}</a>
          <a href="{esc(gmail)}" class="gmail-link" target="_blank" rel="noopener" data-es="o abrir en Gmail">or open in Gmail</a>
          <a href="{esc(whatsapp)}" class="whatsapp-link" target="_blank" rel="noopener" data-es="o reservar por WhatsApp">or book on WhatsApp (+505 5786 3680)</a>
        </div>
      </div>

      <div class="pp-content">
        <div class="pp-text">
{paras}
{gallery_html}
        </div>
        <aside>
{good_to_know_html()}
        </aside>
      </div>

{related_html(current_file, programs)}

      <p class="pp-back"><a href="index.html#programs" data-es="&larr; Ver todos los programas">&larr; See all programs</a></p>
    </div>
  </main>
{FOOTER}"""


def main():
    soup = BeautifulSoup((ROOT / "index.html").read_text(encoding="utf-8"), "html.parser")
    cards = {c["id"]: c for c in soup.select(".program-card")}

    programs = []
    for cfg in PAGES:
        card = cards[cfg["id"]]
        h3 = card.h3
        price_el = card.select_one(".program-card-price")
        price_text = price_el.get_text().strip()
        price_num = re.search(r"\d+", price_text).group()
        dur_en, dur_es = text_and_es(card.select_one(".program-card-duration"))
        paras = card.select(".program-card-body p")
        imgs, seen = [], set()
        for i in card.select("img"):
            if i["src"] in seen:
                continue
            seen.add(i["src"])
            imgs.append({k: i.get(k, "") for k in ("src", "alt", "width", "height", "style")})
        programs.append({
            **cfg,
            "name": h3.get_text().strip(),
            "name_es": h3.get("data-es"),
            "price_text": price_text + ("" if "/" in price_text else "/person"),
            "price_num": price_num,
            "duration": (dur_en, dur_es),
            "lead": text_and_es(paras[0]),
            "body": [text_and_es(p) for p in paras[1:]],
            "imgs": imgs,
            "mailto": card.select_one('.program-card-actions a[href^="mailto:"]')["href"],
            "gmail": card.select_one(".program-card-actions .gmail-link")["href"],
            "whatsapp": card.select_one(".program-card-actions .whatsapp-link")["href"],
        })

    for p in programs:
        url = SITE + p["file"]
        per = "per hour, per person" if "/hr" in p["price_text"] else "per person"
        per_es = "por hora, por persona" if "/hr" in p["price_text"] else "por persona"
        meta = [(f"${p['price_num']} {per}", f"${p['price_num']} {per_es}"), p["duration"]]
        jsonld = {
            "@context": "https://schema.org",
            "@graph": [
                breadcrumb(p["name"], url),
                {
                    "@type": "TouristTrip",
                    "@id": url + "#trip",
                    "name": p["h1"][0],
                    "alternateName": p["name"],
                    "description": p["description"],
                    "url": url,
                    "image": [SITE + i["src"] for i in p["imgs"]],
                    "touristType": ["Cultural tourism", "Ecotourism", "Community-based tourism"],
                    "inLanguage": ["es", "en"],
                    "provider": {"@id": SITE + "#organization", "@type": "LocalBusiness", "name": "Los Ramos Community", "url": SITE},
                    "itinerary": {
                        "@type": "Place",
                        "name": "Los Ramos, Ometepe Island",
                        "address": {"@type": "PostalAddress", "addressLocality": "Los Ramos, Ometepe Island", "addressRegion": "Rivas", "addressCountry": "NI"},
                    },
                    "offers": {
                        "@type": "Offer",
                        "price": p["price_num"],
                        "priceCurrency": "USD",
                        "availability": "https://schema.org/InStock",
                        "url": url,
                    },
                },
            ],
        }
        main_img = p["imgs"][0]
        style = f' style="{main_img["style"]}"' if main_img.get("style") else ""
        doc = head(p, url, main_img, jsonld) + page_body(
            p["h1"], (p["name"], p["name_es"]), meta, p["lead"], p["body"], p["imgs"],
            p["mailto"], p["gmail"], p["whatsapp"], f"Book {p['name']}", p["file"], programs, style,
        )
        (ROOT / p["file"]).write_text(doc, encoding="utf-8")
        print("wrote", p["file"])

    # Homestay page, from the #homestays section.
    sec = soup.select_one("#homestays")
    imgs = [{k: i.get(k, "") for k in ("src", "alt", "width", "height")} for i in sec.select("img")]
    intro = text_and_es(sec.select_one(".homestays-text p"))
    url = SITE + HOMESTAY["file"]
    mailto, gmail = booking_links("", homestay=True)
    whatsapp = sec.select_one(".whatsapp-link")["href"]
    meta = [("$10 per room, per night", "$10 por habitación, por noche"),
            ("$15 per day for three meals", "$15 por día por tres comidas")]
    body = [intro,
            ("Your hosts are families from the community who open their homes to visitors. Meals are home-cooked Nicaraguan food made by your host family, and every dollar you pay goes directly to them. Stay one night or a week, and add any of the community&rsquo;s programs during your visit.",
             "Tus anfitriones son familias de la comunidad que abren sus hogares a los visitantes. Las comidas son comida nicaragüense casera preparada por tu familia anfitriona, y cada dólar que pagas va directamente a ellos. Quédate una noche o una semana, y agrega cualquiera de los programas de la comunidad durante tu visita.")]
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            breadcrumb("Homestays", url),
            {
                "@type": "LodgingBusiness",
                "@id": SITE + "#homestays",
                "name": "Los Ramos Community Homestays",
                "description": HOMESTAY["description"],
                "url": url,
                "image": [SITE + i["src"] for i in imgs],
                "priceRange": "$",
                "email": EMAIL,
                "telephone": PHONE,
                "paymentAccepted": "Cash",
                "currenciesAccepted": "USD, NIO",
                "address": {"@type": "PostalAddress", "addressLocality": "Los Ramos, Ometepe Island", "addressRegion": "Rivas", "addressCountry": "NI"},
                "makesOffer": [
                    {"@type": "Offer", "name": "Homestay room", "price": "10", "priceCurrency": "USD", "description": "Per room, per night"},
                    {"@type": "Offer", "name": "Three home-cooked meals", "price": "15", "priceCurrency": "USD", "description": "Per day"},
                ],
            },
        ],
    }
    doc = head(HOMESTAY, url, imgs[0], jsonld) + page_body(
        HOMESTAY["h1"], ("Homestays", "Hospedaje"), meta, body[0], body[1:], imgs,
        mailto, gmail, whatsapp, "Reserve Your Homestay", HOMESTAY["file"], programs,
    )
    (ROOT / HOMESTAY["file"]).write_text(doc, encoding="utf-8")
    print("wrote", HOMESTAY["file"])


if __name__ == "__main__":
    main()

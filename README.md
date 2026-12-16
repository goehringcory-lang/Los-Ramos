# Los Ramos — visitlosramos.com

Marketing and information site for **Los Ramos**, a community-tourism and cultural-immersion
project run by an indigenous community on Ometepe Island, Lake Nicaragua. The site promotes
homestays, cooking classes, horseback tours, Spanish lessons, kayaking, beekeeping, and other
experiences, with bookings handled by email.

## Tech stack

Hand-coded **static site** — no build step, no framework.

| Path | Purpose |
|------|---------|
| `index.html` | Homepage (all content + JSON-LD schema). **Hand-written source.** |
| `ferry.html` | San Jorge ⇄ Ometepe ferry timetable (crawlable HTML tables + photos). **Hand-written source.** |
| `*-ometepe*.html`, `los-ramos-community-theater.html` | One English page per program and for homestays. *Generated.* |
| `es/` | The Spanish version of every page. *Generated.* |
| `tools/build_site.py` | Builds the generated pages, `images/hero/` and `sitemap.xml` from the two source pages |
| `404.html` | Custom not-found page (`noindex`) |
| `css/style.css` | Single stylesheet |
| `js/main.js` | Vanilla JS: lightbox, smooth scroll, mobile menu |
| `images/` | Photography and graphics (`images/hero/` holds generated small WebP versions of each page's main photo) |
| `sitemap.xml` | Sitemap with language alternates and images. *Generated.* |
| `robots.txt` | Crawl rules |
| `llms.txt` | Plain-text site summary for AI search engines and assistants |
| `.nojekyll` | Skips Jekyll processing on GitHub Pages (faster deploys) |

## Local development

Serve the folder (the EN/ES switch links to `es/`, which needs a web server to resolve):

```bash
python3 -m http.server 8000   # then visit http://localhost:8000
```

### After you edit `index.html` or `ferry.html`

Every other page is generated from those two files, so rebuild and commit the result:

```bash
pip install beautifulsoup4 pillow   # once
python3 tools/build_site.py
```

The script rewrites the program pages, the whole `es/` folder and `sitemap.xml`, and prints a
warning if something needs attention (a photo with no Spanish alt text, a price in the
structured data that no longer matches its card, FAQ text out of sync with its schema).

## Deployment

Hosted on **GitHub Pages**. The workflow `.github/workflows/static.yml` deploys the repository
root on every push to `main` (typically live within 1–3 minutes, allowing for CDN cache).

To ship a change: merge to `main` → wait for the **Deploy static content to Pages** Action to go
green (repo **Actions** tab) → verify on the live domain.

## Custom domain (`visitlosramos.com`)

The `CNAME` file pins the **apex** domain `visitlosramos.com`. This is the canonical host used in
all `<link rel="canonical">`, Open Graph, hreflang, and sitemap URLs.

### Optional: make `www.visitlosramos.com` work too

The apex works out of the box. To also serve `www` (GitHub Pages will automatically **redirect
`www` → apex** once DNS is in place), add this record at your DNS provider — this is a DNS change,
**not** a repository change:

| Type  | Host / Name | Value |
|-------|-------------|-------|
| CNAME | `www`       | `goehringcory-lang.github.io` |

Then, in the repo, go to **Settings → Pages** and keep **Enforce HTTPS** enabled. After DNS
propagates, `https://www.visitlosramos.com` will 301-redirect to `https://visitlosramos.com`.

> If `www` is not configured, tools that probe `www.visitlosramos.com` (including Google's tag
> checker) will fail to find the site there — always test against the apex `visitlosramos.com`.

## Browser security warnings

### Red "Dangerous site" / "Deceptive site ahead" page (Google Safe Browsing)

If browsers show a **full-screen red warning** before the site loads, the domain has been
flagged by Google Safe Browsing. The site's code has been audited and is clean — no forms, no
logins, no downloads, no third-party scripts beyond Google Fonts and Google Analytics — so this
is a false positive (or leftover reputation from a previous owner of the domain). **The flag can
only be removed by asking Google to re-review the site.** Steps for the site owner:

1. **Verify ownership in [Google Search Console](https://search.google.com/search-console).**
   Add a *URL-prefix* property for `https://visitlosramos.com/`. The easiest verification method
   is **Google Analytics** — the GA4 tag (`G-G204EQWS47`) is already in the `<head>` of every
   page, so verification is automatic *if you sign in with the Google account that has edit
   access to that GA4 property*. Fallback: choose the **HTML file** method and commit the
   verification file to this repository's root.
2. Open **Security & Manual Actions → Security issues**. This shows exactly what Google claims
   (deceptive pages / malware / harmful downloads) and which URLs are affected.
3. Click **Request review** and state briefly: *"Static informational tourism website for a
   community project. No forms, no logins, no downloads, no user data collection. Content has
   been reviewed and contains nothing deceptive or harmful."* Reviews typically resolve within
   **1–3 days** (malware-class flags can take longer), plus up to 72 h for the warning to clear
   from all browsers. Don't submit repeated requests — that slows the queue.
4. **If the Security issues report is empty** but browsers still show the warning, report the
   false positive directly at
   <https://safebrowsing.google.com/safebrowsing/report_error/>.
5. Check current status any time at
   <https://transparencyreport.google.com/safe-browsing/search?url=visitlosramos.com>.

> Note: no HTTP→HTTPS redirect script has been added to the pages, deliberately. GitHub Pages
> already 301-redirects server-side when **Enforce HTTPS** is on, a client-side redirect adds no
> security (it runs only after the insecure load), and adding redirect scripts while under
> Safe Browsing review can itself look suspicious to scanners.

### "Not secure" in the address bar (plain HTTP)

If the browser shows a **"Not secure"** label next to the URL, the fix is in GitHub, not in
this repository's code (the site itself loads no insecure resources, and DNS already points at
GitHub Pages correctly):

1. Go to repo **Settings → Pages**.
2. Check **Enforce HTTPS**.
3. If the checkbox is greyed out with a message about the certificate, GitHub is still
   provisioning the TLS certificate for `visitlosramos.com` — wait up to 24 h. If it stays stuck,
   remove the custom domain on that page, save, re-add it, and try again; provisioning re-runs.

Without **Enforce HTTPS**, `http://visitlosramos.com` is served as plain HTTP instead of
redirecting to HTTPS, which is what triggers the browser warning.

## Analytics

**Google Analytics 4** is installed via `gtag.js` on every page with Measurement ID
`G-G204EQWS47` (a public ID — safe to keep in source).

To verify tracking: open `https://visitlosramos.com`, then watch **GA4 → Reports → Realtime**
(disable ad/tracking blockers, which suppress `gtag`). GA's "tag wasn't detected" wizard is
unreliable; Realtime and viewing page source for `G-G204EQWS47` are the dependable checks.

## SEO notes

- **Two languages, two sets of pages.** English lives at the site root and Spanish under `/es/`
  (for example `/ometepe-homestay.html` and `/es/hospedaje-ometepe.html`). Each page declares its
  counterpart with `hreflang` (`en`, `es`, `x-default`), the nav's EN/ES button is a plain link
  between the two, and `sitemap.xml` lists both. Google only indexes text that is in the page,
  so Spanish must be real HTML — it cannot be swapped in by JavaScript.
- **Where the Spanish text is written.** In `index.html` and `ferry.html`, next to the English:
  `data-es="..."` on an element holds its Spanish text, `data-es-alt="..."` on an `<img>` holds
  its Spanish alt text. `tools/build_site.py` turns those into the `es/` pages. The Spanish page
  titles, descriptions and file names are at the top of the script.
- **Program pages:** each program (and homestays) has its own page in each language, so Google
  can rank a page that is about exactly what someone searched ("Ometepe cooking class",
  "hospedaje en Ometepe", ...). They are generated from the program cards in `index.html`. To
  change a price, text or photo, edit the card in `index.html` and rerun the script. Also update
  `llms.txt`, and the matching price in the JSON-LD at the top of `index.html` (the script
  warns if you forget).
- **Structured data (JSON-LD):** the homepage carries `TouristAttraction` / `LocalBusiness`
  (with `contactPoint`, `containedInPlace` → Wikipedia, `sameAs` → the community's TripAdvisor
  listing, and an offer catalog that links to each program page), `LodgingBusiness`, `FAQPage`
  and `WebSite`. Program pages carry `TouristTrip` + `BreadcrumbList`; the ferry page carries
  `BreadcrumbList`, `WebPage` and `BoatTrip`. The Spanish pages get Spanish versions of all of it.
- **FAQ rule:** the visible FAQ items in `index.html` and the `FAQPage` JSON-LD must stay in
  sync — Google requires the schema to match on-page content. Edit both together.
- **Ferry schedule rule:** the timetable lives in crawlable HTML tables in `ferry.html` (search
  engines and AI assistants cannot read the photos). When the port posts a new schedule, update
  the tables **and** the photos **and** the "photographed [month year]" note, then rerun the
  script.
- **Sitemap dates:** `<lastmod>` is filled in by the script from each page's last change, so
  there is nothing to bump by hand.
- **Page speed:** each program page's main photo is served as a small WebP (`images/hero/`,
  three widths) with the original JPEG as fallback; other photos are lazy-loaded.

## AI search (ChatGPT, Claude, Perplexity, Google AI Overviews)

- `llms.txt` at the site root is a plain-text summary (programs, prices, booking email, travel
  directions) that AI crawlers can ingest cheaply. Keep it in sync when prices or programs
  change — it is the most likely text to be quoted verbatim by an AI assistant.
- `robots.txt` explicitly allows the major AI crawlers (GPTBot, ClaudeBot, PerplexityBot,
  Google-Extended, etc.). This is deliberate: for a site whose goal is visibility, being
  citable by AI assistants is free distribution.
- The FAQ answers are written to be quotable as standalone answers ("How do I get to Ometepe
  from Costa Rica?", "Is Ometepe safe?") — this is what AI engines lift into responses.

## Growing traffic beyond the site (off-page checklist)

Most ranking gains for a small local site come from listings and links, not code. In rough
order of impact:

1. **Google Search Console** — verify the property (see above), submit `sitemap.xml`, and
   use **URL Inspection → Request indexing** on `/`, `/ferry.html`, `/es/` and
   `/es/horario-ferry-ometepe.html` after significant updates. The **Pages** report shows
   which URLs Google has indexed and why any are excluded.
2. **Google Business Profile** ([business.google.com](https://business.google.com)) — create a
   free profile for "Los Ramos Community Tourism" (category: Tour operator / Homestay), pinned
   to the village on the map, with photos, prices, the booking email, and a link to
   visitlosramos.com. This is what puts the community on Google Maps and in the local pack.
3. **TripAdvisor** — the community already has a listing with reviews:
   [Los Ramos on TripAdvisor](https://www.tripadvisor.com/Attraction_Review-g304024-d2695343-Reviews-Los_Ramos-Isla_de_Ometepe_Rivas_Department.html).
   Claim it via TripAdvisor's owner center, add the website link and fresh photos, and ask
   happy visitors to leave a review — recent reviews move ranking on both TripAdvisor and
   Google.
4. **Bing Webmaster Tools** ([bing.com/webmasters](https://www.bing.com/webmasters)) — one-click
   import from Search Console. Bing powers ChatGPT search and DuckDuckGo.
5. **Ask for links from sites travelers already read**: Ometepe hostels and hotels ("things to
   do" pages), travel bloggers who visited, volunteer/NGO partners, and the VIAnica directory.
   One genuine link from an Ometepe hostel's website is worth more than any code change.
6. **Wikivoyage** — the Ometepe article accepts listings of genuine attractions; add Los Ramos
   with factual, non-promotional wording per their guidelines.
7. **Ask every guest** to post a review (TripAdvisor or Google) and tag the community on
   social media. Word of mouth is the community's strongest asset — reviews make it visible
   to search engines.

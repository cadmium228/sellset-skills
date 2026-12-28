# Marketplaces: sizes, rules, interface zones

Official seller documentation and seller guides. Source snapshot dated 2026-12-21. Third-party numbers are marked *guide claim*: they were not found in the official help and guides contradict each other. When sources disagree, the safe reading is given — check current category rules before advising on moderation.

## Numbers

| | Wildberries | Ozon | Yandex Market |
|---|---|---|---|
| Minimum | 700×900 px (photo rules) / 700×933 px (card guide) | 200×200 px; clothing, shoes, accessories 900×1200 px | 200×200 px |
| Recommended | 900×1200, 3:4; 1200×1600 is a common design size | 900×1200, 3:4 vertical for all categories (Ozon Fresh 1:1) | 3:4 shown in the catalogue; 900×1200+ |
| Maximum | not documented | 7680×7680 (Global help: 4320×7680) | not documented |
| Formats | JPG, PNG, WEBP; sRGB; JPEG quality ≥ 65% | JPEG, JPG, PNG, HEIC, WEBP | jpg, jpeg, png, heic, webp |
| File size | ≤ 10 MB; *guide claim*: 1–3 MB is the sweet spot | ≤ 10 MB | ≤ 10 MB |
| Images per product | ≤ 30 (+1 video) | 1 main + up to 49 additional (Global help: up to 29) | ≤ 30 (API) |
| Other ratios | — | 1:1 is shown with bars above and below | — |

Default for standard cards: **1200×1600 (3:4)**, PNG under 10 MB (`build.py --jpg` also exports JPEG; check its actual size). Ozon Fresh is the exception: use 1:1, a square source and `--size square`, not a stretched export. These notes are a dated snapshot, not a guarantee of current moderation or click-through rates.

## Main image and infographics

- **WB**: the official help says (translated) “Keep infographics on the main photo to a minimum and use neutral colours for badges.” Acid colours, multi-coloured badges and text covering the product lower the card rating; the product must be fully visible on a clean neutral background, without packaging. *Guide claims (2026)*: infographics are tolerated but lower ranking, some guides write "infographics only from slide 2", some write "text on the cover is banned" — WB has not confirmed a ban, but every source agrees on the direction. **Safe build: slot 1 = clean cover.** Mark every text and plaque block with `data-layer="info"` and run `build.py --cover` — it writes `card.cover.png` (product + background only); the rich infographics go on slides 2+.
- **Ozon** allows infographics about characteristics, benefits or advantages on standard main and additional photos according to the cited help. Exceptions include **Ozon Fresh** (1:1, product in packaging, clean light background, no added text or infographics) and **Ozon Select** (main photo without infographics). Leave room for Ozon's badges and icons. The [suggested information density](composition.md#rich-infographic) is a design choice. Reserve detailed explanations for slides 2+.
- **Yandex Market**: the main photo shows the product at **≥ 2/3 of the frame** on a white or transparent background; the conservative design default is to reserve infographics for additional images — (translated) “You can use an infographic in place of a simple photo if it is clear and shows all the product’s features.” People or animals are allowed only if they are on the item or using it; a brand logo is fine, a store or marketplace logo is not.

If exactly **one main image** must work on all three standard marketplaces, choose a centered clean white shot with ample product coverage. If both roles are requested, build `card.png` for the standard Ozon main or a secondary slide and run `--cover` separately for `card.cover.png`. Check the clean composition independently: hiding text alone will not fix a dark stage, off-center crop, missing packaging or wrong aspect ratio. A Fresh main needs its own square, packaged shot. The `--market` flag changes audit zones, not the layout, size or category rules.

## The photo funnel: what goes on slides 1..N

Not official rules — the common structure of 2026 guides (*guide claims*, 6–8 slides for most categories, 3–4 for simple cheap items, 10–15 for electronics, furniture and apparel):

| Slide | Role | Content |
|---|---|---|
| 1 | Cover | Large, sharp product, true colour. Use a clean WB cover by default. For standard Ozon, pair a short name and a leading value with grouped supporting facts. |
| 2–3 | Angles and details | rear/side/bottom, seams, fasteners, texture, kit contents, a scale reference; still no infographics |
| 3–4 | First infographic | **3–5 hard specs with units** (material, size, weight, count), icons or callouts, large type; text area ≤ 20–25% of the image |
| 4–5 | In use | lifestyle, interior, flat lay; people only while using the item (Yandex Market) |
| 5–6 | Advantages | 3–5 factual benefits; no competitor comparison, no superlatives |
| 6–8 | Objections | size chart and care for apparel, compatibility and kit for electronics, composition for cosmetics, KBJU / shelf life for food — the slide that cuts returns |

Each additional slide should answer a buyer question with a new view, detail or fact. The sequence and counts above are examples. Use fewer points if they answer the question. Keep the same visual language and consistent scale for comparable shots. Use real close-ups. For apparel, [source missing views](color.md#source-a-product-photo) such as front, back, 3/4 or details where needed. Show the actual contents of a set together. If the available inputs cannot support the requested count, deliver the supported subset with a list of missing views or specs.

Mobile first: the cover is judged in a 200–250 px tile in 1–2 seconds. The 240 px `card.thumb.png` is that test — if the headline or the hero number does not read there, rebuild before uploading.

## Contrast and legibility

- Contrast: **4.5:1** for small text, **3:1** for large text (≥ 64 px, or ≥ 48 px at weight 700+, on the 1200×1600 scale). `build.py` warns about this on solid backgrounds (`low-contrast`).
- Contrast is checked for individual fragments over known solid CSS backgrounds. Review fragments with unverified contrast. Inspect text on gradients, photos, overlays and glass by eye, including areas where an image sits between the text and a solid ancestor. Use a backing or change placement if a word disappears.
- Type floor: 26 px on a 1200×1600 card (the audit warns below it). *Guide claim*: on WB slides keep text contrast ≥ 4.5:1 and big — small print is the first thing moderation and buyers miss.
- Long words in CAPS and thin light weights on photos fail at thumbnail size: use 800–900 for display, 400–600 for captions.

## Never on an image

Use this as a conservative manual checklist, not a prediction of automatic rejection. `build.py` catches common wording patterns (`banned-text`) in DOM text; it cannot verify product claims, logos, QR codes, graphics, or text inside photos. Keep `data-audit="text-ok"` limited to a genuine quoted span such as a book title.

Check for these categories, including the Russian terms shown in parentheses.

Prices and discounts (`₽`, `руб.`, «скидка», «распродажа», «акция», «цена», `−40%`), promo words and urgency («только сегодня», «успей», «последние штуки»), superlatives (хит, лучший, топ, идеальный, лидер продаж, №1, бестселлер, самый), «оригинал», «аналог / подобный / заменяющий», contacts, links, social media, QR codes, delivery and return terms, calls to action (купите, закажите, звоните, переходите, оставьте отзыв), rewards for reviews, watermarks, store or marketplace logos, imitation of marketplace interface elements, other sellers' photos, «sold out / coming soon» captions, competitor comparisons, obscene words and 18+ content (except a product that is itself 18+). A brand logo is fine on Yandex Market; on WB slot 1 leave even the brand logo out of the cover — wrap it in `data-layer="info"` too.

## Fines and moderation (2026)

- **WB**: the official “Schedule of penalties under the offer agreement” (effective 01.10.2026) lists **no fine for marketing text or infographics on a product photo**. The “25,000 ₽ for text on a photo” repeated by many 2026 guides is not in the official schedule — the 25 000 ₽ fines there are for other things (e.g. advertising third-party resources and links, prohibited goods). Possible consequences of a noisy cover are ranking loss, moderation rejection and blocking; guides also mention an “orange border” warning that asks to fix the photo.
- **Ozon**: no monetary fine identified in the cited snapshot — moderation rejects the image; Ozon Fresh and Select have their own rules above.
- **Yandex Market**: moderation rejection; the wording list is in the help.

## Interface zones

The catalogue draws its own elements on top of the picture. Ozon's official 3:4 overlay template (1000×1332) and the Yandex Market search snapshot informed these conservative guides.

| Zone | Where | What lands there |
|---|---|---|
| heart | top right: x ≥ 77% of the width, y ≤ 16% of the height | favourites icon |
| bottom band | full width, y ≥ 80.7% of the height (below y ≈ 1290 on a 1600 px card) | price and promo badges (“Sale”, «−40%»), discount badge, round cart button |
| WB top strip | full width, top ~13% (eyeballed from the photo editor illustration) | promo marks during promotions |

`build.py` checks text and elements marked with data-zone-check in these zones. The headline, the hero number and the product's face never go there. **The bottom band stays free of text and infographics**: Ozon draws its promo badges across it and the cart button sits in the corner; the product photo, its shadow and the background may run into it — facts, chips, tags and bars never. `data-audit="overlay-ok"` exists only as an escape hatch for a deliberate decorative exception, not for facts.

Use the same fractions for the selected market in the builder and in the optional preview (scripts/zones.py). Full DOM boxes on marked plaques and icons are checked together with text. A painted area, projection or shadow can extend outside a box. Inspect the thumbnail yourself. The zones are estimates and can differ across catalogue surfaces.

## Sources

Official, read 2026-12-20 / 2026-12-21:
- WB, “Product photos — rules, recommendations and common mistakes” (A-124, updated 28.08.2026): https://seller.wildberries.ru/instructions/ru/ru/material/item-photo-rules-recommendations-and-common-mistakes
- WB, “How to create a product listing” (updated 15.10.2026): https://seller.wildberries.ru/instructions/ru/ru/material/how-to-create-card
- WB, “Schedule of penalties under the offer agreement” (effective 01.10.2026): https://static-basket-02.wb.ru/vol20/portal/education/instruction/Perechen_shtrafov_po_oferte.pdf
- Ozon, “Product photos and videos” (as of 24.10.2026): https://seller-edu.ozon.ru/work-with-goods/trebovaniya-k-kartochkam-tovarov/media/foto-i-video-tovara
- Ozon, Image requirements (Global help): https://global-help.ozon.com/products/requirements/media/image-requirements
- Ozon, switching to 3:4 photos: https://seller.ozon.ru/media/boost/glavnoe-o-perehode-na-foto-3-4-v-kartochkah-otvechaem-na-populyarnye-voprosy-prodavcov
- Ozon, 3:4 overlay template: https://cdn.ozone.ru/s3/ozon-disk-api/Seller-edu/images/work-with-goods/trebovaniya-k-kartochkam-tovarov/foto-i-video/odezhda-obuv-aksessuary_1693911190.png
- Yandex Market, image requirements (revision r22757477): https://yandex.ru/support/marketplace/ru/assortment/create/main-fields/images

2026 seller guides — *guide claims* only:
- ContentPRO, “Wildberries and Ozon photo requirements in 2026”: https://contentpro.cloud/blog/trebovaniya-k-foto-wildberries-i-ozon-2026
- Pixsora, “The product listing photo funnel”: https://pixsora.ru/blog/photo-funnel-slides-product-card
- Pixsora, “Wildberries photo requirements for 2026”: https://pixsora.ru/blog/wildberries-photo-requirements-2026
- Clyovo, “Ozon requirements for photos and infographics” (24.10.2026): https://clyovo.ru/blog/trebovaniya-ozon-k-foto-i-infografike

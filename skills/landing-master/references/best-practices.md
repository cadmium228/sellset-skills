# Landing best practices, researched (December 2026)

This digest preserves findings and source links from earlier research. Labels describe the original collection process. **[measured]** can indicate a primary source or an opened page, **[reported]** a secondary account or vendor study, and **[thin]** limited support or an inference. An opened page alone does not establish causality. Reopen the primary source before quoting a figure or relying on current regulatory or technical guidance. Keep observations, design preferences and measured results for the actual project separate.

Read the relevant section only. The original numbers keep cross-references stable.

- §1 covers gallery categories and observations, §2 conversion evidence, §4 trends and implementation techniques.
- [Offer types](offer-types.md) contains the former §3, including the decision table. [Regulation](regulation.md) contains the former §5.
- [Compare openings](art-direction.md#compare-open-directions) using the actual material. [Style-picker.md](style-picker.md) offers optional techniques. The patterns in [anti-template.md](anti-template.md) are prompts for review.

## 1. The style map: how galleries classify landings (and what curators reward)

Galleries do not file sites by "movement"; they file them by the device that dominates the page. Land-book's style filter: 3D, Animation, Apple Style, Big Type, Black & White, Brutalism, Cards, Dark Colors, Flat Design, Gradient, Illustration, Pastel Colors, Pattern, Stripe Style, Visible Borders. Lapa Ninja: 3D, Creative, Minimal, Illustration, Typography, Gradient, Isometric, Retro, Bento Grid, Pattern. Httpster: Brutalist, Dark, Grid, Illustrative, Light, Minimal, Monotone, Photographic, Print, Retro, Typographic, Unusual Layout. Awwwards tags: 3D, Clean, Colorful, Flat, Illustration, Minimal, Retro, Typography, Vector — plus Luxury, Fashion and Experimental categories. **[measured]** (https://land-book.com/llms.txt, https://www.lapa.ninja/, https://httpster.net/, https://www.awwwards.com/websites/)

Twenty-two recurring styles, their signatures, and where each was seen. "Seen" means the URL was listed under that gallery tag in the research pass — the attribution is tag-based, not an inspection of the rendered site. The skill's style that carries each idea is in the last column.

| # | Style | Signatures | Fits (funnel stage) | Avoid | Seen under the tag | In this skill |
|---|---|---|---|---|---|---|
| 1 | Swiss / International Typographic | Grotesque, flush-left ragged-right, 900-weight display; off-white/black plus Swiss red only; strict 12-column grid, asymmetric placement; no shadows or radius; photography over illustration | Corporate, finance, B2B, architecture, cultural institutions (MOFU) | Period pastiche; coldness; decoration creeping back in | baarro.com (Flat Design); awwwards.com/sites/baseline-studio (Typography) — both tag-inferred | Ledger |
| 2 | Editorial / magazine | Masthead, columns, pull quotes on one page; newsprint and ink plus one red accent; heavy display serif over a text serif; drop caps; no cards; multi-column grid | Publishers, content-led brands, agencies, education (MOFU) | Multi-column body on phones; heavy type and media payloads | press.stripe.com; sebto.media; arttechreport.com | Broadsheet |
| 3 | Flat minimal | Flat fills, no gradients or shadows; simple geometry; one typeface in two weights; large flat-cropped photos; near-zero motion | Apps, dashboards, high-traffic sites, news (all stages) | Weak hierarchy; buttons that do not look like buttons; emptiness read as generic | slateteams.com; baarro.com; program.studio | Frame (light skin) |
| 4 | Monochrome black & white | Black, white, grey; one typeface; contrast, scale and rules carry everything; very large spacing; monochrome photography | Photography, fashion, studios (TOFU, BOFU) | Grey-on-grey under 4.5:1; hidden nav, prices or buy buttons | cardendenboy.com (Minimal, tag-inferred) | Folio |
| 5 | Neo-brutalism | "High contrast, blocky layouts, bold colors, thick borders, and 'unpolished' elements" (NN/g); ~3 px black borders; zero-blur offset shadows (`6px 6px 0 #000`); no radius; clashing flat primaries on a pale ground; bold display with a clean body face; marquees, sticker tags | Creative studios, bold startups, dev tools, indie SaaS (TOFU) | Contrast failures (yellow on cyan); everything shouting; fails in finance and healthcare | gumroad.com; 99percentoffsale.com; usbynight.be | Raw |
| 6 | Dark tech / "Linear look" | Near-black, not pure `#000`; thin borders and subtle grids; mono labels; product UI in dark frames; smooth fade-ins | AI, dev tools, premium tech (MOFU) | Glowing particles; motion that signals capability the product lacks; every SaaS page looking the same | linear.app; raycast.com | Frame (dark skin), Terminal |
| 7 | Corporate SaaS / "Stripe style" | Polished light-mode B2B page; one sans; white base with one accent; soft cards with 1 px borders; screenshots in device frames; logo strip, metric row, dense feature sections | B2B SaaS, fintech, productivity (MOFU/BOFU) | Sameness; decoration standing in for proof | saaslandingpage.com/baseten, /quotient, /trustly | Frame |
| 8 | Apple-like product page | One product, one typeface; headlines of five words or fewer; neutral ground, one accent; a section taller than the screen with a sticky child while scroll scrubs a video or frame sequence | Consumer hardware, single-product apps, autos (MOFU/BOFU) | Page weight (Apple's AirPods Pro 3 page is reported at 19.8 MB fully scrolled); motion without a story | sonos.com Arc Ultra; ultrahuman.com; rivian.com/r2 | Orbit, Frame (pinned story) |
| 9 | Gradient / aurora / mesh | Blurred colour blobs behind the hero; minimal sans on top; film grain (SVG turbulence); two or three saturated hues; slow drift | Startups, AI products, agencies (TOFU/MOFU) | "Fails when competitors already use it — in 2026 is most of them" | netlify.com; zero.inc; analogueagency.com | Use selectively for a meaningful scene (`anti-template.md` §1) |
| 10 | Glassmorphism | White fill at 10–30 % alpha, backdrop blur 12–25 px, 1 px light border, 16–24 px radius; needs a vivid backdrop | Fintech, SaaS hero cards, dashboards (MOFU) | Glass on glass; text on glass; contrast that "swings from 8:1 to under 2:1"; GPU-heavy blur on phones | reflect.app; resend.com; clerk.com | Reserve for a floating control when contrast is reliable |
| 11 | Luxury / premium | Scarcity of elements as the status signal; high-contrast Didone serif with wide-tracked caps; black, cream, antique gold or near-black with metallic lines; centred symmetry, no cards; hairline rules; full-bleed photography; slow easing; labels never under 11 px | Fragrance, jewellery, hotels, automotive (TOFU; BOFU for limited offers) | Hairlines too thin to render; a dark variant on reading-heavy pages | koesia.it; keanis.co.uk; selvafragrances.com (Awwwards Luxury) | Atelier |
| 12 | Retro / Y2K | Chrome or bubble display type; glossy pills; pink, baby blue, lilac; holographic gradients; sparkles and stickers | Lifestyle, beauty, youth, music, Gen-Z fashion (TOFU) | Looking dated instead of intentional; every trope at once (pick three); B2B services | starface.world; demachigadget.com (Awwwards Retro) | Arcade (retro skin) |
| 13 | Playful / illustrated (incl. isometric, hand-drawn) | Custom illustration carries the explanation; rounded sans; bright or pastel flat fills; wobbly hand-drawn SVG lines with stroke animation; springy micro-interactions | D2C, wellness, education, kids (TOFU/MOFU) | Inconsistent finish; fails for security, precision and medical products | browserbase.com; prismic.io (Isometric); handsomefrank.com | Arcade, Arbor (hand-drawn detail) |
| 14 | Bento / feature grid | Mixed-size rounded tiles (16–24 px radius) in one grid; one idea per tile; two surface colours plus one accent; mixed tile types (stat, chart, mini-UI, CTA) | Product pages, SaaS feature showcases (MOFU) | Cramming; identical tiles; "starting to feel like a genre rather than a choice"; must collapse on mobile | paper.design; craft.do/v3 (Lapa Ninja Bento Grid) | Frame (one block, with a content reason) |
| 15 | Maximalism / collage / anti-design | Clashing patterns, dense collage, torn paper, halftone, tape, stamps; rotated overlapping layers; marquees and spinning badges | Festivals, youth campaigns, fashion, culture, music (TOFU) | Losing hierarchy (keep one headline, one CTA); pricing and checkout pages; dense catalogues | vibe2vibe.it; thebrain.aquest.it (Awwwards Experimental) | Raw, Stage (energy) |
| 16 | Organic / soft / earthen | Warm, tactile, imperfect surfaces; soft serif with a humanist sans; arch-topped frames and organic radii; off-grid stagger; paper-grain noise; real photography | Home décor, yoga, cafés, ceramics, interiors, weddings, skincare (TOFU/MOFU) | Decoration replacing real photos; washed-out text; imperfection that reads as carelessness | no gallery tag; ottoobjects.com, casamomo.at (Minimal, tag-inferred) **[thin]** | Arbor |
| 17 | Kinetic typography | Viewport-scale type; variable fonts animated on scroll; marquees and mask reveals; extremely short copy | Agencies, launches, heroes, events (TOFU) | "Three seconds of animation is a brand moment; thirty is a loading screen"; fails content sites and accessibility-first audiences | furiesrunning.com; finalfinal.pro; lowercase.club (Lapa Ninja Typography) | Stage, Ledger (giant lines) |
| 18 | Terminal / monospace developer | Monospace as display and for labels; exposed grid and 1 px borders; CLI-style labels and keyboard hints; code as the hero image; no shadows | Dev tools, open source, infrastructure (MOFU for engineers) | Monospace body legibility; terminal theatrics standing in for documentation | monolayer.dev; scootch.dev (tag-inferred) | Terminal |
| 19 | Art Deco | Chevron, zigzag and trapezoid motifs; black or ivory with gold; centred symmetry; ornament used sparingly | Spirits, hotels, jewellery, heritage events (TOFU) | Ornament crowding a phone screen; illegible display faces | no gallery tag; traits from one reference page **[thin]** | Atelier (deco skin) |
| 20 | Memphis | 1980s squiggles, arches, triangles, pastel CMYK with clashing primaries, checkerboard and dots | Youth brands, events, D2C, education (TOFU) | Clutter; do not confuse it with flat "Corporate Memphis" tech illustration | traits from search summaries only **[thin]** | Arcade (memphis skin) |
| 21 | 3D / immersive (incl. claymorphism) | WebGL models, scroll-triggered and rotatable; matte clay objects in pastels with soft inner shadows; depth by light, not outlines; heavy assets | Consumer apps, edtech, kids, agencies, portfolios (TOFU) | Enterprise B2B and legal; mid-range phone performance; 3D replacing the message | unicorn.studio; lusion.co; sutera.ch (Lapa Ninja 3D) | Orbit |
| 22 | Fashion / lookbook | Edge-to-edge imagery with tiny utilitarian type, like a magazine spread; micro uppercase nav; strict two or three column splits; garments carry the colour | Fashion, beauty, jewellery (TOFU/MOFU) | Beauty over findability; missing prices or CTAs | sailracing.com; anmlkndm.com; cartier.com (Awwwards Fashion) | Atelier (ink skin) |

### What curators reward

- **Awwwards** scores four criteria — Design 40 %, Usability 30 %, Creativity 20 %, Content 10 % — with at least 18 jury members and the three scores furthest from the average dropped; Honorable Mention from 6.5, Developer Award above 7. Usability is nearly a third of the score: a page that only looks good in a screenshot loses. **[measured]** (https://www.awwwards.com/about-evaluation/)
- **Land-book** judges "current design trends, design aesthetics, website usability and accessibility, as well as content". **[measured]** (https://land-book.com/submission-guidelines)
- **Lapa Ninja** calls itself "a design archive, not a screenshot dump" and reviews full-page screenshots for "quality, craft, visual originality". **[measured]** (https://www.lapa.ninja/about/)
- **Godly** is "a curation of the best web design inspiration every day". **[measured]** (https://godly.design/websites/)
- Takeaway for an agent: the whole page is judged, not the hero; usability and accessibility are explicit criteria; originality means one ownable idea, not decoration on a template.

### The measured "AI SaaS look"

a1.gallery measured the heroes of 178 AI-startup sites: median heading 60 px, body 17 px, corner radius 10 px; borders on 47 % of heroes, gradients on 31 %, shadows on 31 %. These are descriptive frequencies. Select the type scale, colour and radius for the brief. **[reported]** (https://a1.gallery/blog/best-ai-startup-website-designs-2026)

Write-ups behind the table: NN/g on neobrutalism (https://www.nngroup.com/articles/neobrutalism/), Justinmind on Swiss web design (https://www.justinmind.com/blog/swiss-style-web-design-everything-you-need-to-know), LogRocket on the Linear design language (https://blog.logrocket.com/ux-design/linear-design/), dappasol on Apple-style pages (https://dappasol.com/guides/websites-like-apple), Figma on glassmorphism (https://www.figma.com/resource-library/glassmorphism/), Gleam Studio's 2026 trends (https://www.gleamstudio.design/blog-post/design-trends-2026), Eleken's style examples (https://www.eleken.co/blog-posts/best-website-design-examples), vikilinks (https://vikilinks.com/blog/web-design-styles), Applied AI Academy (https://www.appliedaiacademy.app/resources/website-design-styles), FireArt (http://fireart.studio/blog/web-design-styles-complete-guide/).

## 2. Conversion evidence

Research pass of December 2026: 39 pages opened, about 12 failed. Most numbers came through a fetch tool that returns a model-produced extraction, so treat them as "as extracted" and open the source before quoting. Keys in brackets map to the source list at the end of the section.

### Above the fold and the hero

- **The fold is not dead.** 57 % of viewing time happens above it, 74 % in the first two screenfuls, 81 % in the first three (120 participants, 130,000+ fixations, 1920×1080). **[moderate]** [NN/g 2018]
- The 100 px above the fold get 102 % more views than the 100 px below (57,453 fixations). **[moderate]** [NN/g 2015]
- Visual appeal is judged in 50 ms, and the 50 ms verdict predicts the 500 ms one (peer-reviewed; sample size not in the abstract). **[strong]** [Lindgaard 2006]
- Word count, reading time and difficult words all correlate negatively with conversion (41K+ pages, 464M visits); copy at a 5th–7th-grade reading level converts 11.1 % against 5.3 % for professional-level writing — financial services is the exception. Correlation, not causation. **[moderate]** [Unbounce 2024]
- **Hero video: not verified.** No primary A/B study could be found in either direction (the often-quoted CXL study did not surface; the snippets that did are flagged unverified). Treat video as a craft and performance decision — poster first, never delaying the offer — not as a conversion lever.
- The 5-second test measures recall on single-purpose pages; it is a weak instrument, not proof. **[weak]** [UIE 2007]

### CTA

- **No colour wins; contrast does.** Red beat green on a green site (+21 %, > 2,000 visits), blue beat orange at Monetate (+9 %), yellow won in another test — each against a different page. **[weak]** [CXL 2021]
- "Start my 30-day free trial" against "Start your 30-day free trial": +90 % click-through in one test, sample not reported. **[weak]** [Unbounce 2021]
- More links on a page, lower conversion, across 20,000+ lead-generation pages. **[moderate]** [Unbounce CCD]
- No primary data was found for arrows on buttons, CTA repetition or exact placement. The often-cited "266 % fewer conversions with more offers" and "arrows +26 %" have no traceable source — do not repeat them.

### Forms

- Reports on HubSpot pages and Oracle forms associate field count with completion rates, with a peak at three fields in the HubSpot sample. **[moderate]** [ThinkUX]
- Counter-evidence: field count is "not the primary factor" (Formstack 2015) and SaaS pages show a U-shape — what a field asks matters as much as how many. **[moderate]** [ThinkUX] [Unbounce SaaS 2024]
- Neither single-page nor multi-step forms win inherently; an optimised multi-step checkout works as well as one page. **[moderate]** [Baymard]
- **Labels:** top-aligned labels are read in a 50 ms saccade against ~ 500 ms for left-aligned ones; right-aligned labels double the fixation time; bold labels slow the eye. **[moderate]** [UXmatters 2006]
- **Validation:** 31 % of sites lack inline validation and 4 % get it wrong; validate on blur and clear the error on the next keystroke. **[moderate]** [Baymard 2024]

### Social proof

- Five reviews lift purchase likelihood by 270 % over none; gains diminish after the first five. **[moderate]** [Spiegel 2017]
- Purchase likelihood peaks at 4.0–4.7 stars and falls toward 5.0; a verified-buyer badge adds about 15 %. **[moderate]** [Spiegel 2017]
- **Recency:** 38 % will not buy when the only reviews are more than 90 days old, 62 % when they are more than a year old (n = 9,012). **[strong]** [PowerReviews 2021]
- 88 % trust recommendations from people they know (40,000+ respondents). **[strong]** [Nielsen 2021]
- Real portraits get fixations; stock photographs of generic people are ignored. **[moderate]** [NN/g 2010]
- Logo walls, "trusted by N", video testimonials and proof placement relative to the CTA: no primary data found. One often-cited +24 % case bundled a rating widget, reviews and a gallery, so the effect of any one of them is unknown. **[weak]** [MarketingExperiments 2011]

### Pricing

- Decoy effect: with a third, dominated option, 84 of 100 MIT students chose the target (68 without it) — a lab result with hypothetical choices. **[moderate]** [Ariely 2008]
- Prices ending in 9 raised demand in three field experiments, more for new items. **[strong]** [Anderson & Simester 2003]
- **No randomised study of the "Most popular" badge was found**, and the choice-overload meta-analysis behind "three tiers" could not be opened. Three tiers and a highlighted middle plan are conventions, not laws; highlight a plan only for a real reason.

### Layout and scanning

- **The F-pattern needs three conditions at once** — unformatted text, a visitor scanning for efficiency, and low commitment. Otherwise NN/g observes layer-cake, spotted, marking and commitment patterns. It is a symptom of a wall of text, not a layout template. **[moderate]** [NN/g F-pattern]
- The Z-pattern is not among NN/g's observed patterns; no eye-tracking source for it was found.
- **Banner blindness:** on one page, 148 fixations produced one in the right rail — 0.8 % of attention on 25 % of the area. **[moderate]** [NN/g banner blindness]
- **Carousels:** about 1 % of visitors clicked a feature and 84 % of those clicks hit slide 1 (28,928 clicks); the auto-forwarding carousel got the most clicks but a rotating deal was visible only 20 % of the time. **[moderate]** [Notre Dame 2013] [NN/g 2013]

### Page length and navigation

- No controlled long-versus-short study was opened; the only data is the negative word-count correlation above.
- Removing navigation lifted conversion +16 % and +28 % mid-funnel but 0–4 % top-of-funnel (HubSpot, via CXL, samples not reported); a counter-case gave +94 % for a floating nav. **[weak]** [CXL navigation]
- Desktop converts about 8 % better than mobile; mobile is over 70 % of traffic in several B2C industries and 60.9 % overall in November 2026. **[moderate]** [Unbounce 2024] [Statcounter]

### Speed, mobile and accessibility

- 0.1 s faster: retail conversions +8.4 % and order value +9.2 %, travel conversions +10.1 % (four weeks, Europe and US, commissioned by Google). **[moderate]** [Deloitte 2020]
- 53 % of mobile visits are abandoned after 3 s (Google 2016 data, 3.7K sites). **[moderate]** [Google/SOASTA]
- Core Web Vitals "good" at the 75th percentile: LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1. **[strong]** [web.dev]
- The skill aims for 44 × 44 CSS px touch targets. WCAG 2.2 target-size criteria have defined exceptions, including for the 24 × 24 CSS px AA minimum. See §4. **[strong]** [W3C]
- 95.9 % of one million home pages have detectable WCAG 2 failures, 51 % missing form labels. **[strong]** [WebAIM 2026]
- No causal accessibility-to-conversion study was found; the access argument stands on law and reach, not on a lift.

### Myths and nuance

1. "The fold is dead" — false for attention; true only for time spent on long article pages.
2. "80 % of attention is above the fold" — a 2010 figure at 1024×768; it is 57 % at 1920×1080.
3. "Red or orange buttons convert best" — a contrast confound.
4. "Fewer fields always win" — the relationship is U-shaped in SaaS; what a field asks beats how many.
5. "One-page forms always win" — the data disagrees with itself.
6. "More reviews is always better" — gains diminish after five and stale reviews cost sales.
7. "A perfect 5.0 is best" — 4.0–4.7 peaks.
8. "Users read in an F" — a symptom of unformatted pages.
9. "Carousels get zero clicks" — the cost is visibility and control, not zero.
10. "One CTA gives +266 %" and "arrows give +26 %" — untraceable.
11. "Video always lifts conversion" — mixed and thin.
12. "Three tiers because of choice overload" — the key meta-analysis went unverified here.
13. "The 5-second test proves a hero works" — it measures recall.
14. "Removing navigation always helps" — the lift is mid-funnel.

### What this changes in practice

- Prioritize the offer, short explanation, primary action and strongest relevant proof early. Preserve terms and let content grow for zoom and language.
- Write short and plain: a "full" page is full of things worth looking at — visuals, tables, controls — not full of words.
- Make the primary CTA contrast with everything around it; do not hunt for a magic colour.
- Request only the information required by the next operation. Label fields and offer corrections. See `forms.md` for different user intents, confirmed outcomes and fallbacks.
- Reviews carry dates; never manufacture a 5.0; a real portrait or no avatar.
- Highlight a plan only for a stated reason; three tiers are a convention.
- No auto-forwarding carousels; a rail the visitor controls; the first slide carries the message anyway.
- Keep navigation useful for orientation on long pages. For a focused campaign, consider reducing links that compete with the main action.
- Speed is a feature: budget LCP, INP and the hero media before adding any scene.

Sources: [NN/g 2018] https://www.nngroup.com/articles/scrolling-and-attention/ · [NN/g 2015] https://www.nngroup.com/articles/page-fold-manifesto/ · [Lindgaard 2006] https://api.openalex.org/works/doi:10.1080/01449290500330448 · [Unbounce 2024] https://unbounce.com/conversion-benchmark-report/ · [Unbounce SaaS 2024] https://unbounce.com/conversion-benchmark-report/saas/ · [UIE 2007] https://articles.centercentre.com/five_second_test · [CXL 2021] https://cxl.com/blog/which-color-converts-the-best · [Unbounce 2021] https://unbounce.com/conversion-rate-optimization/cta-buttons-that-convert · [Unbounce CCD] https://unbounce.com/conversion-centered-design · [ThinkUX] http://thinkux.ca/blog/form-design-ux-part-iii-reducing-perceived-costs/ · [Baymard] https://baymard.com/research-articles/one-page-checkout · [UXmatters 2006] https://www.uxmatters.com/mt/archives/2006/07/label-placement-in-forms.php · [Baymard 2024] https://baymard.com/blog/inline-form-validation · [Spiegel 2017] https://spiegel.medill.northwestern.edu/how-online-reviews-influence-sales · [PowerReviews 2021] https://www.powerreviews.com/stale-product-reviews-turn-off-shoppers · [Nielsen 2021] https://www.nielsen.com/insights/2021/beyond-martech-building-trust-with-consumers-and-engaging-where-sentiment-is-high · [NN/g 2010] https://www.nngroup.com/articles/photos-as-web-content · [MarketingExperiments 2011] https://marketingexperiments.com/conversion-marketing/page-redesign-conversion-rate · [Ariely 2008] https://angarummedia.com/blog/decoy-effect-pricing (secondary page) · [Anderson & Simester 2003] https://ideas.repec.org/a/kap/qmktec/v1y2003i1p93-110.html · [NN/g F-pattern] https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/ · [NN/g banner blindness] https://www.nngroup.com/articles/banner-blindness-old-and-new-findings/ · [Notre Dame 2013] http://erikrunyon.com/2013/01/carousel-interaction-stats/ · [NN/g 2013] https://www.nngroup.com/articles/auto-forwarding/ · [CXL navigation] https://cxl.com/blog/use-navigation-landing-pages-data-driven-consideration · [Statcounter] https://gs.statcounter.com/platform-market-share/desktop-mobile-tablet · [Deloitte 2020] https://www.deloitte.com/ie/en/services/consulting/research/milliseconds-make-millions.html · [Google/SOASTA] https://blog.google/products-and-platforms/products/ads/speed-scorecard-impact-calculator · [web.dev] https://web.dev/articles/vitals · [W3C] https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html · [WebAIM 2026] https://webaim.org/projects/million/

## 4. 2025–2026 trends and the technique behind them

Research pass of December 2026 over 38 pages. Flags: **[measured]** read on an opened primary page (MDN, web.dev, W3C, NN/g, a vendor's own post); **[reported]** a trend write-up; **[thin]** snippet-only or the researcher's inference. "Risk" marks an accessibility (A) or performance (P) hazard.

### What is current

- **Type as the ownable signal.** Kinetic and variable type, oversized deliberately clipped headlines, text-as-image, editorial and Swiss-grid settings. Rules that survive the trend: animate only `transform` and `opacity` and keep reading text static (risk A); clipped headlines must still reflow at 320 CSS px (WCAG 1.4.10); expressive type stops at tables and forms. **[reported]** [WIX] [WF] [TO] [LA] [SP]
- **Two colour camps.** Techno-futurist "dark + neon + shaders" against editorial "warm, serif, quiet" — commit to one end to end, including copy voice and motion. Full brand colour systems replace the single accent. Dark pages use dark grey, not pure black, with body text still at 4.5:1: dark plus mid-grey body is the commonest contrast failure and a recognised slop tell. **[reported]** [TO] [WF] [SP] [DD]
- **Tactile materials tied to the offer** — paper, glaze, weave. Test contrast on the lightest and darkest texture area. Grain is listed as a trend by one source and as an AI tell by another: only where the material earns it. **[reported]** [LA] [SP] [SCALR]
- **Bento is the SaaS default.** If used: grid spans, no `order`, 4–8 tiles of similar weight, source order carries meaning, hover-expand works by keyboard, the biggest tile is not last on mobile; skip it on narrative pages. **[reported]** [TO] [SP] [LA]
- **Handmade and "the ugly"** (anti-AI logotypes, scanned sketches), art-meets-UI backdrops, provenance of imagery. **[reported]** [WIX] [WF] [INT]
- **3D is cheap now** (WebGL shaders); it fits when it reveals something, with specifications also as text and a static preview; skip it in regulated or performance-critical commerce. Named as overhyped: glassmorphism, neumorphism, heavy 3D characters, aggressive cursors, ambient audio, maximalist anti-design. **[reported]** [TO] [LA]
- **Scroll-driven storytelling** needs a real arc and a 60 fps budget and fits mobile-first pages poorly; "guided scrolling" (progress and numbered steps) is the calmer alternative. **[reported]** [TO] [WF]
- **Motion durations (NN/g):** 100–500 ms for most UI motion, ease-out for entrances, about 100 ms for toggles, 200–300 ms for modals; scroll fades 100–400 ms, once, one element type at a time, and avoided on mobile. **[measured]** [NN/g duration] [NN/g fades]
- **Scrolljacking (NN/g):** "the majority of our study participants were at least mildly disoriented"; if it is used at all, below the fold only, never reversing direction, not on mobile, with a sticky navigation as the escape hatch. **[measured]** [NN/g scrolljacking]
- **Custom cursors and magnetic buttons:** `(pointer: fine)` only, the system cursor stays visible, off under reduced motion (risk A/P). **[reported]** [SP]
- **Navigation:** a drawer is a modal `<dialog>` (250–350 ms, focus trap, `inert` background, Escape, focus return); a sticky or scroll-hiding header needs `scroll-padding-top` so focus is never obscured (WCAG 2.4.11); a command palette complements the information architecture, it does not replace it; a hamburger as the only navigation gets far less use than visible links **[thin]**. **[reported]** [SP] [DOM]
- **Live demos.** Show genuine inputs and outputs, and keep the offer understandable when the demo is unavailable or too costly on a phone. Personalization and message match are mentioned in snippets without quantified evidence **[thin]**. **[reported]** [TO]

### Platform status, late 2026

- **Scroll-driven animations** (`animation-timeline: view() | scroll()`): Chrome/Edge 115, Firefox 159, Safari 26 — MDN lists them as Baseline newly available since October 2026; they run off the main thread. Pattern: declare `animation-timeline` after the `animation` shorthand, gate with `@supports (animation-timeline: view())` inside `@media (prefers-reduced-motion: no-preference)`, keep the base state visible, use `animation-range: entry 0% entry 100%`. **[measured]** [MDN timeline]
- **View Transitions:** same-document in Chrome/Edge 111, Firefox 144, Safari 18 (Baseline 2025); cross-document (`@view-transition { navigation: auto }`) in Chrome/Edge 126, Safari 18.2, Firefox 162, same-origin only. Fallback: `if (!document.startViewTransition) { update(); return; }`. **[measured]** [MDN VT] [Chrome VT]
- **`prefers-reduced-motion`** has broad support. For WCAG 2.2.2, provide pause, stop or hide controls for nonessential automatically moving content shown alongside other content for longer than five seconds. Auto-updating information has separate conditions. Respect flash thresholds (2.3.1) and provide a reduced-motion treatment for interaction-triggered animation (2.3.3 AAA). **[measured]** [MDN PRM] [W3C WCAG]
- **WCAG 2.2 for landings:** 2.5.8 Target Size (Minimum) AA is 24 × 24 CSS px with exceptions for spacing, equivalent targets, inline links, user-agent controls and essential layout; 2.4.11 Focus Not Obscured (Minimum) AA — a floating header or bottom bar must never hide the focused control entirely; 2.1.1 Keyboard A; 3.3.8 Accessible Authentication AA; 1.4.3 contrast, 1.4.4 resize to 200 %, 1.4.10 reflow at 320 CSS px, 3.1.1 page language. WCAG 3.0 is a Working Draft (10 September 2026), not a Recommendation; there is no WCAG 2.3. **[measured]** [W3C WCAG]
- **Core Web Vitals:** LCP ≤ 2.5 s, INP ≤ 200 ms (poor above 500 ms), CLS ≤ 0.1, at the 75th percentile — unchanged in 2026. INP: yield with `requestAnimationFrame` then `setTimeout`, never read layout right after writing styles, keep the DOM small, `content-visibility` for off-screen sections. Scroll and hover do not count as INP interactions. **[measured]** [web.dev vitals] [web.dev INP]
- **Fonts:** `font-display: optional` with `<link rel="preload">` is the most effective way to guarantee no layout jank (web.dev); a metric-matched fallback uses `size-adjust` (widely available since September 2023). **[measured]** [web.dev fonts] [MDN size-adjust]
- **Lenis:** wraps native scroll and respects reduced motion by default; no CSS scroll-snap support, a 60 fps cap on Safari (30 fps in low-power mode), breaks over iframes. Inertia scroll changes scroll speed, which NN/g's definition counts as scrolljacking — treat it as an accessibility risk and keep it a desktop-only, documented choice. **[measured]** for the library facts [LENIS], **[thin]** for the scrolljacking linkage
- **Text splitting (GSAP SplitText):** `aria: "auto"` (the default) sets an `aria-label` from the text on the parent and hides the pieces; it does not preserve the semantics of nested elements, so a heading with a link or emphasis needs `aria: "none"` plus a visually hidden duplicate. Keep `auto` on the H1 or it may be indexed in pieces; use `autoSplit` so line masks survive zoom. **[measured]** [GSAP SplitText]
- **Canvas:** offscreen canvas for repeated primitives, batched strokes, no `shadowBlur`, redraw only what changed, `requestAnimationFrame`; mobile was an order of magnitude slower. Capping device pixel ratio and pausing off-screen scenes are common practice, not findings of that article. **[measured]** [web.dev canvas]
- **Baseline, late 2026.** Widely available: `prefers-reduced-motion`, `<dialog>`, the Popover API, `size-adjust`, `light-dark()`; by the 30-month rule also `:has()`, container queries and `text-wrap: balance` **[thin]**. Newly available: scroll-driven animations, same-document view transitions, `@starting-style` (Chrome 117, Firefox 129, Safari 17.5), `transition-behavior` (Firefox does not transition `display`), anchor positioning (Chrome 125, Firefox 147, Safari 26), cross-document view transitions, `field-sizing` (June 2026). Not Baseline: `interpolate-size`, `reading-flow` (Chrome 137 only), `::scroll-marker` (Chrome 135 only), `text-wrap: pretty` (Chrome 117, Safari 26, no Firefox). **[measured]** [MDN BCD] [web.dev baseline]

### Observed template patterns

Use pattern counts to prompt a contextual review. They cannot determine authorship, accessibility, usability or suitability for a specific project.

- **Developers Digest (Krebs),** 1,590 Show HN pages with deterministic computed-style checks: 22 % heavy slop (four or more patterns), 32 % mild, 46 % clean; 5–10 % false positives. **[measured]** [DD]
- **daily.dev, 17 December 2026,** 1,100 generated pages: a stats row on 29 %, a pill badge on 23 %, dark mode with grey body text on 22 %, two fonts in one headline on 20 %, gradients on 19 %, purple on 3 %. Removing secondary labels and descriptions ("let the layout do the explaining") cut the signs by 32 %. **A shared `DESIGN.md` made all 25 pages in the test look identical** — a contract copied between projects is a template with extra steps. **[measured]** [daily.dev]
- **SCALR,** twenty signs without data: about three signs is normal, six to eight read as generated, eight or more blend into the average; fix spacing first, on one scale (4, 8, 16, 24, 32, 48, 64). **[reported]** [SCALR]
- **Tells confirmed on opened pages:** Inter in three near-identical weights; the Space Grotesk / Instrument Serif / Geist pairing; one italic-serif accent word; this year's trendy pairing; lavender, the purple-to-blue gradient, gradient headline text, glows, dark mode with mid-grey body; the centred hero with a badge, three identical icon cards, a coloured left or top border on cards ("almost as reliable a sign of AI-generated design as em-dashes for text"), 1-2-3 steps, stat rows, emoji navigation, all-caps labels, thin outline icons, untouched shadcn buttons, frosted glass, uneven spacing; "Unlock / Unleash / Elevate / Supercharge / Empower / Seamless / Robust / Cutting-edge / Leverage", em dashes everywhere; every section fading in on scroll, a cursor-following glow, hover as `opacity: .8`, **prompt keywords typed into the hero** ("Live audio ● Fourier transform ● Fully local"); "Sarah J." testimonials, "10,000+ happy customers", dead buttons, the builder's badge, a default scrollbar, a random logo for a tiny tool. **[measured]** [DD] [SCALR] [MUO] [HP] [AISW]
- **Counter-trend:** 90 % of listeners want media made by humans (iHeartMedia, via CNN); Merriam-Webster's 2025 word of the year is "slop"; "taste is the new currency, but nobody's figured out how to automate it yet" (Creative Boom, December 2026). In web design: proprietary effects and copy minimalism, handmade and anti-AI logotypes, the editorial counter-aesthetic and Swiss-grid brutalism — while "maximalist anti-design" is itself called overhyped. A working rule: "delegate the derivation, own the seed" — supply the typeface, two hex values and the headline voice, and allow one odd thing per page. **[measured]** [CNN] [CB] [WF] [WIX] [TO] [HP]

Sources: [WIX] https://www.wix.com/studio/blog/web-design-trends · [WF] https://webflow.com/blog/web-design-trends-2026 · [TO] https://toimi.pro/blog/web-design-trends-what-works · [LA] https://www.le-artist.cz/en/blog/web-design-trends-2026 · [SP] https://spoko.space/blog/modern-website-design-trends · [DOM] https://getdom.studio/blog/nav-bars-for-websites · [INT] https://www.itsnicethat.com/articles/stocksy-existential-grammar-trend-report-creative-industry-sponsored-content-021226 · [NN/g duration] https://www.nngroup.com/articles/animation-duration/ · [NN/g fades] https://www.nngroup.com/articles/scroll-fading-101/ · [NN/g scrolljacking] https://www.nngroup.com/articles/scrolljacking-101/ · [MDN timeline] https://developer.mozilla.org/en-US/docs/Web/CSS/animation-timeline · [Chrome SDA] https://developer.chrome.com/docs/css-ui/scroll-driven-animations · [MDN VT] https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API · [Chrome VT] https://developer.chrome.com/docs/web-platform/view-transitions · [MDN PRM] https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion · [W3C WCAG] https://www.w3.org/TR/wcag/ and https://www.w3.org/TR/wcag-3.0/ · [web.dev vitals] https://web.dev/vitals · [web.dev INP] https://web.dev/articles/optimize-inp · [web.dev fonts] https://web.dev/articles/preload-optional-fonts · [MDN size-adjust] https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face/size-adjust · [LENIS] https://github.com/darkroomengineering/lenis · [GSAP SplitText] https://gsap.com/docs/v3/Plugins/SplitText/ · [web.dev canvas] https://web.dev/articles/canvas-performance · [MDN BCD] https://github.com/mdn/browser-compat-data · [web.dev baseline] https://web.dev/baseline · [DD] https://www.developersdigest.tech/blog/ai-design-slop-and-how-to-spot-it · [daily.dev] https://daily.dev/blog/how-to-make-website-not-look-ai-generated · [SCALR] https://scalr.sg/blog/20-signs-a-website-was-made-by-ai · [MUO] https://www.makeuseof.com/telltale-signs-of-vibe-coded-website · [HP] https://htmlpub.com/blog/ai-web-design-without-the-ai-look · [AISW] https://aislopwebsites.com/ · [CNN] https://www.cnn.com/2025/12/16/business/anti-ai-backlash-nightcap · [CB] https://www.creativeboom.com/news/booms-shakes-2026-wrapped-from-industry-consolidation-to-a-new-focus-on-craft

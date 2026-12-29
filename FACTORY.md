# EhabGM project factory

Rule: one **standalone project** per run, not a page in a bigger site. Each project is its own folder inside the public repo `ehabgmagency-del/projects`, served at `https://ehabgmagency-del.github.io/projects/<slug>/`, English by default with an Arabic toggle, and every page credits EhabGM and links to https://www.ehabgmagency.online.

The first four tools (PrintCheck, StockPicker, LabelSize, Flyer sizes) live in their own repos from before this rule. Do not move or touch them.

## Layout
- `_shared/style.css`, `_shared/i18n.js` — copied into every project so each folder stays self-contained.
- `<slug>/` — one project: `index.html` + `style.css` + `i18n.js`. No build step, no dependencies, no server.
- `factory/new-project.sh <slug> "<Title>"` — scaffolds a new project.
- `factory/publish-folder.sh <project-dir> <slug> "<Title EN>" "<Title AR>" "<desc EN>" "<desc AR>" "<Tag EN>" "<Tag AR>"` — copies the folder into the `projects` repo, adds its card to the hub index, pushes.

## Rules that keep it honest
1. The tool must work offline in the browser. No fake data, no lorem, no "coming soon".
2. Numbers shown to the user must be computed, not invented. If a fact cannot be computed (a price, a turnaround), the tool does not state it.
3. English copy and Arabic copy are both written, not machine-flipped. Arabic gets `dir="rtl"` and isolated numerals (`<bdi>` or U+2066/U+2069) so numbers, percentages and units never reverse or double up.
4. Minimum content per project: the tool itself, a 2-paragraph explainer of the principle behind it, and a footer with the real address/WhatsApp.
5. Every page carries the visible credit `Made by EhabGM` / `صنع بواسطة EhabGM` in the footer, and the footer brand reads **EhabGM & El7elm** (the merged brand, `&amp;` in HTML), with the credit line beneath it, WhatsApp +20 1022679250 and ehab@ehabgm.space.
6. Screenshot both languages in headless Chrome before publishing, and look at the image. A blank output area means a JS error.
7. The hub `index.html` in the `projects` repo lists every project with its field tag, title, one-line description and link. Newest first, above the `<!-- add new projects above this line -->` marker.
8. Pick a field each run that the recent runs did not use. Printing and design are covered (PrintCheck, StockPicker, LabelSize, Flyer sizes). Ideas in other fields are listed in `ideas.md`.

## Publish path
1. `TOKEN_FILE` = the 0600 file holding the GitHub token (`tools vault write-file`).
2. `./factory/publish-folder.sh ./loan-payment loan-payment "Title" "العنوان" "Description" "الوصف" "Money" "فلوس"`.
3. Wait for the Pages build (`https://api.github.com/repos/ehabgmagency-del/projects/pages/builds/latest` says `built`, usually under a minute), then load `https://ehabgmagency-del.github.io/projects/<slug>/` in headless Chrome, screenshot it, and look at it. English and `?lang=ar`.
4. Log the project, URL and date in `log.md`.
5. Delete the token file.

## Distribution, honestly
A GitHub Pages URL ranks slowly and carries little authority. Each project needs a reason for someone to link to it: it solves a real annoyance, it is free, and it works without signup. The reach comes from posting each one where its users are, not from the number of projects.

## Cadence
One project per run with a review gate at the start. Three to four a day is sustainable; one an hour produces filler.

## Two languages, two URLs (rule from 29 Dec 2026)

The market is Egyptian, so the Arabic page is the product, not a toggle. Every project ships **two pages**:

- `https://ehabgmagency-del.github.io/projects/<slug>/` - English, as before.
- `https://ehabgmagency-del.github.io/projects/<slug>/ar/` - the same tool and the same structure, with the Arabic copy inlined into the HTML (so a crawler reads Arabic, not a JS string), `lang="ar" dir="rtl"`, its own Arabic `<title>`, description, canonical and Open Graph tags.

Both pages carry `hreflang` alternates (`en`, `ar`, `x-default`) and the sitemap lists each URL separately with `xhtml:link` alternates.

**Build it:** `python3 factory/make-ar.py <project-dir> [...]` reads the Arabic copy that already lives in each element's `data-ar`, takes the Arabic title and description from `factory/ar-meta.tsv` (one row per slug: `slug<TAB>title<TAB>description`), writes `<project-dir>/ar/`, and adds the alternates to the English page. Then `factory/publish-folder.sh` as usual - it copies the `ar/` folder and writes the paired sitemap entries.

**Arabic voice:** Egyptian Arabic, the words a customer actually types - "حاسبة تكلفة الطباعة", "مقاس الفلاير بالسنتيمتر", "حاسبة الطرمبة" - not fusha. The `<title>` and description are the search surface, so they lead with the search term, not the brand.

**Backfill order** (services first, everything else stays English until it is done): paper-weight, sign-legibility, print-cost, flyer-sizes, fabric-yardage, duct-air, well-pump, concrete-slab, tile-calculator, loan-payment, break-even. Done so far: all of them except flyer-sizes, which lives in its own pre-rule repo.

**Arabic formula lines:** never mix Arabic prose and a Latin expression in one run. The prose is one sentence with isolated numbers, and the formula sits on its own line inside `<span class="fxl" dir="ltr">`, with the whole expression left to right, so a superscript stays on its own operand.

**Arabic numbers and their words (rule from 29 Dec 2026):** an Arabic unit word must never sit inside the same LTR isolate as the number. `⁦4 فرخ⁩` puts the number at the left of the isolate, so an Arabic reader meets the word first and reads "فرخ 4" - the sentence comes out backwards. The number is isolated on its own and the Arabic word follows it as normal RTL text: `⁦4⁩ فرخ للنسخة`, which renders with the number on the right and reads 4 then the words. Symbol units (`%`, `م²`, `كجم`) may stay inside the isolate with the number. In code: `uv(v,u,d)` isolates the number alone whenever the unit contains Arabic letters. Review every Arabic sentence with two or more numbers by reading it right to left before publishing, and when in doubt measure: the number's left edge must be to the right of the word that follows it.

**Counts of one take the singular (rule from 29 Dec 2026):** any counter on the page - a KPI, a card, a sentence, a calculation line - reads `1 can`, `1 box`, `1 bag`, `1 roll`, `1 board`, `1 coat`, `1 shower`, and only the plural from two up. The `uv()` helper carries a plural map and swaps the unit when the value is exactly one, so a number formatted through it is always right; text written by hand next to a counter is where this breaks, so write `uv(n,'cans',0)` instead of `LTR(fixed(n,0))+' cans'`. Applies to the calculation lines under the tabs, not only the cards.

## Every input must move an output (Dec 29, 2026)

An input that changes nothing is worse than a wrong number: the visitor changes it, sees the same answer, and stops trusting the whole tool. Before publishing, vary every input on the form to two different values (and try its min and max, because clamping can hide a live input) with all tabs open, and diff the rendered output. If nothing moves, either wire it into the maths where the domain says it belongs, or delete the field. Conditional fields are fine when a selector reveals them - that is a shape or mode choice, not a dead input.

## A count you buy is rounded up, and the cost uses that same number (Dec 29, 2026)

Anything sold in whole units - bottles, boards, rolls, boxes, bags, cans, sheets, tiles, blocks, screws, reams, packets, frames - is bought as a whole number, so the number on the page and the number in the cost have to be the same one: round the count up first, then multiply. Showing 142 bottles while charging for 141.2 makes the reader do the sum in their head, get a different answer, and stop trusting the tool. Carry the bought count in the result object (botBuy, reams, boxes, buy) and use it in every cost line and every table row, not the raw fraction. Where the fractional number is worth seeing, show it as a separate line labelled as what the job needs, never as what the buyer pays for.

## Every quantity keeps its own unit (Dec 29, 2026)

The unit in the label is the one that governs the arithmetic, not the number sitting next to it. A set rated in kVA is not a set rated in kW: multiply by the power factor first, and only then work out energy, fuel or money. The same holds everywhere else - litres against kilos, m² against pieces, gross against net, apparent against real power. When a calculator converts between two units, do the conversion once, at the point the number enters the formula, and name the converted value in the formula line so the reader can follow it. A fuel figure in litres per kWh multiplied by kVA overstates the bill by the power factor, and a cost per unit built on that number is a decision the reader makes on a wrong figure.

## Scenario numbers come from the code, never from the writer (Dec 29, 2026)

Any sentence of the form "if you change this to X, the result becomes Y" is a calculation, not prose. It has to be produced by the same function that computes the tool, or it goes. Hand-typed scenario numbers have been wrong three times (#65, #71, #76) while the tool itself was right, and a wrong number in the explanation damages trust exactly like a dead input. Two ways to keep it honest: render the scenario into the page from the code (a span the script fills), or take the specific numbers out of the prose and point at the table, which the code does generate. The explain section may state the default case, because that is checked against the same functions, but it may not invent a second case by hand.

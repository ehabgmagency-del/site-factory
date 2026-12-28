# EhabGM project factory

Rule: one **standalone project** per run, not a page in a bigger site. Each project is its own public GitHub repo, its own Pages URL, English by default with an Arabic toggle, and every page credits EhabGM and links to https://www.ehabgmagency.online.

## Layout
- `_shared/style.css`, `_shared/i18n.js` — copied into every project so each repo stays self-contained.
- `<slug>/` — one project: `index.html` + `style.css` + `i18n.js`. No build step, no dependencies, no server.
- `factory/new-project.sh <slug> "<Title>"` — scaffolds a new project.
- `factory/publish.sh <project-dir> <repo-name> "<description>"` — creates the repo, pushes, enables Pages.

## Rules that keep it honest
1. The tool must work offline in the browser. No fake data, no lorem, no "coming soon".
2. Numbers shown to the user must be computed, not invented. If a fact cannot be computed (a price, a turnaround), the tool does not state it.
3. English copy and Arabic copy are both written, not machine-flipped. Arabic gets `dir="rtl"` and isolated numerals (`<bdi>` or U+2066/U+2069) so dimensions never reverse.
4. Minimum content per project: the tool itself, a 2-paragraph explainer of the principle behind it, and a footer with the real address/WhatsApp.
5. Every page carries the visible credit `Made by EhabGM` / `صنع بواسطة EhabGM` in the footer, and the footer brand reads **EhabGM & El7elm** (the merged brand, `&amp;` in HTML), with the credit line beneath it.
6. Screenshot both languages in headless Chrome before publishing, and look at the image. A blank output area means a JS error.

## Publish path
1. `TOKEN_FILE` = the 0600 file holding the GitHub token (`tools vault write-file`).
2. `./factory/publish.sh printcheck printcheck "Free print-ready checker"`.
3. Wait for the Pages build (usually under a minute), then `curl -sI https://ehabgm0.github.io/<repo>/` must return 200 and the page must render.
4. Log the project, URL and date in `log.md`.

## Distribution, honestly
A GitHub Pages URL ranks slowly and carries little authority. Each project needs a reason for someone to link to it: it solves a real annoyance, it is free, and it works without signup. The reach comes from posting each one where its users are, not from the number of projects.

## Cadence
One project per run with a review gate at the start. Three to four a day is sustainable; one an hour produces filler.

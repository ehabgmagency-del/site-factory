# EhabGM site factory

This repo is the reusable shell for a factory that ships **one standalone free tool at a time**, each as its own public GitHub repo and its own GitHub Pages URL, in English with an Arabic toggle. Every page credits EhabGM and links back to https://www.ehabgmagency.online.

Anyone (or any agent) can clone this, scaffold a project, publish it, and hand the URL back.

## What is in here

```
_shared/style.css      shared layout, copied into every project so each repo is self-contained
_shared/i18n.js        EN/AR toggle: data-en / data-ar attributes, remembers the choice
_template/index.html   skeleton the scaffolder fills in
factory/new-project.sh scaffolds <slug>/ from the template
factory/publish.sh     creates the GitHub repo, pushes, enables Pages
examples/printcheck/   one finished project, as a reference of the finished shape
FACTORY.md             the rules and the runbook
ideas.md               backlog of project ideas, with what each one is for
log.md                 what has been published, when, and where
```

## Add a project

```bash
./factory/new-project.sh flyer-sizes "Flyer Sizes" "مقاسات الفلاير" \
  "Every flyer size and the pixel dimensions each one needs." \
  "كل مقاسات الفلاير والبكسل المطلوب لكل مقاس."
```

Then write the tool inside `flyer-sizes/index.html`: the inputs, the `render()` function, and the explainer. Keep the numbers computed, never typed in.

## Publish a project

The token never lives in this repo. Get it into a 0600 file first:

```bash
tools vault write-file --key password --name "GitHub token — ehabgm0 (site publisher)" --return-channel app_chat --json
# returns a path; that file holds the token
TOKEN_FILE=/home/sandbox/.vault/.../password ./factory/publish.sh ./flyer-sizes flyer-sizes "Flyer sizes and the pixels they need"
```

`publish.sh` creates the repo, commits, pushes, enables Pages, and prints the live URL. Delete the token file afterwards. `NO_PAGES=1` skips Pages for a docs-only repo. `OWNER` defaults to `ehabgmagency-del`.

## Before you publish, check

1. Open the page in a headless browser and screenshot it. A blank output area means a JS error, not a slow load.
2. Screenshot the Arabic version too, and check that dimensions read left to right (`90×50`, not `50×90`).
3. Confirm the footer shows the EhabGM brand and the "Made by EhabGM" credit.
4. Confirm the canonical URL matches the repo you are about to publish to.

## Live projects

| Project | URL | Repo |
| --- | --- | --- |
| PrintCheck | https://ehabgmagency-del.github.io/printcheck/ | https://github.com/ehabgmagency-del/printcheck |
| StockPicker | https://ehabgmagency-del.github.io/stockpicker/ | https://github.com/ehabgmagency-del/stockpicker |
| LabelSize | https://ehabgmagency-del.github.io/labelsize/ | https://github.com/ehabgmagency-del/labelsize |

# EhabGM site factory

This repo is the reusable shell for a factory that ships **one standalone free tool at a time**, each as its own folder inside the public repo `ehabgmagency-del/projects`, served at

```
https://ehabgmagency-del.github.io/projects/<slug>/
```

English by default with an Arabic toggle, and every page credits EhabGM and links back to https://www.ehabgmagency.online.

Anyone (or any agent) can clone this, scaffold a project, publish it, and hand the URL back.

The first four tools (PrintCheck, StockPicker, LabelSize, Flyer sizes) were published as separate repos before the `projects` repo existed. Leave those repos alone; new work goes under `projects/`.

## What is in here

```
_shared/style.css      shared layout, copied into every project so each folder is self-contained
_shared/i18n.js        EN/AR toggle: data-en / data-ar attributes, remembers the choice
_template/index.html   skeleton the scaffolder fills in
factory/new-project.sh scaffolds <slug>/ from the template
factory/publish-folder.sh  copies a project into the projects repo, adds its hub card, pushes
examples/printcheck/   one finished project, as a reference of the finished shape
FACTORY.md             the rules and the runbook
ideas.md               backlog of project ideas, with what each one is for
log.md                 what has been published, when, and where
```

## Add a project

```bash
./factory/new-project.sh loan-payment "Loan & instalment calculator" "حاسبة القرض والتقسيط" \
  "Monthly payment, total interest and the real annual cost of a flat-rate offer." \
  "القسط الشهري وإجمالي الفايدة والتكلفة السنوية الحقيقية للفايدة الثابتة."
```

Then write the tool inside `loan-payment/index.html`: the inputs, the `render()` function, and the explainer. Keep the numbers computed, never typed in. Set the canonical and JSON-LD URLs to `https://ehabgmagency-del.github.io/projects/<slug>/`.

## Publish a project

The token never lives in this repo. Get it into a 0600 file first:

```bash
tools vault write-file --key password --name "GitHub token — ehabgm0 (site publisher)" --return-channel app_chat --json
# returns a path; that file holds the token
TOKEN_FILE=/home/sandbox/.vault/.../password ./factory/publish-folder.sh ./loan-payment loan-payment \
  "Loan & instalment calculator" "حاسبة القرض والتقسيط" \
  "Monthly payment, total interest and the real annual cost of a flat-rate offer." \
  "القسط الشهري وإجمالي الفايدة والتكلفة السنوية الحقيقية للفايدة الثابتة." \
  "Money" "فلوس"
```

`publish-folder.sh` clones the `projects` repo, copies the folder in, adds a card at the top of the hub index, commits, pushes, and prints the live URL. Delete the token file afterwards. It clones rather than adding a remote on purpose: adding git remotes is blocked in this sandbox.

## Before you publish, check

1. Open the page in a headless browser and screenshot it. A blank output area means a JS error, not a slow load.
2. Screenshot the Arabic version too (`?lang=ar`), and check that numbers and dimensions read correctly and that no percent sign or unit is doubled.
3. Confirm the footer shows the EhabGM & El7elm brand, the "Made by EhabGM" credit, WhatsApp +20 1022679250 and ehab@ehabgm.space.
4. Confirm the canonical URL matches the folder you are about to publish.
5. After the Pages build, load the live URL itself and screenshot it. A 200 is not proof that the tool rendered.

## Live projects

Hub: https://ehabgmagency-del.github.io/projects/

| Project | URL | Where |
| --- | --- | --- |
| Loan & instalment calculator | https://ehabgmagency-del.github.io/projects/loan-payment/ | projects repo, folder `loan-payment/` |
| PrintCheck | https://ehabgmagency-del.github.io/printcheck/ | own repo |
| StockPicker | https://ehabgmagency-del.github.io/stockpicker/ | own repo |
| LabelSize | https://ehabgmagency-del.github.io/labelsize/ | own repo |
| Flyer sizes | https://ehabgmagency-del.github.io/flyer-sizes/ | own repo |

# UTV Race Shop — 3×2 Label Maker

Live page: https://donovan3861.github.io/utvrs-labels/

- `index.html` — the label designer (search catalog, set template, download / open a 3″×2″ PDF, one label per page).
- `catalog.json` — products under the UTV Race Shop company in Sellercloud (company 267), one product per line.
- `scripts/update_catalog.py` — merges saved Sellercloud `sellercloud_list_products` results into `catalog.json`
  (adds new SKUs, updates changed ones, never deletes). Run by a daily Claude scheduled task.

Printing (Jadens JD-268BT, 203 dpi): paper size 3″×2″, scale 100% / Actual size, gap labels.

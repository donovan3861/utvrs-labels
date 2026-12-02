#!/usr/bin/env python3
"""Merge Sellercloud product pages into catalog.json.

Usage: python3 -I scripts/update_catalog.py catalog.json PAGE.json [PAGE.json ...]
Each PAGE.json is a saved sellercloud_list_products result for company 267
(either the raw {"Items": [...]} object or the tool's [{"type":"text","text": ...}] wrapper).
Products are matched by SKU (Sellercloud ID): new SKUs are added, existing ones updated.
Nothing is ever removed. Prints a one-line summary.
"""
import json, re, sys, datetime

def load_items(path):
    with open(path) as f:
        data = json.load(f)
    if isinstance(data, list) and data and isinstance(data[0], dict) and 'text' in data[0]:
        data = json.loads(data[0]['text'])
    if isinstance(data, dict):
        data = data.get('Items') or data.get('Results') or []
    return data

def slim(x):
    p = x.get('SitePrice') or 0
    return {'sku': str(x['ID']), 'name': re.sub(r'\s+', ' ', x.get('ProductName') or '').strip(),
            'brand': x.get('BrandName') or '', 'price': ('$%.2f' % p) if p else '',
            'mpn': x.get('ManufacturerSKU') or '', 'upc': x.get('UPC') or '',
            'oh': int(x.get('PhysicalQty') or 0), 'act': 1 if x.get('ActiveStatus') == 'Active' else 0}

def main():
    cat_path, pages = sys.argv[1], sys.argv[2:]
    with open(cat_path) as f:
        cat = json.load(f)
    by_sku = {c['sku']: c for c in cat['items']}
    added, changed = [], 0
    for p in pages:
        for x in load_items(p):
            if x.get('CompanyID') not in (None, 267) or not x.get('ID'):
                continue
            new = slim(x)
            old = by_sku.get(new['sku'])
            if old is None:
                added.append(new['sku'])
            elif old != new:
                changed += 1
            by_sku[new['sku']] = new
    items = sorted(by_sku.values(), key=lambda c: c['sku'].lower())
    cat.update(items=items, count=len(items),
               updated=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
    with open(cat_path, 'w') as f:  # one product per line keeps git diffs readable
        f.write('{"updated":%s,"source":%s,"count":%d,"items":[\n' % (
            json.dumps(cat['updated']), json.dumps(cat.get('source', '')), len(items)))
        f.write(',\n'.join(json.dumps(i, separators=(',', ':')) for i in items))
        f.write('\n]}\n')
    print(f"{len(items)} products total; {len(added)} new; {changed} changed" +
          (f"; new SKUs: {', '.join(added[:30])}{' …' if len(added) > 30 else ''}" if added else ''))

if __name__ == '__main__':
    main()

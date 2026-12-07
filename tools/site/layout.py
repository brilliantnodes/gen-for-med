# shared header and footer for the five pages (written once by build step below)
NAV = [("index.html", "Trials"), ("rates.html", "How often goals were met"), ("method.html", "Method"), ("forecast.html", "Forecasts"), ("data.html", "Data")]
def head(page, title, desc="Gen for Med: an open record, checked by several AIs on GenLayer, of whether finished drug trials met their main goal. Research record, not medical advice."):
    nav = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == page else ""}>{t}</a>' for h, t in NAV)
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/site.css"></head><body>
<header class="top"><div class="wrap"><a class="brand" href="index.html">Gen <b>for</b> Med</a><nav>{nav}</nav></div></header>
<div class="notice"><div class="wrap"><b>Not medical advice.</b> Scientific research record: it reports what trials reported about their own main goal. It does not say whether a treatment helps anyone. Talk to a doctor about any treatment.</div></div>
<main><div class="wrap">
'''
FOOT = '''</div></main><footer><div class="wrap"><b>Built by Brilliant Nodes on GenLayer.</b> Not medical advice. Code MIT, data CC BY 4.0. Registry data from ClinicalTrials.gov (U.S. National Library of Medicine); papers via Europe PMC. No money, no token, no trading.
<a href="https://github.com/brilliantnodes/gen-for-med">Source</a>
<div class="record">The record: one GenLayer contract (address in data/contract.json).</div></div></footer>
<script src="assets/site.js"></script>
'''

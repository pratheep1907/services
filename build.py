"""Build static service pages: python build.py [input.csv] [output_dir]"""
import csv, re, sys, html, pathlib

FIELDS = ["service_id", "name", "duration_min", "price", "available_slot"]
RULES = {"service_id": r"SERVICE-\d{4}", "name": r".+", "duration_min": r"[1-9]\d*",
         "price": r"\d+(\.\d{1,2})?", "available_slot": r"([01]\d|2[0-3]):[0-5]\d"}
CSS = """:root{color-scheme:light dark;--bg:#f3f6f8;--card:#fff;--ink:#14222e;--line:#b8c7d1;--accent:#075e73}
@media(prefers-color-scheme:dark){:root{--bg:#101a22;--card:#192731;--ink:#edf4f7;--line:#425866;--accent:#72d2e8}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:1rem/1.55 system-ui,sans-serif}
header,main,footer{max-width:66rem;margin:auto;padding:1rem}h1{line-height:1.15;font-size:clamp(1.6rem,5vw,2.6rem)}
a{color:var(--accent)}a:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
.skip{position:absolute;left:-999px}.skip:focus{left:1rem}
.list{list-style:none;padding:0;display:grid;gap:.75rem;grid-template-columns:repeat(auto-fill,minmax(min(100%,18rem),1fr))}
.list li,.detail{background:var(--card);border:1px solid var(--line);border-left:.4rem solid var(--accent);border-radius:.5rem;padding:1rem}
h2{font-size:1.2rem;margin:0}dl{display:grid;grid-template-columns:auto 1fr;gap:.25rem 1rem}dt{font-weight:600}dd{margin:0}"""

def page(title, body, root=""):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="{root}styles.css"></head>
<body><a class="skip" href="#main">Skip to content</a>
<header><a href="{root}index.html">Service booking (practice project)</a></header>
<main id="main">{body}</main>
<footer>All data is synthetic. Booking is not functional. The price currency is not specified in the source.</footer></body></html>"""

def details(r):
    v = {k: html.escape(r[k]) if r[k] else "Not provided" for k in FIELDS}
    if r["duration_min"]: v["duration_min"] += " minutes"
    return (f"<dl><dt>Service ID</dt><dd>{v['service_id']}</dd><dt>Duration</dt><dd>{v['duration_min']}</dd>"
            f"<dt>Price</dt><dd>{v['price']}</dd><dt>Available slot</dt><dd>{v['available_slot']}</dd></dl>")

def build(src, out):
    with open(src, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    if reader.fieldnames and set(FIELDS) - set(reader.fieldnames):
        sys.exit(f"ERROR missing columns: {sorted(set(FIELDS) - set(reader.fieldnames))}")
    good, log, seen = [], [], set()
    for n, raw in enumerate(rows, 2):
        r = {k: (raw.get(k) or "").strip() for k in FIELDS}
        bad = [k for k in FIELDS if r[k] and not re.fullmatch(RULES[k], r[k])]
        if not r["service_id"] or bad or r["service_id"] in seen:
            why = "missing service_id" if not r["service_id"] else f"invalid {bad}" if bad else "duplicate service_id"
            log.append(f"REJECTED line {n}: {why}")
            continue
        seen.add(r["service_id"])
        log += [f"WARNING line {n}: missing {k}" for k in FIELDS if not r[k]]
        good.append(r)
    out = pathlib.Path(out); (out / "services").mkdir(parents=True, exist_ok=True)
    for old in (out / "services").glob("*.html"): old.unlink()
    (out / "styles.css").write_text(CSS)
    items = ""
    for r in good:
        sid = r["service_id"]; name = html.escape(r["name"] or "Name not provided")
        items += f'<li><h2><a href="services/{sid}.html">{name} ({sid})</a></h2>{details(r)}</li>'
        (out / "services" / f"{sid}.html").write_text(page(f"{name} ({sid})",
            f'<h1>{name}</h1><div class="detail">{details(r)}</div><p><a href="../index.html">Back to all services</a></p>', "../"))
    listing = f'<p>{len(good)} services listed.</p><ul class="list">{items}</ul>' if good else "<p>No services are available. Add valid rows to the input file and build again.</p>"
    (out / "index.html").write_text(page("Services", "<h1>Services</h1>" + listing))
    log.append(f"BUILT {len(good)} service pages from {len(rows)} rows")
    print("\n".join(log))

build(*(sys.argv[1:] + ["input/practice-data.csv", "site"][len(sys.argv[1:]):]))

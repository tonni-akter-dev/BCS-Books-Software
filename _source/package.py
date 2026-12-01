"""README তৈরি ও জিপ বানানো। build.py-র পরে চালান। জিপে থাকে একটাই ফোল্ডার bcs-book/ (বই, ডেটা, সোর্স, অগ্রগতি খাতা)।"""
import json, os, zipfile
ROOT = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(ROOT)
TOP = os.path.dirname(BOOK)
VERSION = 8
bn = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
B = lambda x: str(x).translate(bn)
stats = json.load(open(os.path.join(ROOT, "stats.json"), encoding="utf-8"))
rows = ["| বিষয় | প্রিলি নম্বর | টপিক | প্রশ্ন | বিস্তারিত পাঠ |", "|---|---|---|---|---|"]
for s, m, t, q, d in stats:
    rows.append(f"| {s} | {B(m)} | {B(t)} | {B(q)} | {B(d)}টি টপিক |")
rows.append(f"| **মোট** | **২০০** | **{B(sum(r[2] for r in stats))}** | **{B(sum(r[3] for r in stats))}** | **{B(sum(r[4] for r in stats))}টি টপিক** |")
tpl = open(os.path.join(ROOT, "README_template.md"), encoding="utf-8").read()
open(os.path.join(BOOK, "README.md"), "w", encoding="utf-8").write(tpl.replace("__STATS__", "\n".join(rows)))
z = os.path.join(TOP, f"bcs-book-v{VERSION}.zip")
skip = {"__pycache__", "out"}
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for r, ds, fs in os.walk(BOOK):
        ds[:] = [d for d in ds if d not in skip]
        for f in fs:
            if f == "stats.json" or f.endswith(".zip"):
                continue
            p = os.path.join(r, f); zf.write(p, os.path.join("bcs-book", os.path.relpath(p, BOOK)))
print(z, os.path.getsize(z), len(zipfile.ZipFile(z).namelist()))

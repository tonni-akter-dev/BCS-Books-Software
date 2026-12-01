"""বিসিএস বই তৈরি করে, সরাসরি মূল ফোল্ডারে (build.py নিজেই এটা চালায়)

মাস্টার বইয়ের নকশায় একটি স্থির (static) সাইট: ব্যাকএন্ড বা ডাটাবেস নেই।
  index.html   ← _source/site_static/index.html থেকে কপি
  books.js     ← সব বিষয় ও টপিকের পাঠ (HTML-এ রূপান্তরিত) আর MCQ
  vendor/      ← KaTeX (গণিতের সূত্র অফলাইনেও দেখায়)
GitHub Pages-এ পুরো ফোল্ডারটাই রিপোজিটরি হিসেবে দিন।
কম্পিউটারে ডাবল ক্লিক করে index.html খুললেও চলে (fetch ব্যবহার হয়নি, তাই file:// এ সমস্যা নেই)।
"""
import json, os, re, shutil
import html as H
from make_pages import render

ROOT = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(ROOT)
SITE = BOOK  # বই সরাসরি মূল ফোল্ডারে: index.html, books.js, vendor/
L = ["ক", "খ", "গ", "ঘ"]
bn = lambda n: str(n).translate(str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯"))
STYLE = {  # বইয়ের মলাটের রঙ ও তাকে লেখা ছোট নাম
    "bangla": ("#c3261d", "বাংলা"), "english": ("#1f6fd1", "English"), "bangladesh": ("#1f7a3d", "বাংলাদেশ"),
    "international": ("#0e7c86", "আন্তর্জাতিক"), "geography": ("#7a5c2e", "ভূগোল"), "science": ("#7a4fb0", "বিজ্ঞান"),
    "ict": ("#2d5bc4", "আইসিটি"), "math": ("#d9822b", "গণিত"), "mental": ("#a8326e", "মানসিক"), "ethics": ("#b7791f", "নৈতিকতা"),
}


def inline(s):
    h = render(s).strip()
    return h[3:-4] if h.startswith("<p>") and h.endswith("</p>") and h.count("<p>") == 1 else h


def chapter_html(t, c):
    study = c.get("study_md") or ""
    parts = []
    m = re.match(r"\s*> \*\*এই টপিক থেকে কী আসে:\*\*\s*(.+?)\n(?!>)", study + "\n", re.S)
    if m:
        why = re.sub(r"\n>\s?", " ", m.group(1)).strip()
        parts.append(f'<div class="box info"><span class="t">এই টপিক থেকে কী আসে</span>{inline(why)}</div>')
        study = study[m.end():]
    src = ""
    if study.strip():
        chunks = re.split(r"^(?=## )", study, flags=re.M)
        for ch in chunks:
            if re.match(r"## [^\n]*পড়ার উৎস", ch):
                src = ch
            else:
                parts.append(render(ch))
    else:
        notes = "\n".join(f"- {n}" for n in c.get("note", []))
        parts.append(render("> [!info] বিস্তারিত পাঠ আসছে\n> এই টপিকের পূর্ণাঙ্গ পাঠ এখনো লেখা হয়নি। আপাতত মূল তথ্যগুলো পড়ে নিচের প্রশ্নগুলো অনুশীলন করুন।\n\n## মূল তথ্য\n\n" + notes))
    body = "\n".join(parts)
    body = body.replace('<div class="written"><div class="q">', '<div class="written"><div class="q-t">')
    qs = c["questions"]
    if qs:
        body += f'\n<h2 id="mcq-{t["topic_id"]}">অনুশীলনী (MCQ): {bn(len(qs))}টি প্রশ্ন</h2>\n'
        for i, q in enumerate(qs, 1):
            ops = "".join(f'<button class="op" data-i="{j}"><b>{L[j]})</b> {inline(o)}</button>' for j, o in enumerate(q["options"]))
            body += (f'<div class="q" data-a="{q["answer"]}"><div class="qt"><span class="qn">{bn(i)}.</span>{inline(q["question"])}</div>'
                     f'<div class="ops">{ops}</div><div class="exp"><b>উত্তর: {L[q["answer"]]}) {inline(q["options"][q["answer"]])}</b>'
                     f'{render(q["explanation"])}</div></div>\n')
    if src:
        body += render(src)
    return body


def main(idx, content, status):
    shutil.rmtree(os.path.join(SITE, "vendor"), ignore_errors=True)
    shutil.copytree(os.path.join(ROOT, "site_static"), SITE, dirs_exist_ok=True)
    books = []
    for s in idx["subjects"]:
        color, short = STYLE.get(s["slug"], ("#5b6169", s["subject"]))
        chs = []
        for t in s["topics"]:
            c = content[t["topic_id"]]
            chs.append({"id": t["topic_id"], "title": t["title"], "section": t["section"], "topic": t["topic"],
                        "status": status.get(t["topic_id"], 0), "nq": len(c["questions"]), "html": chapter_html(t, c)})
        books.append({"id": s["slug"], "title": s["subject"], "short": short, "color": color,
                      "marks": s["prelim_marks"], "chapters": chs})
    data = json.dumps({"version": idx["version"], "books": books}, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(SITE, "books.js"), "w", encoding="utf-8") as f:
        f.write("window.BCS_BOOK=" + data.replace("</", "<\\/") + ";\n")
    print("site", round(os.path.getsize(os.path.join(SITE, "books.js")) / 1e6, 2), "MB books.js,", sum(len(b["chapters"]) for b in books), "chapters")

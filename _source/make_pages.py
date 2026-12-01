"""Markdown → HTML রূপান্তরের সহায়ক ফাংশন (make_site.py ব্যবহার করে)।
নিচের পুরোনো অংশ (আলাদা আলাদা পাতা) এখন আর ব্যবহার হয় না; বই এখন একটাই: মূল ফোল্ডারের index.html।

আগের বর্ণনা: book-template.html ছাঁচ থেকে বিসিএস বইয়ের HTML পাতা তৈরি করত।

তৈরি হয়:
  html/index.html                    বইয়ের মূল সূচিপত্র (সব বিষয়, তারকাসহ অগ্রগতি)
  html/<বিষয়>/index.html             বিষয়ের সূচিপত্র
  html/<বিষয়>/<topic_id>.html        প্রতিটি টপিকের পাতা

নিয়ম (প্রজেক্ট নির্দেশনা অনুযায়ী):
- ছাঁচের CSS ও JavaScript হুবহু থাকে। বদলায় শুধু data-book, <title>, ব্যাজ ও পথ, হিরো, <main>-এর সেকশন,
  ASP ব্যানারের অনুপ্রেরণার লাইন, আর #mcq-data।
- ASP Junaead ছাঁচ থেকেই তিন জায়গায় আসে (চিপ, ব্যানার, ফুটার); শেষে যাচাই করা হয়।

Markdown-এ বাক্সের নিয়ম:
  > [!mentor] (শিরোনাম ঐচ্ছিক)      🎓 শিক্ষকের কথা
  > [!tip] / [!trap] / [!info] / [!change] যাচাই: নভেম্বর ২০২৬
  > লেখা...
  এক লাইনের ধারাচিত্র: ```flow``` ব্লকে "ধ্বনি → শব্দ → বাক্য"
  লিখিত অংশে "**প্রশ্ন ১. ...**" দিয়ে শুরু হওয়া প্রতিটি প্রশ্ন আলাদা .written বাক্সে যায়।
"""
import html as H
import json, os, re, zlib
from markdown_it import MarkdownIt

ROOT = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(ROOT)                      # bcs/
MD = MarkdownIt("commonmark", {"html": False}).enable("table")
bn = lambda n: str(n).translate(str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯"))

BOX_TITLE = {"mentor": "শিক্ষকের কথা", "tip": "মনে রাখার কৌশল", "trap": "পরীক্ষার ফাঁদ",
             "info": "অতিরিক্ত তথ্য", "change": "দ্রুত বদলায়"}
GENERIC = {"", "ফাঁদ", "কৌশল", "মনে রাখার কৌশল", "পরীক্ষার ফাঁদ"}
STARS = {3: "★★★ সম্পন্ন", 2: "★★☆ বিস্তারিত, যাচাই বাকি", 0: "☆☆☆ বাকি"}
ASP_LINES = [
    "প্রতিটি পাতা সেই লক্ষ্যের দিকে আরও এক ধাপ। আজকের পড়াটা শেষ করুন, কালকের আপনি ধন্যবাদ দেবে।",
    "ধারাবাহিকতাই জয়ের চাবি। রোজ একটু, কিন্তু রোজ।",
    "আজ যা বুঝে পড়লেন, পরীক্ষার হলে সেটাই আত্মবিশ্বাস হয়ে ফিরবে।",
    "কঠিন অধ্যায়টা শেষ করলেই পথটা সহজ হয়ে যায়। এগিয়ে চলুন।",
    "ভুল থেকে শেখা মানেই এক ধাপ এগোনো। আবার চেষ্টা করুন।",
    "ছোট ছোট অধ্যায়, বড় স্বপ্ন। আপনি পারবেন।",
    "যে প্রস্তুতি নেয়, সুযোগ তার কাছেই আসে।",
    "মনোযোগ দিয়ে এক ঘণ্টা, অমনোযোগে তিন ঘণ্টার চেয়ে দামি।",
]


# ---------- ছাঁচে বসানো ----------
def fill(title, crumb_html, hero_html, main_html, mcq, asp_line):
    out = TPL
    out = out.replace('<html lang="bn" data-book="bcs">', '<html lang="bn" data-book="bcs">', 1)
    out = re.sub(r"<title>.*?</title>", lambda m: f"<title>{H.escape(title)} · বিসিএস বই</title>", out, count=1)
    out = re.sub(r'<span class="book-badge">.*?</span>', '<span class="book-badge">বিসিএস বই</span>', out, count=1)
    out = re.sub(r'<span class="crumb">.*?</span>', lambda m: f'<span class="crumb">{crumb_html}</span>', out, count=1)
    out = re.sub(r'(<div class="hero"><div class="in">).*?(</div></div>\n\n<div class="wrap">)',
                 lambda m: m.group(1) + "\n" + hero_html + "\n" + m.group(2), out, count=1, flags=re.S)
    out = re.sub(r"(\n<main>\n).*?(\n</main>\n)", lambda m: m.group(1) + main_html + m.group(2), out, count=1, flags=re.S)  # মন্তব্যের "<main>" এড়াতে লাইনসহ মেলানো
    out = re.sub(r'(<div class="name">ASP Junaead</div>\s*<p>).*?(</p>)', lambda m: m.group(1) + H.escape(asp_line) + m.group(2), out, count=1, flags=re.S)
    data = json.dumps(mcq, ensure_ascii=False, indent=0).replace("</", "<\\/")
    out = re.sub(r'(<script type="application/json" id="mcq-data">).*?(</script>)', lambda m: m.group(1) + "\n" + data + "\n" + m.group(2), out, count=1, flags=re.S)
    return out


def check(page, path):
    errs = []
    if page.count("ASP Junaead") < 3 or 'class="asp-chip">ASP Junaead' not in page or 'class="name">ASP Junaead' not in page or "· ASP Junaead</footer>" not in page:
        errs.append("ASP Junaead তিন জায়গায় নেই")
    for part in ("<style>", "</style>", "function buildMCQ()", "function toggleTheme()"):
        if part not in page:
            errs.append("ছাঁচের অংশ নেই: " + part)
    if TPL[TPL.index("<style>"):TPL.index("</style>")] not in page:
        errs.append("CSS বদলে গেছে")
    js = TPL[TPL.index("<script>\nconst BN"):TPL.index("</script>", TPL.index("<script>\nconst BN"))]
    if js not in page:
        errs.append("JS বদলে গেছে")
    if errs:
        raise SystemExit(f"{path}: " + "; ".join(errs))


# ---------- Markdown → HTML ----------
def protect_math(s):
    store = []
    def keep(m):
        store.append(m.group(0)); return f"MATHXX{len(store)-1}XX"
    s = re.sub(r"\$\$[\s\S]+?\$\$", keep, s)
    s = re.sub(r"\$[^$\n]+?\$", keep, s)
    return s, store


def restore_math(s, store):
    return re.sub(r"MATHXX(\d+)XX", lambda m: H.escape(store[int(m.group(1))], quote=False), s)


def render(md_text):
    s, store = protect_math(md_text)
    out = MD.render(s)
    # বাক্স
    def box(m):
        inner = m.group(1).strip()
        mm = re.match(r"<p>\[!(mentor|tip|trap|info|change)\][ \t]*([^\n<]*)\n?", inner)
        if not mm:
            return f'<div class="box info">{inner}</div>'
        kind, title = mm.group(1), mm.group(2).strip()
        rest = inner[mm.end():].lstrip()
        if rest.startswith("</p>"):
            rest = rest[4:].lstrip()
        elif not rest.startswith("<"):
            rest = "<p>" + rest
        rest = re.sub(r"^<p>\s*</p>", "", rest.strip())
        if title in GENERIC or (kind == "change" and not title):
            title = BOX_TITLE[kind] if kind != "change" or not title else title
        return f'<div class="box {kind}"><span class="t">{title}</span>{rest}</div>'
    out = re.sub(r"<blockquote>\s*(.*?)</blockquote>", box, out, flags=re.S)
    out = out.replace("<table>", '<div class="tbl"><table>').replace("</table>", "</table></div>")
    # এক লাইনের ধারাচিত্র
    def flow(m):
        text = H.unescape(m.group(1)).strip()
        parts = [p.strip() for p in re.split(r"\s*→\s*", text) if p.strip()]
        return '<div class="flow">' + '<i>→</i>'.join(f"<span>{H.escape(p)}</span>" for p in parts) + "</div>"
    out = re.sub(r'<pre><code class="language-flow">(.*?)</code></pre>', flow, out, flags=re.S)
    return restore_math(out, store)


def written(section_html):
    parts = re.split(r"(?=<p><strong>প্রশ্ন)", section_html)
    out = parts[0]
    for p in parts[1:]:
        m = re.match(r"<p><strong>(.*?)</strong>(.*?)</p>", p, re.S)
        q = m.group(1) + m.group(2)
        out += f'<div class="written"><div class="q">{q.strip()}</div>{p[m.end():].strip()}</div>'
    return out


def mcq_text(s):
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"**\1**", s)
    s = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"\1", s)
    return s


# ---------- পাতা ----------
def crumb(parts, depth_links):
    return " › ".join(f'<a href="{h}">{H.escape(t)}</a>' if h else H.escape(t) for t, h in zip(parts, depth_links))


def topic_page(t, c, subj, prev_t, next_t):
    study = c.get("study_md") or ""
    why = ""
    m = re.match(r"\s*> \*\*এই টপিক থেকে কী আসে:\*\*\s*(.+?)\n(?!>)", study + "\n", re.S)
    if m:
        why = re.sub(r"\n>\s?", " ", m.group(1)).strip()
        study = study[m.end():]
    sections, src_sec = [], None
    chunks = re.split(r"^## ", study, flags=re.M)
    if chunks[0].strip():
        sections.append(("ভূমিকা", chunks[0]))
    for ch in chunks[1:]:
        head, _, body = ch.partition("\n")
        head = re.sub(r"^[০-৯0-9]+\.\s*", "", head.strip())
        if "পড়ার উৎস" in head:
            src_sec = (head, body)
        else:
            sections.append((head, body))
    if not study.strip():
        notes = "\n".join(f"- {n}" for n in c.get("note", []))
        sections = [("মূল তথ্য", "> [!info] বিস্তারিত পাঠ আসছে\n> এই টপিকের পূর্ণাঙ্গ পাঠ এখনো লেখা হয়নি। আপাতত মূল তথ্যগুলো পড়ে নিচের প্রশ্নগুলো অনুশীলন করুন।\n\n" + notes)]
    main, n = [], 0
    for head, body in sections:
        n += 1
        h = render(body)
        if "লিখিত" in head:
            h = written(h)
        main.append(f'<section id="s{n}">\n  <h2><span class="n">{bn(n)}</span>{H.escape(head)}</h2>\n{h}</section>')
    n += 1
    main.append(f'<section id="mcq">\n  <h2><span class="n">{bn(n)}</span>অনুশীলনী (MCQ)</h2>\n'
                '  <div class="score"><span id="sc-r">সঠিক: ০</span><span id="sc-w">ভুল: ০</span><span id="sc-t">মোট: ০</span><button class="reset" onclick="buildMCQ()">আবার শুরু</button></div>\n'
                '  <div id="mcq-list"></div>\n</section>')
    n += 1
    nav = '<p>' + (f'<a href="{prev_t["topic_id"]}.html">← আগের: {H.escape(prev_t["title"])}</a>' if prev_t else "") + \
          (" · " if prev_t and next_t else "") + (f'<a href="{next_t["topic_id"]}.html">পরের: {H.escape(next_t["title"])} →</a>' if next_t else "") + \
          f'</p><p><a href="index.html">{H.escape(subj["subject"])}: সব টপিক</a> · <a href="../index.html">বইয়ের মূল সূচিপত্র</a></p>'
    src_html = render(src_sec[1]) if src_sec else "<p>বোর্ড বইয়ের সংশ্লিষ্ট অধ্যায়ের তালিকা বিস্তারিত পাঠ লেখার সময় যোগ হবে।</p>"
    main.append(f'<section id="src">\n  <h2><span class="n">{bn(n)}</span>{H.escape(src_sec[0]) if src_sec else "পড়ার উৎস"}</h2>\n{src_html}\n{nav}\n</section>')

    words = len(re.sub(r"[#|*>\-`$]", " ", study).split())
    minutes = max(5, round((words / 120 + len(c["questions"]) * 0.4) / 5) * 5)
    meta = ["প্রিলি"] + (["লিখিত"] if any("লিখিত" in h for h, _ in sections) else []) + \
           [f"পড়ার সময় ~{bn(minutes)} মিনিট", f"MCQ {bn(len(c['questions']))}টি", STARS[t["status"]]]
    hero = (f'  <div class="subject">{H.escape(subj["subject"])} · প্রিলি নম্বর {bn(subj["prelim_marks"])} · টপিক {t["topic_id"]}</div>\n'
            f'  <h1>{H.escape(t["title"])}</h1>\n'
            f'  <div class="meta">{"".join(f"<span>{H.escape(x)}</span>" for x in meta)}</div>\n')
    if why:
        hero += f'  <div class="why"><b>এই টপিক থেকে কী আসে:</b> {render(why).strip()[3:-4]}</div>'
    mcq = [{"id": q["id"], "question": mcq_text(q["question"]), "options": [mcq_text(o) for o in q["options"]],
            "answer": q["answer"], "explanation": mcq_text(q["explanation"])} for q in c["questions"]]
    asp = ASP_LINES[zlib.crc32(t["topic_id"].encode()) % len(ASP_LINES)]
    cr = crumb([subj["subject"], t["section"], t["topic"]], ["index.html", None, None])
    return fill(t["title"], cr, hero, "\n\n".join(main), mcq, asp)


def empty_mcq_section():
    # সূচিপত্র পাতায় ছাঁচের JS যাতে ভুল না দেখায়, তাই খালি ও লুকানো MCQ অংশ
    return ('<section id="mcq" hidden><div class="score"><span id="sc-r"></span><span id="sc-w"></span>'
            '<span id="sc-t"></span></div><div id="mcq-list"></div></section>')


def subject_index(subj):
    st = [t["status"] for t in subj["topics"]]
    done, half = st.count(3), st.count(2)
    hero = (f'  <div class="subject">বিসিএস প্রিলি · {bn(subj["prelim_marks"])} নম্বর · {bn(len(st))}টি টপিক</div>\n'
            f'  <h1>{H.escape(subj["subject"])}</h1>\n'
            f'  <div class="meta"><span>★★★ সম্পন্ন {bn(done)}টি</span>{f"<span>★★☆ যাচাই বাকি {bn(half)}টি</span>" if half else ""}'
            f'<span>☆☆☆ বাকি {bn(len(st)-done-half)}টি</span><span>MCQ {bn(sum(t["question_count"] for t in subj["topics"]))}টি</span></div>\n'
            '  <div class="why"><b>কীভাবে পড়বেন:</b> ★★★ চিহ্নের টপিকগুলোর পূর্ণাঙ্গ পাঠ তৈরি। বাকিগুলোতে আপাতত সংক্ষিপ্ত নোট ও প্রশ্ন আছে; ক্রমে বিস্তারিত হবে।</div>')
    main, n, groups = [], 0, {}
    for t in subj["topics"]:
        groups.setdefault(t["section"], []).append(t)
    for sec, ts in groups.items():
        n += 1
        rows = "".join(f'<tr><td>{bn(i)}</td><td><a href="{t["topic_id"]}.html">{H.escape(t["title"])}</a><br><small>{H.escape(t["topic"])}</small></td>'
                       f'<td>{"<strong>" if t["status"]==3 else ""}{STARS[t["status"]]}{"</strong>" if t["status"]==3 else ""}</td><td>{bn(t["question_count"])}</td></tr>'
                       for i, t in enumerate(ts, 1))
        main.append(f'<section id="s{n}">\n  <h2><span class="n">{bn(n)}</span>{H.escape(sec)}</h2>\n'
                    f'<div class="tbl"><table><tr><th>#</th><th>টপিক</th><th>অবস্থা</th><th>MCQ</th></tr>{rows}</table></div>\n</section>')
    main.append('<p><a href="../index.html">← বইয়ের মূল সূচিপত্র</a></p>')
    main.append(empty_mcq_section())
    return fill(subj["subject"] + ": সূচিপত্র", crumb([subj["subject"]], [None]), hero, "\n\n".join(main), [], ASP_LINES[0])


def book_index(idx, nxt, updated):
    alls = [t for s in idx["subjects"] for t in s["topics"]]
    done = [t for t in alls if t["status"] == 3]
    half = sum(t["status"] == 2 for t in alls)
    qn = sum(t["question_count"] for t in alls)
    hero = ('  <div class="subject">৫০তম বিসিএস থেকে চালু প্রিলি সিলেবাস · ১০ বিষয় · ২০০ নম্বর</div>\n'
            '  <h1>বিসিএস বই: মূল সূচিপত্র</h1>\n'
            f'  <div class="meta"><span>সংস্করণ {bn(idx["version"])}</span><span>{H.escape(updated)}</span>'
            f'<span>★★★ সম্পন্ন {bn(len(done))}/{bn(len(alls))} টপিক</span><span>MCQ {bn(qn)}টি</span></div>\n'
            f'  <div class="why"><b>পরের কাজ:</b> {render(nxt).strip()[3:-4] if nxt else "—"}</div>')
    rows = ""
    for s in idx["subjects"]:
        st = [t["status"] for t in s["topics"]]
        d, h = st.count(3), st.count(2)
        pct = round(100 * (d + h / 2) / len(st))
        bar = "★" * round(pct / 10) + "☆" * (10 - round(pct / 10))
        rows += (f'<tr><td><a href="{s["slug"]}/index.html"><strong>{H.escape(s["subject"])}</strong></a></td><td>{bn(s["prelim_marks"])}</td>'
                 f'<td>{bn(len(st))}</td><td>{bn(d)}{f" (+{bn(h)} যাচাই বাকি)" if h else ""}</td><td>{bar} {bn(pct)}%</td></tr>')
    main = [f'<section id="s1">\n  <h2><span class="n">১</span>বিষয়ভিত্তিক অগ্রগতি</h2>\n'
            '<div class="box tip"><span class="t">তারকার মানে</span>★★★ সম্পন্ন: পূর্ণাঙ্গ পাঠ, লিখিত অংশ ও কমপক্ষে ৪০টি MCQ · ★★☆ বিস্তারিত আছে, বই মিলিয়ে যাচাই বাকি · ☆☆☆ এখনো সংক্ষিপ্ত নোট</div>\n'
            f'<div class="tbl"><table><tr><th>বিষয়</th><th>নম্বর</th><th>টপিক</th><th>সম্পন্ন</th><th>অগ্রগতি</th></tr>{rows}</table></div>\n</section>']
    items = "".join(f'<li><a href="{t["slug"]}/{t["topic_id"]}.html">{H.escape(t["title"])}</a> <small>({H.escape(t["subj"])} · {bn(t["question_count"])}টি MCQ)</small></li>' for t in done)
    main.append(f'<section id="s2">\n  <h2><span class="n">২</span>এখনই পড়ার মতো টপিক ★★★</h2>\n<ol>{items}</ol>\n</section>')
    main.append('<section id="s3">\n  <h2><span class="n">৩</span>কীভাবে ব্যবহার করবেন</h2>\n'
                '<div class="box mentor"><span class="t">শিক্ষকের কথা</span>প্রতিদিন একটা টপিক: আগে "এক নজরে" ছক, তারপর পুরো পাঠ, শেষে MCQ। যেগুলো ভুল হলো, পরদিন শুধু সেগুলো আবার দেখুন। এভাবে এক মাসে বাংলা ব্যাকরণের বড় অংশ শেষ হয়ে যাবে।</div>\n'
                '<ul><li>প্রতিটি পাতার উপরে 🌓 বোতামে রাতের মোড।</li><li>বাম পাশের সূচিপত্রে ক্লিক করে অংশে অংশে যাওয়া যায়।</li>'
                '<li>সুন্দর ফন্ট ও গণিতের সূত্রের জন্য ইন্টারনেট সংযোগ থাকলে ভালো; না থাকলেও লেখা পড়া যাবে।</li></ul>\n</section>')
    main.append(empty_mcq_section())
    return fill("মূল সূচিপত্র", "সূচিপত্র", hero, "\n\n".join(main), [], ASP_LINES[1])


def main(idx, content, status, nxt, updated):
    root = os.path.join(BOOK, "html")
    pages = 0
    for s in idx["subjects"]:
        for t in s["topics"]:
            t["status"] = status.get(t["topic_id"], 0)
            t["slug"], t["subj"] = s["slug"], s["subject"]
    for s in idx["subjects"]:
        d = os.path.join(root, s["slug"]); os.makedirs(d, exist_ok=True)
        ts = s["topics"]
        for i, t in enumerate(ts):
            page = topic_page(t, content[t["topic_id"]], s, ts[i-1] if i else None, ts[i+1] if i+1 < len(ts) else None)
            p = os.path.join(d, t["topic_id"] + ".html"); check(page, p)
            open(p, "w", encoding="utf-8").write(page); pages += 1
        page = subject_index(s); p = os.path.join(d, "index.html"); check(page, p)
        open(p, "w", encoding="utf-8").write(page); pages += 1
    page = book_index(idx, nxt, updated); p = os.path.join(root, "index.html"); check(page, p)
    open(p, "w", encoding="utf-8").write(page); pages += 1
    print("HTML pages", pages)

"""বিসিএস কনটেন্ট বিল্ডার (সংস্করণ ২)

উৎস:
  src/*.txt     — পুরোনো লাইনভিত্তিক ফরম্যাট (T|N|Q লাইন)
  src_md/*.md   — বিস্তারিত পাঠ (=== TOPIC / --- STUDY / --- Q)
একই topic_id দুই জায়গায় থাকলে src_md-এর সংস্করণ রাখা হয়।
"""
import json, os, glob, shutil, sys, random, re

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
SRC_MD = os.path.join(ROOT, "src_md")
BOOK = os.path.dirname(ROOT)          # bcs/ ফোল্ডার: এখানেই content/, notes/, html/, index.json তৈরি হয়
OUT = BOOK
VERSION = 8
# যেসব বিষয় পুরোপুরি নতুন ফরম্যাটে লেখা শেষ, সেগুলোর পুরোনো txt টপিক পুরো বাদ যায়
FULL_REWRITE = {"গাণিতিক যুক্তি"}

SUBJECTS = {
    "বাংলা": ("bangla", 30),
    "ইংরেজি": ("english", 30),
    "বাংলাদেশ বিষয়াবলি": ("bangladesh", 25),
    "আন্তর্জাতিক বিষয়াবলি": ("international", 25),
    "ভূগোল, পরিবেশ ও দুর্যোগ": ("geography", 10),
    "সাধারণ বিজ্ঞান": ("science", 15),
    "কম্পিউটার ও তথ্যপ্রযুক্তি": ("ict", 15),
    "গাণিতিক যুক্তি": ("math", 20),
    "মানসিক দক্ষতা": ("mental", 15),
    "নৈতিকতা, মূল্যবোধ ও সুশাসন": ("ethics", 15),
}
LETTERS = ["ক", "খ", "গ", "ঘ"]
errors = []


def make_question(topic_id, n, opts, ans_idx, explanation_md, where):
    if len(set(opts)) != 4:
        errors.append(f"{where} duplicate options")
    qid = f"{topic_id}-q{n:02d}"
    correct = opts[ans_idx]
    opts = list(opts)
    random.Random(qid).shuffle(opts)
    return {"id": qid, "options": opts, "answer": opts.index(correct),
            "explanation": explanation_md, "source": "অনুশীলন", "verified": False}


def parse_txt(path):
    topics, cur = [], None
    for ln, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.rstrip("\n")
        if not line.strip():
            continue
        parts = line.split("|")
        where = f"{os.path.basename(path)}:{ln}"
        kind = parts[0]
        if kind == "T":
            if len(parts) != 6:
                errors.append(f"{where} T needs 6 fields"); continue
            _, tid, subj, section, topic, title = parts
            cur = {"topic_id": tid, "subject": subj, "section": section,
                   "topic": topic, "title": title, "note": [], "study_md": None,
                   "questions": []}
            topics.append(cur)
        elif kind == "N":
            if len(parts) != 2:
                errors.append(f"{where} N has '|' inside"); continue
            cur["note"].append(parts[1])
        elif kind == "Q":
            if len(parts) != 8 or parts[6] not in ("0", "1", "2", "3"):
                errors.append(f"{where} bad Q line"); continue
            _, q, a, b, c, d, ans, exp = parts
            qq = make_question(cur["topic_id"], len(cur["questions"]) + 1,
                               [a, b, c, d], int(ans), exp, where)
            qq["question"] = q
            cur["questions"].append(qq)
        else:
            errors.append(f"{where} unknown line type")
    return topics


def parse_md(path):
    topics = []
    text = open(path, encoding="utf-8").read()
    for block in re.split(r"^=== TOPIC ", text, flags=re.M)[1:]:
        header, _, rest = block.partition("\n")
        f = [x.strip() for x in header.split("|")]
        if len(f) != 5:
            errors.append(f"{path}: bad TOPIC header {header}"); continue
        tid, subj, section, topic, title = f
        parts = re.split(r"^--- (STUDY|Q)\s*$", rest, flags=re.M)
        t = {"topic_id": tid, "subject": subj, "section": section, "topic": topic,
             "title": title, "note": [], "study_md": "", "questions": []}
        for kind, body in zip(parts[1::2], parts[2::2]):
            where = f"{os.path.basename(path)}:{tid}"
            if kind == "STUDY":
                t["study_md"] = body.strip()
                continue
            lines = body.strip("\n").split("\n")
            q_lines, opts, ans, sol, mode = [], {}, None, [], "q"
            for l in lines:
                m = re.match(r"^([abcd])\) (.*)$", l)
                if mode == "q" and m:
                    mode = "opt"
                if mode in ("q",):
                    q_lines.append(l)
                elif mode == "opt" and m:
                    opts[m.group(1)] = m.group(2).strip()
                elif l.startswith("ans:"):
                    ans = l.split(":", 1)[1].strip(); mode = "ans"
                elif l.startswith("sol:"):
                    mode = "sol"
                elif mode == "sol":
                    sol.append(l)
            if sorted(opts) != ["a", "b", "c", "d"] or ans not in opts:
                errors.append(f"{where} q{len(t['questions'])+1} malformed"); continue
            sol_md = "\n\n".join(x for x in (s.rstrip() for s in sol) if x.strip())
            qq = make_question(tid, len(t["questions"]) + 1,
                               [opts[k] for k in "abcd"], "abcd".index(ans), sol_md, where)
            qq["question"] = "\n".join(q_lines).strip()
            t["questions"].append(qq)
        topics.append(t)
    return topics


def topic_markdown(t):
    out = [f"# {t['title']}", "",
           f"**বিষয়:** {t['subject']} · **অংশ:** {t['section']} · **টপিক:** {t['topic']}", ""]
    if t["study_md"]:
        out += [t["study_md"], ""]
    elif t["note"]:
        out += ["## মূল তথ্য", ""] + [f"- {n}" for n in t["note"]] + [""]
    out += ["---", "", "## অনুশীলনী", ""]
    for i, q in enumerate(t["questions"], 1):
        out += [f"**প্রশ্ন {to_bn(i)}.** {q['question']}", ""]
        out += [f"{LETTERS[j]}) {o}  " for j, o in enumerate(q["options"])] + [""]
    out += ["---", "", "## উত্তর ও ব্যাখ্যা", ""]
    for i, q in enumerate(t["questions"], 1):
        out += [f"**{to_bn(i)}. উত্তর: {LETTERS[q['answer']]}) {q['options'][q['answer']]}**", "",
                q["explanation"], ""]
    return "\n".join(out)


def to_bn(n):
    return str(n).translate(str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯"))


def main():
    txt_topics = [t for p in sorted(glob.glob(os.path.join(SRC, "*.txt"))) for t in parse_txt(p)]
    md_topics = [t for p in sorted(glob.glob(os.path.join(SRC_MD, "*.md"))) for t in parse_md(p)]
    md_ids = {t["topic_id"] for t in md_topics}
    # একই topic_id src_md-তে থাকলে পুরোনোটা বাদ; FULL_REWRITE বিষয়ের সব পুরোনো টপিক বাদ
    topics = [t for t in txt_topics if t["topic_id"] not in md_ids and t["subject"] not in FULL_REWRITE]
    topics += md_topics

    ids = [t["topic_id"] for t in topics]
    if len(ids) != len(set(ids)):
        errors.append("duplicate topic ids")
    for t in topics:
        if t["subject"] not in SUBJECTS:
            errors.append(f"{t['topic_id']} unknown subject")
        if len(t["questions"]) < 3:
            errors.append(f"{t['topic_id']} has <3 questions")
        if not (t["note"] or t["study_md"]):
            errors.append(f"{t['topic_id']} has no study content")
        qs = [q["question"] for q in t["questions"]]
        if len(qs) != len(set(qs)):
            errors.append(f"{t['topic_id']} duplicate question text")
    if errors:
        print("\n".join(errors)); sys.exit(1)

    order = list(SUBJECTS)
    topics.sort(key=lambda t: (order.index(t["subject"]), t["topic_id"]))

    for d in ("content", "notes", "html"):
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)
    index = {"title": "বিসিএস প্রিলিমিনারি প্রস্তুতি কনটেন্ট", "version": VERSION,
             "mark_distribution_note": "৫০তম বিসিএস থেকে প্রযোজ্য মানবণ্টন, মোট ২০০",
             "math_format": "study_md ও explanation-এ Markdown; গাণিতিক রাশি $...$ ও $$...$$ (LaTeX) আকারে",
             "subjects": []}
    by_subj = {}
    for t in topics:
        slug, marks = SUBJECTS[t["subject"]]
        rel_json = f"content/{slug}/{t['topic_id']}.json"
        rel_md = f"notes/{slug}/{t['topic_id']}.md"
        for rel, data in ((rel_json, None), (rel_md, None)):
            os.makedirs(os.path.dirname(os.path.join(OUT, rel)), exist_ok=True)
        with open(os.path.join(OUT, rel_json), "w", encoding="utf-8") as f:
            json.dump(t, f, ensure_ascii=False, indent=2)
        with open(os.path.join(OUT, rel_md), "w", encoding="utf-8") as f:
            f.write(topic_markdown(t))
        s = by_subj.setdefault(t["subject"], {"subject": t["subject"], "slug": slug,
                                             "prelim_marks": marks, "topics": []})
        s["topics"].append({"topic_id": t["topic_id"], "section": t["section"],
                            "topic": t["topic"], "title": t["title"],
                            "file": rel_json, "notes": rel_md,
                            "has_detailed_study": bool(t["study_md"]),
                            "question_count": len(t["questions"])})
    index["subjects"] = [by_subj[s] for s in order if s in by_subj]
    with open(os.path.join(OUT, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)

    # প্রতিটি বিষয়ের নোটের সূচিপত্র
    for s in index["subjects"]:
        lines = [f"# {s['subject']} — সূচিপত্র", "",
                 f"প্রিলিমিনারিতে নম্বর: {to_bn(s['prelim_marks'])}", ""]
        sec = None
        for tp in s["topics"]:
            if tp["section"] != sec:
                sec = tp["section"]; lines += ["", f"## {sec}", ""]
            mark = " ⭐ বিস্তারিত পাঠ" if tp["has_detailed_study"] else ""
            lines.append(f"- [{tp['title']}]({tp['topic_id']}.md) — {to_bn(tp['question_count'])}টি প্রশ্ন{mark}")
        with open(os.path.join(OUT, "notes", s["slug"], "00-সূচিপত্র.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    stats = [(s["subject"], s["prelim_marks"], len(s["topics"]),
              sum(x["question_count"] for x in s["topics"]),
              sum(x["has_detailed_study"] for x in s["topics"])) for s in index["subjects"]]
    json.dump(stats, open(os.path.join(ROOT, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for row in stats:
        print(*row)
    print("TOTAL topics", sum(r[2] for r in stats), "questions", sum(r[3] for r in stats))

    # বইয়ের তারকা (টপিকের অবস্থা) নেওয়া হয় ../PROGRESS.md থেকে
    progress = open(os.path.join(BOOK, "PROGRESS.md"), encoding="utf-8").read()
    status = {}
    for m in re.finditer(r"^\|\s*[০-৯0-9]+\s*\|\s*([a-z]+-[a-z-]*\d+)\s*\|[^|]*\|\s*([^|]*)\|", progress, re.M):
        status[m.group(1)] = 3 if "✅" in m.group(2) else 2 if "🟨" in m.group(2) else 0
    nxt = re.search(r"## পরের কাজ[^\n]*\n+1\. (.+)", progress)
    upd = re.search(r"\*\*সর্বশেষ আপডেট:\*\*\s*([^·\n]+)", progress)
    content = {t["topic_id"]: t for t in topics}
    # বই একটাই: মূল ফোল্ডারের index.html + books.js (মাস্টার বইয়ের নকশা)
    import make_site
    make_site.main(index, content, status)


if __name__ == "__main__":
    main()

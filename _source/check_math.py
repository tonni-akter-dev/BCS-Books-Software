"""গণিতের প্রতিটি প্রশ্নের উত্তর স্বাধীনভাবে হিসাব করে মেলানো।
প্রতিটি এন্ট্রি: প্রশ্ন আইডি → সঠিক অপশনে যে লেখা থাকতে হবে।"""
import json, glob, math, os
from fractions import Fraction as F
from itertools import permutations

bn = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
B = lambda x: str(x).translate(bn)
def fmt(x):
    if isinstance(x, float):
        x = round(x, 2)
        if x == int(x): x = int(x)
    return B(x)

primes = [n for n in range(2, 101) if all(n % d for d in range(2, int(n**.5) + 1))]
lcm = lambda *a: math.lcm(*a)
gcd = lambda *a: math.gcd(*a)
def ci(p, r, n): return p * (1 + r / 100) ** n

E = {
 # math-01
 "math-01-q01": fmt(len(primes)),
 "math-01-q02": [B(n) for n in (12345, 23454, 34561, 45670) if sum(map(int, str(n))) % 9 == 0][0],
 "math-01-q03": fmt(pow(7, 23, 10)),
 "math-01-q04": fmt(sum(range(1, 51))),
 "math-01-q05": fmt(sum(range(1, 40, 2))),
 "math-01-q06": [B(n) for n in (51, 57, 91, 97) if n in primes][0],
 "math-01-q07": fmt(sum(i * i for i in range(1, 11))),
 # math-02
 "math-02-q01": fmt(gcd(18, 24, 36)),
 "math-02-q02": fmt(384 // 8),
 "math-02-q03": fmt(lcm(12, 15, 20) + 5),
 "math-02-q04": fmt(gcd(29 - 5, 49 - 5)),
 "math-02-q05": fmt(lcm(6, 8, 12)),
 "math-02-q06": r"\frac{8}{3}" if F(lcm(2, 4, 8), gcd(3, 9, 27)) == F(8, 3) else "X",
 "math-02-q07": B(21) + " ও " + B(28) if lcm(21, 28) == 84 and F(21, 28) == F(3, 4) else "X",
 # math-03
 "math-03-q01": r"\frac{1}{3}",
 "math-03-q02": r"\frac{3}{11}" if F(27, 99) == F(3, 11) else "X",
 "math-03-q03": r"\frac{1}{6}" if F(15, 90) == F(1, 6) else "X",
 "math-03-q04": fmt(0.0081 ** 0.5),
 "math-03-q05": r"\frac{2}{3}" if max(F(2,3), F(3,5), F(5,8), F(7,11)) == F(2,3) else "X",
 "math-03-q06": fmt(8 + 4 / 2 * 3 - 1),
 # math-04
 "math-04-q01": fmt(500 * 15 / 100),
 "math-04-q02": fmt(45 * 100 / 30),
 "math-04-q03": fmt(25 / 125 * 100) + "%",
 "math-04-q04": "৪% হ্রাস" if round(100 * 1.2 * 0.8, 6) == 96 else "X",
 "math-04-q05": fmt(120 / 0.6),
 "math-04-q06": fmt(25 / 125 * 100) + "%",
 # math-05
 "math-05-q01": fmt(20 / 80 * 100) + "%",
 "math-05-q02": fmt(450 * 100 / 90),
 "math-05-q03": fmt(400 * 1.2),
 "math-05-q04": fmt((10 - 8) / 8 * 100) + "%",
 "math-05-q05": fmt(1000 * 0.9 / 1.2),
 "math-05-q06": B(round((2400 - (1200/1.2 + 1200/0.8)) / -(1200/1.2 + 1200/0.8) * 100)) + "% ক্ষতি",
 # math-06
 "math-06-q01": fmt(5000 * 8 * 3 / 100),
 "math-06-q02": fmt(100 / 10),
 "math-06-q03": fmt(6000 / 1.2),
 "math-06-q04": fmt(100 * 960 / (8000 * 2)) + "%",
 "math-06-q05": fmt(200 / (100 / 8)),
 # math-07
 "math-07-q01": fmt(ci(10000, 10, 2) - 10000),
 "math-07-q02": fmt(ci(5000, 10, 2) - 5000 - 1000),
 "math-07-q03": fmt(ci(100, 10, 5) - 100 - 50),
 "math-07-q04": fmt(ci(8000, 5, 2)),
 "math-07-q05": fmt(3 * 3),
 # math-08
 "math-08-q01": fmt(int((4 * 16) ** .5)),
 "math-08-q02": fmt(8 * 8 // 4),
 "math-08-q03": fmt(600 * 5 // 10),
 "math-08-q04": "৮ : ১২ : ১৫",
 "math-08-q05": fmt(4400 * (5000*12) // (5000*12 + 6000*10)),
 "math-08-q06": [B(3*x) + " ও " + B(5*x) for x in range(1, 20) if F(3*x+10, 5*x+10) == F(5, 7)][0],
 # math-09
 "math-09-q01": fmt(sum(range(1, 11)) / 10),
 "math-09-q02": fmt(6 * 21 - 5 * 20),
 "math-09-q03": fmt([s for s in range(1, 50) if (50 - s - 5) == 4 * (s - 5)][0]),
 "math-09-q04": fmt(40 * 0.9 / 0.8 - 40),
 "math-09-q05": fmt(11 * 42 - 10 * 40),
 "math-09-q06": fmt(60 - 30),
 # math-10
 "math-10-q01": fmt(1 / (F(1, 10) + F(1, 15))),
 "math-10-q02": fmt(12 * 15 // 9),
 "math-10-q03": fmt(1 / (F(1, 6) - F(1, 8))),
 "math-10-q04": fmt(1 / (F(1, 12) - F(1, 20))),
 "math-10-q05": fmt(1 / (2 * F(1, 14) / 3)),
 # math-11
 "math-11-q01": fmt(72 * 5 / 18),
 "math-11-q02": fmt(150 / (54 * 5 / 18)),
 "math-11-q03": fmt(500 / 25 * 18 / 5),
 "math-11-q04": fmt((12 + 8) / 2),
 "math-11-q05": fmt((12 - 8) / 2),
 "math-11-q06": fmt(2 * 40 * 60 / 100),
 # math-12
 "math-12-q01": fmt(25 - 12),
 "math-12-q02": fmt(9 + 20),
 "math-12-q03": fmt(9 - 2),
 "math-12-q04": fmt(8 - 6),
 "math-12-q05": "(x - 2)(x - 3)",
 "math-12-q06": fmt(4**3 - 3*3*4),
 "math-12-q07": fmt(101**2 - 99**2),
 # math-13
 "math-13-q01": fmt(5 + 7),
 "math-13-q02": "৩ ও ৪" if all(x*x - 7*x + 12 == 0 for x in (3, 4)) else "X",
 "math-13-q03": fmt((10 + 4) // 2),
 "math-13-q04": "x > 4",
 "math-13-q05": fmt(8 // 2),
 "math-13-q06": fmt((25 + 5) // 2),
 # math-14
 "math-14-q01": fmt(int(math.log2(32))),
 "math-14-q02": fmt(int(math.log2(64))),
 "math-14-q03": r"3\sqrt{2}" if abs((3 * 2**.5)**4 - 324) < 1e-9 else "X",
 "math-14-q04": fmt(round(math.log10(1000))),
 "math-14-q05": fmt(round(27 ** (2/3))),
 "math-14-q06": fmt(round(math.log10(2) + math.log10(5))),
 "math-14-q07": fmt(round(math.log(81, 3)) - 1),
 # math-15
 "math-15-q01": fmt(2 + 9 * 3),
 "math-15-q02": fmt(sum(3 + 4*i for i in range(10))),
 "math-15-q03": fmt(81 // 3),
 "math-15-q04": fmt(2 * 2**7),
 "math-15-q05": fmt(1 / (1 - 0.5)),
 "math-15-q06": fmt((50 - 5) // 3 + 1) + "তম",
 # math-16
 "math-16-q01": fmt(2**3),
 "math-16-q02": fmt(2**4 - 1),
 "math-16-q03": fmt(100 - (60 + 50 - 20)),
 "math-16-q04": r"\{3, 4\}",
 "math-16-q05": r"\{1, 2\}",
 "math-16-q06": fmt(25 + 20 - 40),
 # math-17
 "math-17-q01": fmt(math.comb(5, 2)),
 "math-17-q02": fmt(len(set(permutations("BANGLA")))),
 "math-17-q03": fmt(math.perm(6, 2)),
 "math-17-q04": fmt(math.factorial(4)),
 "math-17-q05": fmt(math.comb(10, 2)),
 "math-17-q06": fmt(len(set(permutations("DHAKA")))),
 "math-17-q07": fmt(math.comb(8, 3)),
 # math-18
 "math-18-q01": r"\frac{3}{4}",
 "math-18-q02": r"\frac{1}{2}",
 "math-18-q03": r"\frac{1}{6}" if F(sum(1 for a in range(1,7) for b in range(1,7) if a+b == 7), 36) == F(1,6) else "X",
 "math-18-q04": r"\frac{1}{13}",
 "math-18-q05": r"\frac{2}{5}",
 "math-18-q06": B("0.7").replace("0", "০"),
 # math-19
 "math-19-q01": fmt(90 - 35) + "°",
 "math-19-q02": fmt(180 - 120) + "°",
 "math-19-q03": fmt(int((9 + 16) ** .5)),
 "math-19-q04": fmt(110 - 40) + "°",
 "math-19-q05": "৩, ৪, ৫",
 "math-19-q06": r"\frac{2\pi}{11}" if F(360, 11) / 180 == F(2, 11) else "X",
 "math-19-q07": r"9\sqrt{3}",
 # math-20
 "math-20-q01": fmt((6 - 2) * 180) + "°",
 "math-20-q02": fmt(360 // 8) + "°",
 "math-20-q03": fmt(10 * 7 // 2),
 "math-20-q04": "৯০°",
 "math-20-q05": fmt(360 // (180 - 140)),
 "math-20-q06": fmt(100 // 2) + "°",
 # math-21
 "math-21-q01": fmt(22 * 7 * 7 // 7),
 "math-21-q02": fmt(8 * 8),
 "math-21-q03": fmt(int((144 + 25) ** .5)),
 "math-21-q04": fmt(4 ** 3),
 "math-21-q05": fmt(round(44 / (2 * 22 / 7))),
 "math-21-q06": fmt(4) + " গুণ",
 "math-21-q07": fmt(22 * 49 * 10 // 7),
 # math-22
 "math-22-q01": r"\frac{1}{2}" if abs(math.sin(math.radians(30)) - .5) < 1e-9 else "X",
 "math-22-q02": "১" if abs(math.tan(math.radians(45)) - 1) < 1e-9 else "X",
 "math-22-q03": "১",
 "math-22-q04": r"\frac{4}{5}" if abs((1 - .36) ** .5 - .8) < 1e-9 else "X",
 "math-22-q05": fmt(round(4 / math.cos(math.radians(60)))),
 "math-22-q06": fmt(round(20 * math.tan(math.radians(45)))),
 "math-22-q07": fmt(round(math.degrees(math.pi / 3))) + "°",
 # math-23
 "math-23-q01": fmt(sum([5, 7, 9, 11, 13]) / 5),
 "math-23-q02": fmt(sorted([3, 8, 5, 12, 7])[2]),
 "math-23-q03": fmt((4 + 6) / 2),
 "math-23-q04": fmt(max(set(l := [4, 6, 4, 7, 4, 9]), key=l.count)),
 "math-23-q05": fmt(30 - 7),
 "math-23-q06": fmt(5 * 12 - 4 * 10),
}

bad, seen = [], set()
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "content", "math", "*.json"))):
    for q in json.load(open(f, encoding="utf-8"))["questions"]:
        seen.add(q["id"])
        exp = E.get(q["id"])
        got = q["options"][q["answer"]]
        if exp is None:
            bad.append(f"{q['id']}: no check written")
        elif exp == "X" or exp not in got:
            bad.append(f"{q['id']}: expected '{exp}' in correct option, got '{got}'")
        else:
            # ভুল অপশনে যেন একই মান না থাকে (যেমন ৭ ও ৭.০)
            others = [o for i, o in enumerate(q["options"]) if i != q["answer"]]
            if any(o.strip() == got.strip() for o in others):
                bad.append(f"{q['id']}: duplicate correct value in options")
missing = set(E) - seen
print("checked", len(seen), "questions")
print("\n".join(bad) if bad else "ALL MATH ANSWERS VERIFIED")
if missing:
    print("checks with no question:", sorted(missing))

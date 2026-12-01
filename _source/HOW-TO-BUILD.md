# উৎস ফাইল ও বিল্ড

- `src_md/*.md`: বিস্তারিত টপিক (=== TOPIC / --- STUDY / --- Q); বাক্সের নিয়ম `../PROGRESS.md`-এ
- `src/*.txt`: পুরোনো লাইনভিত্তিক সংক্ষিপ্ত টপিক (T|N|Q লাইন)
- `site_static/index.html`: বইয়ের নকশা

প্রথমবার: `pip install markdown-it-py`

তারপর এই ফোল্ডারে:

```
python3 build.py        # JSON, নোট ও বইয়ের books.js তৈরি (মূল ফোল্ডারের index.html এটা পড়ে)
python3 check_math.py   # গণিতের প্রতিটি উত্তর হিসাব করে মেলানো
python3 package.py      # README ও bcs-book-vN.zip তৈরি
```

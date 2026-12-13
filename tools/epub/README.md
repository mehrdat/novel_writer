# ساختِ EPUB · Build the EPUB

```bash
cd ~/Documents/Novel/Studio
bash tools/epub/build-epub.sh
```

خروجی: `stories/babylon-539/04-manuscript/epub/hefdah-rooz-YYYYMMDD.epub`

- فقط فصل‌های نهایی (`ch01.md` … ) را برمی‌دارد؛ نه draft، notes، sources.
- تا فصل ۶ فقط: `bash tools/epub/build-epub.sh babylon-539 6`
- فونت وزیرمتن (با رقم فارسی) داخل کتاب جاسازی می‌شود (مجوز OFL در `fonts/`).
- ظاهر کتاب: `book.css` · عنوان و نام: `metadata.yaml`
- نیاز: فقط pandoc (۳ یا بالاتر).

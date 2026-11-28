# cnnturk-mcp 🇹🇷

mcp-name: io.github.mohammad-abbasi-sh/cnnturk-mcp

سرور MCP غیررسمی و **فقط‌خواندنی** برای **سی‌ان‌ان ترک** (www.cnnturk.com) — یکی از بزرگ‌ترین پورتال‌های خبری تلویزیونی ترکیه (۱۵٫۹ میلیون بازدید در ماه، رتبهٔ ۶۸ ترکیه، SEMrush اکتبر ۲۰۲۶): **تازه‌ترین خبرهای فوری** (از `/son-dakika-haberleri/`)، **تیترهای صفحهٔ اصلی**، **تیترهای هر بخش**، **متن کامل خبرها**، **جست‌وجوی کلیدواژه** و **فهرست بخش‌ها**.

> بخشی از پروژهٔ «کارخانهٔ MCP ترکیه». وابسته به سی‌ان‌ان ترک نیست. داده‌ها از صفحه‌های عمومی خود سایت گرفته می‌شود — بدون ورود، بدون کلید API، فقط‌خواندنی.

## برای عامل‌های هوش مصنوعی

- **تازه‌ترین خبرها**: `cnnturk_latest_news` تازه‌ترین خبرها را از `/son-dakika-haberleri/` برمی‌گرداند (۸۱ مورد، تیتر، زمان انتشار، بخش، نشانی)، از تازه‌ترین به قدیمی‌ترین. پارامتر اختیاری `category` — `"turkiye"`، `"dunya"`، `"ekonomi"`، `"spor"`، `"magazin"`، `"otomobil"` — خبرها را به آن دسته محدود می‌کند.
- **تیترها**: `cnnturk_headlines` تیترهای برتر صفحهٔ اصلی را همین حالا برمی‌گرداند (تیتر، نشانی، خلاصه در صورت وجود، بخش).
- **خبرهای بخش**: `cnnturk_section_news` یک بخش می‌گیرد — `"turkiye"` (پیش‌فرض)، `"dunya"`، `"ekonomi"`، `"spor"`، `"teknoloji"`، `"magazin"`، `"kultur-sanat"`، `"otomobil"`، `"seyahat"`، `"yasam"`، `"saglik"`، `"astroloji"`، `"yesildoga"` — و برای هر بخش حدود ۵۰ تیتر برمی‌گرداند (تیتر، نشانی، خلاصه).
- **متن خبر**: `cnnturk_get_article` نشانی کامل یک خبر cnnturk.com — یا فقط شناسهٔ ۷ رقمی خبر (مثلاً `"3499097"`؛ سایت آن را به نشانی کامل هدایت می‌کند) — را می‌گیرد و تیتر، نویسنده، تاریخ انتشار/به‌روزرسانی، توضیح، تصویر، تعداد کلمات و متن کامل را برمی‌گرداند (از بلوک NewsArticle JSON-LD صفحه).
- **جست‌وجو**: `cnnturk_search_news` تیترهای فید فوری امروز (۸۱ تیتر) و ۵ فهرست اصلی بخش‌ها (turkiye, ekonomi, dunya, spor, teknoloji) را با کلیدواژه می‌گردد — `"emekli"`، `"deprem"`، `"dolar"` — با حساسیت به ترکی (I نقطه‌دار/بی‌نقطه درست مدیریت می‌شود؛ `"İSTANBUL"` با `"İstanbul"` هم‌خوانی دارد).
- **بخش‌ها**: `cnnturk_list_sections` بخش‌های قابل‌استفاده با `cnnturk_section_news` را با نام ترکی برمی‌گرداند.
- هر پاسخ `fetched_at` (UTC) و `source: cnnturk.com` دارد.

## نصب

```bash
uvx cnnturk-mcp
```

یا به تنظیمات کلاینت MCP خود اضافه کنید (مثلاً Claude Desktop):

```json
{
  "mcpServers": {
    "cnnturk": {
      "command": "uvx",
      "args": ["cnnturk-mcp"]
    }
  }
}
```

## ابزارها

| ابزار | چه می‌کند |
| --- | --- |
| `cnnturk_latest_news` | تازه‌ترین خبرهای فوری از `/son-dakika-haberleri/`، از تازه‌ترین به قدیمی‌ترین (دستهٔ اختیاری) |
| `cnnturk_headlines` | تیترهای برتر صفحهٔ اصلی همین حالا |
| `cnnturk_section_news` | تیترهای یک بخش |
| `cnnturk_get_article` | متن کامل یک خبر (نشانی کامل یا فقط شناسهٔ ۷ رقمی) |
| `cnnturk_search_news` | جست‌وجوی کلیدواژه در فید فوری امروز + ۵ بخش اصلی |
| `cnnturk_list_sections` | بخش‌های خبری قابل‌استفاده با `cnnturk_section_news` |
| `cnnturk_health` | آیا cnnturk.com همین حالا در دسترس است؟ |

## نمونه

تازه‌ترین خبرها، ۲۸ نوامبر ۲۰۲۶:

```json
{ "count": 2,
  "articles": [
    { "published_at": "2026-11-28 12:16", "section": "ekonomi",
      "title": "TCMB, Fintlix'in faaliyet iznini iptal etti",
      "url": "https://www.cnnturk.com/ekonomi/tcmb-fintlixin-faaliyet-iznini-iptal-etti-3499097" },
    { "published_at": "2026-11-28 12:11", "section": "dunya",
      "title": "Ay yüzeyinin altında devasa yeraltı tünelleri tespit edildi",
      "url": "https://www.cnnturk.com/dunya/ay-yuzeyinin-altinda-devasa-yeralti-tunelleri-tespit-edildi-3499095" } ] }
```

یک خبر، ۲۸ نوامبر ۲۰۲۶:

```json
{ "title": "TCMB, Fintlix'in faaliyet iznini iptal etti",
  "author": "AA",
  "date_published": "2026-11-28T12:16:35+03:00",
  "section": "Ekonomi", "word_count": 72,
  "body": "TCMB'nin yayımladığı karara göre, Fintlix Elektronik Para ve Ödeme Hizmetleri AŞ'ye 17 Ekim 2024 tarihli ve 11727/21326 sayılı kararla verilen elektronik para kuruluşu olarak faaliyet izni iptal edildi. …" }
```

## نکته‌ها

- **نقشهٔ سایت Google News وجود ندارد** (sitemap.xml و sitemap-news.xml و sitemap_news.xml و google-news.xml همه ۴۰۴ می‌دهند و در robots.txt هم فهرست نشده‌اند) — تازه‌ترین خبرها به‌جای آن از فید فوری `/son-dakika-haberleri/` می‌آیند.
- جست‌وجو **پویش فید فوری امروز (۸۱ تیتر) + ۵ فهرست اصلی بخش‌ها** است، نه جست‌وجوی کامل بایگانی: جست‌وجوی خود سایت (`/arama/`) در robots.txt ممنوع است و نتیجه‌ای برنمی‌گرداند، پس API جست‌وجویی برای فراخوانی نیست.
- صفحه‌های بخش **صفحه‌بندی ندارند** («Daha Fazla» سمت کاربر است) — هر کدام حدود ۵۰ مورد دارند، پس `cnnturk_section_news` فقط صفحهٔ جاری را می‌بیند.
- `/turkiye-haberleri/` ۴۰۴ است — بخش ترکیه در `/turkiye/` است؛ `/ekonomi/` و `/spor/` و `/dunya/` به فهرست‌های `-haberleri/` خود هدایت می‌شوند.
- نشانی‌های ناشناختهٔ خبر **۴۰۴ نمی‌دهند** — سایت آن‌ها را به یک صفحهٔ جایگزین نامرتبط هدایت می‌کند. `cnnturk_get_article` این هدایت را تشخیص می‌دهد (نشانی نهایی شناسهٔ خبر درخواستی را ندارد) و به‌جای برگرداندن خبر اشتباه، «خبر پیدا نشد» گزارش می‌دهد.
- تیترهای فهرست **تیترهای نمایشی** سایت‌اند و ممکن است کمی با تیتر خبر فرق کنند (مثلاً صفحهٔ اصلی «Ay'da devasa yeraltı tünelleri tespit edildi» نشان می‌دهد در حالی که تیتر خبر «Ay yüzeyinin altında devasa yeraltı tünelleri tespit edildi» است)؛ `cnnturk_get_article` تیتر واقعی را برمی‌گرداند.
- فیلد `wordCount` سایت به تعداد واقعی کلمات نزدیک است ولی دقیق نیست (در سه نمونه ۷۳ در برابر ۷۲، ۴۳۰ در برابر ۴۱۰، ۱۴۳ در برابر ۱۴۱) — `word_count` برگردانده‌شده در اینجا از متن محاسبه می‌شود.
- صفحه‌های خبر **ویدیو** (`/video/...`) و **گالری** (`/<بخش>/galeri/...`) همان متن کامل NewsArticle خبرهای متنی را دارند، پس در فهرست‌ها هستند (برخلاف صفحه‌های ویدیوی هابرترک که متنی ندارند).
- صفحهٔ زلزله (`/son-dakika-depremler/`) فقط یک iframe به ویجت شخص ثالث است — دادهٔ زلزله در سمت سرور نیست، پس در نسخهٔ ۱ ابزار زلزله وجود ندارد.
- متن خبرها از بلوک NewsArticle JSON-LD صفحه (`articleBody`، یک بلوک متن ساده) گرفته می‌شود؛ اگر صفحه JSON-LD نداشته باشد، پاراگراف‌های HTML به‌عنوان جایگزین استفاده می‌شوند.
- انتقال با جعل هویت TLS کروم انجام می‌شود؛ درخواست‌ها با فاصلهٔ حدود ۰٫۸ ثانیه فرستاده می‌شوند.

## توسعه

```bash
python -m venv .venv && .venv/bin/pip install -e . pytest
.venv/bin/python -m pytest tests/test_news.py -v    # آفلاین، با نمونه‌های ضبط‌شده
.venv/bin/python -m pytest tests/test_live.py -v    # زنده، در برابر www.cnnturk.com
.venv/bin/python tests/smoke_live.py                # بررسی روزانهٔ CI
```

## مجوز

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/) — برای استفادهٔ شخصی و غیرتجاری رایگان است؛ استفادهٔ تجاری به مجوز جداگانه نیاز دارد.

Built by [Mohammad Abbasi](https://github.com/mohammad-abbasi-sh) — [Almanibama](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)

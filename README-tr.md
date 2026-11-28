# cnnturk-mcp 🇹🇷

mcp-name: io.github.mohammad-abbasi-sh/cnnturk-mcp

**CNN Türk** (www.cnnturk.com) için resmi olmayan, **salt okunur** MCP sunucusu — Türkiye'nin en büyük TV haber portallarından biri (ayda 15,9 milyon ziyaret, TR #68, SEMrush Eki 2026): **son dakika haberleri** (`/son-dakika-haberleri/`), **ana sayfa manşetleri**, **bölüm manşetleri**, **haberlerin tam metni**, **anahtar kelime araması** ve **bölüm listesi**.

> "Turkey MCP factory" projesinin bir parçasıdır. CNN Türk ile bağlantısı yoktur. Veriler CNN Türk'ün herkese açık sayfalarından alınır — giriş gerekmez, API anahtarı gerekmez, salt okunur.

## Yapay zekâ ajanları için

- **Son haberler**: `cnnturk_latest_news`, `/son-dakika-haberleri/` akışındaki en yeni haberleri döndürür (81 öğe, başlık, yayın saati, bölüm, URL), en yeniden en eskiye. İsteğe bağlı `category` — `"turkiye"`, `"dunya"`, `"ekonomi"`, `"spor"`, `"magazin"`, `"otomobil"` — o kategorinin alt akışına daraltır.
- **Manşetler**: `cnnturk_headlines`, ana sayfadaki öne çıkan haberleri döndürür (başlık, URL, listede varsa özet, bölüm).
- **Bölüm haberleri**: `cnnturk_section_news` bir bölüm alır — `"turkiye"` (varsayılan), `"dunya"`, `"ekonomi"`, `"spor"`, `"teknoloji"`, `"magazin"`, `"kultur-sanat"`, `"otomobil"`, `"seyahat"`, `"yasam"`, `"saglik"`, `"astroloji"`, `"yesildoga"` — ve bölüm başına ~50 manşet döndürür (başlık, URL, özet).
- **Haber metni**: `cnnturk_get_article` tam bir cnnturk.com URL'si — ya da yalnızca 7 haneli haber kimliği (ör. `"3499097"`, site onu tam URL'ye yönlendirir) — alır ve başlık, yazar, yayın/güncelleme tarihleri, açıklama, görsel, kelime sayısı ve tam metni döndürür (sayfadaki NewsArticle JSON-LD bloğundan).
- **Arama**: `cnnturk_search_news`, son dakika akışındaki (81 başlık) ve 5 ana bölüm listesindeki (turkiye, ekonomi, dunya, spor, teknoloji) başlıkları anahtar kelimeyle tarar — `"emekli"`, `"deprem"`, `"dolar"` — Türkçe duyarlıdır (noktalı/noktasız I ayırt edilir, `"İSTANBUL"` `"İstanbul"` ile eşleşir).
- **Bölümler**: `cnnturk_list_sections`, `cnnturk_section_news` ile kullanılabilen bölümleri Türkçe adlarıyla döndürür.
- Her yanıt `fetched_at` (UTC) ve `source: cnnturk.com` taşır.

## Kurulum

```bash
uvx cnnturk-mcp
```

Ya da MCP istemcinizin ayarlarına ekleyin (ör. Claude Desktop):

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

## Araçlar

| Araç | Ne yapar |
| --- | --- |
| `cnnturk_latest_news` | `/son-dakika-haberleri/` akışından son dakika haberleri, en yeniden en eskiye (isteğe bağlı kategori) |
| `cnnturk_headlines` | Ana sayfadaki öne çıkan haberler |
| `cnnturk_section_news` | Bir bölümdeki manşetler |
| `cnnturk_get_article` | Bir haberin tam metni (tam URL veya yalnızca 7 haneli kimlik) |
| `cnnturk_search_news` | Bugünün son dakika akışı + 5 ana bölümde anahtar kelime araması |
| `cnnturk_list_sections` | `cnnturk_section_news` ile kullanılabilen haber bölümleri |
| `cnnturk_health` | cnnturk.com şu anda erişilebilir mi? |

## Örnek

Son haberler, 28 Kasım 2026:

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

Bir haber, 28 Kasım 2026:

```json
{ "title": "TCMB, Fintlix'in faaliyet iznini iptal etti",
  "author": "AA",
  "date_published": "2026-11-28T12:16:35+03:00",
  "section": "Ekonomi", "word_count": 72,
  "body": "TCMB'nin yayımladığı karara göre, Fintlix Elektronik Para ve Ödeme Hizmetleri AŞ'ye 17 Ekim 2024 tarihli ve 11727/21326 sayılı kararla verilen elektronik para kuruluşu olarak faaliyet izni iptal edildi. …" }
```

## Dikkat edilecekler

- **Google Haberler site haritası yoktur** (sitemap.xml, sitemap-news.xml, sitemap_news.xml, google-news.xml hepsi 404; robots.txt'de de listelenmez) — son haberler bunun yerine `/son-dakika-haberleri/` son dakika akışından alınır.
- Arama, **bugünün son dakika akışının (81 başlık) + 5 ana bölüm listesinin taranmasıdır**, tam arşiv araması değildir: sitenin kendi araması (`/arama/`) robots.txt'de yasaklıdır ve sonuç döndürmez, bu yüzden çağrılacak bir arama API'si yoktur.
- Bölüm sayfalarında **sayfalama yoktur** ("Daha Fazla" istemci tarafındadır) — her biri ~50 öğe taşır, bu yüzden `cnnturk_section_news` yalnızca güncel sayfayı görür.
- `/turkiye-haberleri/` 404'tür — Türkiye bölümü `/turkiye/` adresindedir; `/ekonomi/`, `/spor/`, `/dunya/` kendi `-haberleri/` listelerine yönlendirilir.
- Bilinmeyen haber adresleri **404 vermez** — site onları ilgisiz bir yedek sayfaya yönlendirir. `cnnturk_get_article` bu yönlendirmeyi yakalar (son URL istenen haber kimliğini taşımıyorsa) ve yanlış haberi döndürmek yerine "haber bulunamadı" bildirir.
- Liste başlıkları sitenin **görünüm başlıklarıdır** ve haber başlığından biraz farklı olabilir (ör. ana sayfa "Ay'da devasa yeraltı tünelleri tespit edildi" gösterirken haber başlığı "Ay yüzeyinin altında devasa yeraltı tünelleri tespit edildi"dir); `cnnturk_get_article` gerçek başlığı döndürür.
- Sitenin `wordCount` alanı gerçek kelime sayısına yakındır ama tam değildir (üç örnekte 73'e karşı 72, 430'a karşı 410, 143'e karşı 141) — burada döndürülen `word_count` metinden hesaplanır.
- **Video** (`/video/...`) ve **galeri** (`/<bölüm>/galeri/...`) haber sayfaları, metin haberlerle aynı tam NewsArticle gövdesini taşır, bu yüzden listelere dahildir (metni olmayan Habertürk video sayfalarının aksine).
- Deprem sayfası (`/son-dakika-depremler/`) yalnızca üçüncü taraf bir pencere öğesine (iframe) sahiptir — sunucu tarafında deprem verisi yoktur, bu yüzden v1'de deprem aracı yoktur.
- Haber gövdeleri sayfadaki NewsArticle JSON-LD bloğundan (`articleBody`, tek bir düz metin bloğu) alınır; JSON-LD yoksa yedek olarak HTML paragrafları kullanılır.
- Aktarım Chrome TLS kimlik bürünmesi kullanır; istekler ~0,8 sn arayla gönderilir.

## Geliştirme

```bash
python -m venv .venv && .venv/bin/pip install -e . pytest
.venv/bin/python -m pytest tests/test_news.py -v    # çevrimdışı, kayıtlı örnekler
.venv/bin/python -m pytest tests/test_live.py -v    # canlı, www.cnnturk.com'a karşı
.venv/bin/python tests/smoke_live.py                # günlük CI denetimi
```

## Lisans

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/) — kişisel ve ticari olmayan kullanım için ücretsizdir; ticari kullanım için ayrı bir lisans gerekir.

Built by [Mohammad Abbasi](https://github.com/mohammad-abbasi-sh) — [Almanibama](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)

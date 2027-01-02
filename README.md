# موقع منظمة تاماينوت – فرع تمنار احاحان

موقع Jekyll يُبنى وينشر مجانا على GitHub Pages بالنطاق `tamaynut-ihahan.org`.

## إضافة نشاط جديد
1. ارفع الصور إلى `assets/img/` ثم ولّد نسخها الخفيفة (WebP) التي تعرضها الصفحات:
   `pip install pillow && python3 tools/make_images.py`
2. أنشئ ملفا في `_activities/` باسم مثل `2026-10-12-slug.md` (يصبح الرابط `/activities/2026-10-12-slug/`).
3. انسخ رأس ملف نشاط موجود وعدّل الحقول: `title`، `date`، `place`، `description`، `image`، `gallery`، `og_image`… النص العربي تحت الرأس، والنص بتيفيناغ في الحقل `tz`.

## إضافة خبر
نفس الطريقة في `_news/`. لخبر بدون يوم محدد استعمل `date_precision: month`.

## إضافة حلقة من ⵜⵉⴼⴰⵡⵜ أو راديو تاماينوت
الحلقات في `_data/tifawt.yml` (الشرح في رأس الملف)، وصفحتها `/tifawt/`. الموقع لا يحمل صوتاً ولا فيديو: كل بطاقة تفتح حلقتها في يوتيوب.

## صور المشاركة (واتساب / فيسبوك)
كل صفحة تستعمل الصورة المحددة في `og_image` (1200×630). لتوليد صور الأنشطة والأخبار الجديدة تلقائيا:

```sh
NODE_PATH=$(npm root -g) python3 tools/og/make_og.py   # يحتاج PyYAML و playwright
```

إن لم تولَّد الصورة، تستعمل الصفحة صورة الموقع العامة `assets/og/default.jpg` إذا حُذف الحقل `og_image`.

## المعاينة محليا
```sh
bundle install
bundle exec jekyll serve
```

`sitemap.xml` و`robots.txt` وصفحة `404.html` تُولَّد تلقائيا.

## السرعة
- الأنماط (`_includes/css/`) تُدمج مضغوطة داخل `<head>` فلا تؤخر أول عرض للصفحة.
- الصفحات تعرض نسخ WebP مصغرة (`assets/img/sm` و`assets/img/xs`)، والصور الأصلية تُستعمل للتكبير فقط.

## الأمان
- الخطوط مستضافة داخل الموقع (`assets/fonts`)، فلا يطلب الموقع أي ملف من خارج النطاق.
- سياسة أمان المحتوى (CSP) في `_includes/head.html` تمنع أي سكربت غير صادر عن الموقع. لذلك لا تستعمل `style="…"` ولا `<script>` داخل الصفحات: أضف الأنماط إلى `_includes/css/main.css` والسكربت إلى `assets/js/main.js`.

## الفحص والخلاصة
- **فحص آلي** (`.github/workflows/check.yml`): على كل طلب دمج يُبنى الموقع ثم يُشغَّل `tools/check_site.py` ليكشف الروابط والصور المكسورة وسلامة `feed.xml` و`sitemap.xml`. محلياً: `bundle exec jekyll build && python3 tools/check_site.py`.
- **خلاصة Atom** على `/feed.xml` (آخر 30 نشاطاً وخبراً)، وتُولَّد وحدها من `_activities` و`_news`.
- **`lastmod` في `sitemap.xml`**: للمقالات تاريخها، ولصفحات القوائم تاريخ أحدث عنصر. لأي صفحة أخرى أضف `last_modified_at: 2026-12-12` في رأسها عند تعديلها، وإلا لا يظهر لها `lastmod`.
- **الطباعة**: أنماط `@media print` في `_includes/css/tail.css` (بلا رأس ولا أزرار، والنصان العربي والأمازيغي معاً).

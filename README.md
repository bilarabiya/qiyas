<div align="center" dir="rtl">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/header-dark.png">
  <img alt="قياس" width="420" src="images/header-light.png">
</picture>

### ملفات وورد العربية بحجمها على لينكس

<p align="center" dir="rtl">
<a href="https://github.com/bilarabiya/qiyas/releases/latest"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/qiyas/version-dark.svg"><img alt="الإصدار" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/qiyas/version-light.svg"></picture></a>
<a href="https://github.com/bilarabiya/qiyas/actions/workflows/test.yml"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/qiyas/tests-dark.svg"><img alt="الاختبارات" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/qiyas/tests-light.svg"></picture></a>
<a href="https://github.com/bilarabiya/qiyas/blob/main/OFL.txt"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/qiyas/license-dark.svg"><img alt="الرخصة" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/qiyas/license-light.svg"></picture></a>
<a href="https://bilarabiya.github.io/projects/qiyas/"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/qiyas/page-dark.svg"><img alt="الشرح في الموقع" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/qiyas/page-light.svg"></picture></a>
</p>

</div>

<div dir="rtl">

أكثر ملفات وورد العربية مكتوبة بخطوط لا توجد إلا مع ويندوز وأوفيس. تفتح الملف على لينكس فيضع البرنامج مكانها خطّا آخر، أعرض منها أو أضيق، فتزيد الصفحات وتنكسر السطور والجداول. قياسٌ خطوط حرة تأخذ من السطر المكان الذي تأخذه تلك الخطوط، فيعود الملف قريبا مما كتبه صاحبه.

</div>

<div dir="rtl">

## الفرق

الملف نفسه في لايبر أوفيس، على نظام فيه خطوط لينكس المعتادة. قبل:

</div>

<p align="center"><img alt="تقرير عربي في لايبر أوفيس بخط بديل عريض" src="images/libreoffice-before.png"></p>

<div dir="rtl">

بعد:

</div>

<p align="center"><img alt="التقرير نفسه بخطوط قياس" src="images/libreoffice-after.png"></p>

<div dir="rtl">

وفي أونلي أوفيس، قبل:

</div>

<p align="center"><img alt="التقرير في أونلي أوفيس بثلاثة خطوط بديلة لا تتناسب" src="images/onlyoffice-before.png"></p>

<div dir="rtl">

بعد:

</div>

<p align="center"><img alt="التقرير في أونلي أوفيس بخطوط قياس" src="images/onlyoffice-after.png"></p>

<div dir="rtl">

## الخطوط

1. **قياس نسخ** مكان Traditional Arabic.
2. **قياس مبسّط** مكان Simplified Arabic. ويرسم أيضا الحروف العربية في Times New Roman و Arial، لأن حروفها هناك بالعرض نفسه.
3. **قياس جريدة** مكان Sakkal Majalla.

لكل منها عادي وعريض ومائل وعريض مائل. ولا تختار شيئا بنفسك: يبقى اسم الخط في الملف كما كتبه صاحبه، ويظهر بخط قياس.

## التصميم

أكثر الخطوط تبدأ بسؤال: كيف يجب أن تبدو الحروف؟ وقياسٌ بدأ بسؤال آخر: كم يجب أن تأخذ من المكان؟ وهذه قواعده:

1. **حجم واحد لكل الحروف.** نصغّر الخط كله بنسبة واحدة حتى يأخذ النص المعتاد طوله في وورد. جربنا أولا أن نعطي كل حرف عرضه بالضبط، فوافقت الأرقام وفسد الشكل، فتركناه.
2. **للسطر ارتفاعه في وورد**، لأن فرقا صغيرا في السطر يصير صفحة في ملف طويل.
3. **المسافة بين الكلمات** هي مسافة الخط الأصلي.
4. **الأرقام ٠ إلى ٩ متقاربة**، والنقطة بين رقمين مستديرة دائما.
5. **المائل** يميل بمقدار الثلث كما يفعل وورد، وتنتقل الحركات معه.
6. **لا علامة ناقصة** مما وجدناه في الملفات التي جمعناها.

ولماذا اخترنا الأميري لخطين ونوتو للثالث، والمقاسات كلها، ورسم كل قاعدة، ومكان تجرب فيه الخطوط: في [صفحة التصميم](https://bilarabiya.github.io/projects/qiyas/design/).

## ماذا قسنا

جمعنا 131 ملف وورد عربيا حقيقيا من مواقع عامة، وقارنا عدد صفحاتها بما سجّله وورد نفسه في 101 ملف منها، وهي 1244 صفحة:

1. في لايبر أوفيس كان الفرق 113 صفحة، وصار 56. والملفات التي توافق وورد تماما كانت 50، وصارت 66.
2. في AbiWord، على 92 ملفا من أقصرها، كان الفرق 217 صفحة من 579، وصار 54.

بنينا الخطوط ونحن ننظر إلى هذه الملفات، فقد تختلف النتيجة قليلا في غيرها.

## التثبيت

نزّل الملف من صفحة [الإصدارات](https://github.com/bilarabiya/qiyas/releases/latest) وفُكّه، ثم شغّل في مجلده:

</div>

```sh
python3 install.py
```

<div dir="rtl">

لا يحتاج إلى كلمة سر المدير. ثم أغلق برنامج المكتب وافتحه من جديد. ولتزيل كل شيء: `python3 install.py undo`.

يكتب المثبّت على جهازك اسم الخط الأصلي اسما ثانيا داخل نسختك من الخط، لأن أونلي أوفيس لا يعرف البديل إلا به.

## أين جربناه

لايبر أوفيس 26.8 وأونلي أوفيس 10 و AbiWord 3 و Calligra 26.12، وفيرفكس وكروميوم. والتثبيت على دبيان 13 وأوبنتو 24.04 وفيدورا وآرتش.

## حدود معروفة

1. تأخذ مكان الخط الأصلي ولا تشبهه تماما. وأبعدها شبها قياس جريدة، فحروفه حروف النسخ وليست حروف Sakkal Majalla.
2. المائل حروف تميل، لا رسم خاص. وهكذا يفعل وورد، فليس لهذه الخطوط الثلاثة مائل عنده.
3. ما زالت صفحة أو صفحتان تزيدان في بعض الملفات الطويلة.
4. يحسب Calligra ارتفاع السطر بطريقته، فيصلح شكل الخط فيه ولا يصلح عدد الصفحات.
5. الأرقام ٠ إلى ٩ ليست بعرض واحد في قياس نسخ وقياس جريدة، فلا تصطف في الأعمدة.
6. إن كان في إعدادات خطوطك قاعدة تفرض خطّا بعينه على العربية غلبت قاعدتنا، وينبهك المثبّت إلى ذلك.
7. لم نجربه على نسخة فلاتباك من هذه البرامج، ولا على ويندوز وماك.

## ساعدنا

رأيت حرفا غريبا أو فراغا في غير مكانه؟ [أرسل صورته](https://github.com/bilarabiya/qiyas/issues) مع الكلمة. ولا ترسل ملفا فيه ما يخصك أو يخص غيرك.

## للمطورين

</div>

```sh
pip install -r requirements.txt
python3 build.py
python3 -m unittest discover -s tests
```

<div dir="rtl">

المقاسات في `sizes.json`، والخطوط الأصلية في `sources`. وتفحص الاختبارات كل حرفين متجاورين: هل اتصلا أو تباعدا كما رسمهما المصمم، وتفحص الأرقام والعلامات والحركات والمائل. والتصميم بالإنجليزية في `docs/design.md`.

## شكر

الحروف ليست من رسمنا. حروف قياس نسخ وقياس جريدة من [الخط الأميري](https://github.com/aliftype/amiri) لخالد حسني ومن معه، وحروف قياس مبسّط من [نوتو](https://github.com/notofonts/arabic). عملنا هو الحجم والمسافات والأرقام فقط، ولولا أنهم رسموها وجعلوها حرة لما كان هذا المشروع. والشكر لمن صنع لايبر أوفيس وأونلي أوفيس و AbiWord و Calligra.

</div>

<br>

<div align="center" dir="rtl">

جزء من [بالعربية](https://github.com/bilarabiya) · رخصة SIL Open Font License 1.1

</div>

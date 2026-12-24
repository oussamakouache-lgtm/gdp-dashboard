# «صوت» — مولّد التعليق الصوتي العربي لفيديوهات كواش

يحوّل السكريبت العربي إلى صوت طبيعي، مع توقيت كل كلمة للترجمة في الفيديو.

## المحرّكات
| المحرّك | الوصف |
|---|---|
| `chatterbox` (الافتراضي) | Chatterbox Multilingual مفتوح المصدر: إلقاء طبيعي قريب من الإنسان، يعمل محليًا بلا مفتاح. صوت ذكَر مأخوذ من عيّنة `voices/kouache_male_ref.wav` (10–15 ث تكفي؛ ضع تسجيلك أنت عبر `SAWT_REF=...`). نحو 6 ث من المعالجة لكل ثانية صوت على المعالج. |
| `azure` / `azure-rest` | Microsoft Azure: تحكّم دقيق بـ SSML، لكنه أكثر آلية. |
| `edge` | معاينة مجانية بأصوات مايكروسوفت. |

### تثبيت Chatterbox (مرة واحدة)
```bash
python3 -m venv ~/cbx && . ~/cbx/bin/activate
pip install chatterbox-tts "setuptools<81"
export SAWT_PYTHON=~/cbx/bin/python HF_HUB_DISABLE_XET=1
```
يحتاج تنزيل النموذج إلى الوصول لـ huggingface.co و us.aws.cdn.hf.co و cas-server.xethub.hf.co (مسموح في بيئة gdp-dashboard).

## ماذا يفعل
1. **يجهّز النص:** يحوّل الأرقام والدولار والنسب إلى كلمات (مع الجرّ بعد «بـ/في/من...»)،
   وينبّه إلى الكلمات العامية والحروف اللاتينية، ويطبّق قاموس النطق `lexicon.tsv`.
2. **يبني SSML:** وقفات مضبوطة («...» = 0.55 ث، «،» = 0.18 ث، نهاية الجملة = 0.32 ث، `[pause]` = 0.7 ث)،
   مقاطع أبطأ `[slow]…[/slow]` أو أسرع `[fast]…[/fast]`، وسرعة ونبرة عامة.
3. **يولّد الصوت** عبر Azure ويكتب `voice.mp3` و`words.json` (`[[بداية, نهاية, "كلمة"], ...]`) و`voice.ssml`.

## الاستعمال
```bash
export AZURE_SPEECH_REGION=westeurope        # منطقة مورد Azure Speech
python3 tools/sawt/sawt.py script.txt out/ --voice ar-AE-HamdanNeural --rate +5%
python3 tools/sawt/sawt.py script.txt out/ --ssml-only     # تجهيز النص فقط، بلا توليد
python3 tools/sawt/sawt.py script.txt out/ --engine edge   # معاينة مجانية (نفس الأصوات، بلا SSML)
python3 tools/sawt/sawt.py x x --list-voices
```
المفتاح `AZURE_SPEECH_KEY`: في جلسة Claude السحابية يضيفه الوكيل الشبكي تلقائيًا (محفوظ كسرّ شبكي)، فلا تكتبه في أي ملف.

## كتابة السكريبت
- اكتب الأرقام بالحروف عندما يهمّ الإعراب («بأربعين ألفَ دولار»)؛ البرنامج يحوّل الأرقام لكنه لا يعرف كل حالات الإعراب.
- شكّل الكلمات الملتبسة فقط (أواخر الكلمات المهمة، الشدّة).
- `{كلمة|نطقها}`: تظهر «كلمة» في الترجمة ويُنطق «نطقها».
- كل كلمة ينطقها الصوت خطأً: أضفها مرة واحدة إلى `lexicon.tsv` (الكلمة، علامة Tab، نطقها بالتشكيل)، فتُصلَح في كل الحلقات.

## إعداد Azure (مرة واحدة)
1. حساب على portal.azure.com ← «Create a resource» ← **Speech** (خدمة Azure AI Speech).
2. الخطة **Free F0** تكفي: نصف مليون حرف شهريًا مجانًا (الحلقة ≈ 900 حرف).
3. من «Keys and Endpoint» خذ **المنطقة (Location/Region)** و**Key 1**.

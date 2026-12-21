# تقرير فحص الصور — المرحلة الأولى

## نتيجة الفحص الأولي (قبل إضافة الصور الجديدة)

‏تم فحص الملفات الموجودة داخل `src/` بتاريخ ١٠ ديسمبر ٢٠٢٦.

- عُثر على ٣٠ ملف صورة، وجميعها قابلة للقراءة.
- لا توجد ملفات متطابقة تماماً بحسب بصمة `SHA-256`.
- بعد مراجعة الصور بصرياً، ظهر أن ملفين يمثلان نسخاً متدهورة من مصدرين موجودين أيضاً؛ لذلك العدد الظاهر حالياً هو ٢٨ مشهداً مصدرياً مميزاً، وليس ٣٠.
- لا يوجد داخل المستودع سجل روابط أو معلومات منشأ الصور؛ الموجود فقط أنها صور مقدمة محلياً.
- ثُبّت تقسيم المشاهد الحالية إلى ١٨ مجموعة تطوير و١٠ مجموعات اختبار، مع إبقاء نسخ كل مشهد في القسم نفسه.
- تُضاف الصورتان المختلفتان المطلوبتان لاستكمال حد ٣٠ إلى قسم التطوير، ويظل الاختبار محجوزاً.
- اكتملت المرحلة الثانية بتوليد ١٢ نسخة من أربع فئات تدهور وثلاث صور مرجعية نظيفة في التطوير.

## النسخ التي تعود إلى مصدر واحد

‏الملفان التاليان يبدوان نسختين متدهورتين من صورة الوجه نفسها، أحدهما بضوضاء غاوسية والآخر بضوضاء ملح وفلفل:

```text
gausian_noise1.png
salt and paper1.png
```

‏والملفان التاليان يبدوان صورة نظيفة ونسخة متدهورة للمشهد نفسه:

```text
normal_camera_man.webp
salt and paper3.jpg
```

## التصنيف البصري الأولي

‏صور مشاهد منخفضة الإضاءة:

```text
Dark1.png
Dark2.png
```

‏صور مستندات وظلال وإضاءة غير متوازنة:

```text
Uneven_Illumination_Shadow_1.png
Uneven_Illumination_Shadow_2.png
Uneven_Illumination_Shadow_3.png
Uneven_Illumination_Shadow_4.png
```

‏صور ضوضاء غاوسية أو ضوضاء مركبة بحسب المعاينة:

```text
gausian noise blur 3.jpg
gausian_noise1.png
gausian_noise_2.jpg
```

‏صور ضوضاء ملح وفلفل بحسب المعاينة:

```text
salt and paper1.png
salt and paper2.jpg
salt and paper3.jpg
```

‏صور تمويه الحركة:

```text
motion_blur.jpg
motion_blur2.jpg
motion_blur3.jpg
motionBlur4.jpg
```

‏صور منخفضة التباين أو شديدة السطوع بحسب المعاينة:

```text
highGrayScale1.jpg
highGrayScale2.jpg
highGrayScale3.jpg
l_c2.jpg
lc_3.jpg
lowcontrast.jpg
lowcontrast4.jpg
```

‏صور تبدو كصور مرجعية نظيفة محتملة:

```text
normal1.jpg
normal2.jpg
normal3.jpg
normal4.jpg
normal5.jpg
normal7.jpg
normal_camera_man.webp
```

‏هذا تصنيف بصري أولي من محتوى الصور وأسمائها، ولا يثبت منشأ الصورة أو طريقة تدهورها. بعض الملفات قد تخدم أكثر من فئة.

## المطلوب لاستكمال المرحلة في الفحص الأولي (تم استكمال العدد أدناه)

‏المجموعة تحتاج إلى **صورتين مصدريتين مختلفتين على الأقل** لتبلغ الحد الأدنى البالغ ٣٠ صورة مختلفة. يجب أن تكونا مشهدين جديدين، لا نسختين متدهورتين من مشهد موجود. توضع الصور الإضافية داخل `src/` وتضافان إلى قسم التطوير في `data/source_manifest.csv`.

‏التقسيم الحالي حجز ١٠ مجموعات للاختبار و١٨ للتطوير، ولم تتوزع النسخ التابعة للمشهد الواحد بين القسمين. أُبقيت مجموعة الاختبار ثابتة عند متابعة العمل قبل وصول الصورتين الإضافيتين.

‏كما يلزم تسجيل مصدر الصور أو روابطها ومعلومات المنشأ المتوفرة؛ لا توجد هذه المعلومات حالياً في ملفات المشروع.

## نواتج المرحلة الثانية

‏المرجعيات النظيفة الموجودة في التطوير:

```text
src/normal5.jpg
src/normal7.jpg
src/normal_camera_man.webp
```

‏ولّد البرنامج من كل مرجع نسخة واحدة من كل نوع: ضوضاء غاوسية، وضوضاء الملح والفلفل، وإضاءة أفقية غير متوازنة، وتمويه غاوسي. جميع النسخ الناتجة رمادية وتحافظ على أبعاد صورتها الأصلية.

‏أُعيد التوليد للتحقق من ثبات النتائج؛ تطابقت البصمات قبل الإعادة وبعدها، وبقيت ملفات `src/` دون تغيير. تمت مراجعة عينات المخرجات بصرياً.

‏إعدادات التوليد ثابتة ومسجلة مع كل ناتج: بذرة أساسية `20261210`، وانحراف معياري ٢٠ للضوضاء الغاوسية، ونسبة ٥٪ للملح والفلفل، ومعامل إضاءة من ٠٫٦ إلى ١٫٠، ونصف قطر تمويه ٢ بكسل.

‏الملفات الناتجة:

```text
generate_degradations.py
data/source_manifest.csv
data/degradation_manifest.csv
data/degraded/development/
```

‏يمكن إعادة تشغيل التوليد من جذر المشروع بالأمر:

```bash
python generate_degradations.py
```


## Continuation status and corrected paths

The source files are now under `data/source_images/` as in the repository snapshot. Run the prior generation/analysis scripts from the project root using `python -m tools.generate_degradations`, `python -m tools.analyze_images`, and `python -m tools.transform_intensities`. The full-size generation manifest is `outputs/degradation_manifest.csv`; generated pictures are in `outputs/degradations/development/`.

The initial continuation verified all 30 supplied image blobs and preserved their split. The original 28-group count and 18/10 distinct split were the starting point for the update below. The source classification in `data/domain_audit.csv` is visual only; it does not establish authentic acquisition or origins. The controlled experiment runner works on 512-pixel-max reference pairs and separately documents those in `outputs/experiments/development_pairs.csv` and `test_pairs.csv`.

## Dataset completion — 21 December 2026

The student authorized two publicly reusable external document images to fill the shortfall. Both are distinct from each other and the original collection; neither is a project-generated degradation. The 30 original files and their group/split assignments are unchanged. The manifest now has **32 files, 30 distinct source groups, 20 development groups and 10 test groups**. The original test groups are unchanged. All files are readable and have distinct byte hashes; duplicate-source grouping is based on visual review, not byte equality alone.

| Group | File | Origin / license | Classification |
|---|---|---|---|
| G29 | `data/source_images/document_historical_scan.png` | [OCR fileformat samples / 433934212_0017.bin.png](https://github.com/kba/ocr-fileformat-samples/blob/master/samples/image/433934212_0017.bin.png); [repository CC0-1.0](https://github.com/kba/ocr-fileformat-samples/blob/master/LICENSE); digitized page from Mannheim University Library, [source metadata](https://github.com/kba/ocr-fileformat-samples/blob/master/samples/hocr/1.1/433934212_0017.html.yml) | Clean document reference; binarized at source, 1640 × 2856; source bytes preserved. |
| G30 | `data/source_images/document_handwritten_text.png` | [scikit-image text sample](https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.text); original [Corner.png](https://en.wikipedia.org/wiki/File:Corner.png); public domain as documented by scikit-image | Real handwritten text photographed at an angle in uneven lighting, 448 × 172; no clean counterpart. Source PNG from the installed sample data, not modified. |

The original 30 supplied image files still have unrecorded provenance. Their origin, permissions, and whether each was naturally degraded or a downloaded/generated derivative need confirmation from the students; the two new source links do not establish provenance for those originals. The collection covers documents and dim scenes plus general-scene examples. The four clean development references are G21, G22, G23 and G29; G30 is used in the real/unreferenced intensity experiment, not for PSNR or SSIM against a fabricated reference. The original 10-group test set was already evaluated in the prior repository version. The expanded development comparison uses unchanged parameters and no test metrics to select its order; evaluation is repeated on the same fixed groups for reproducibility, not claimed as a new independent blind test.

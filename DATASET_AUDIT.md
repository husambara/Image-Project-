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

## Reverse-image source investigation — 21 December 2026

Each of the 30 originally supplied files was checked individually using reverse-image search and supporting web searches. The files did not contain useful embedded attribution. The links below identify matching online appearances or recognizable underlying images where possible. They are **research findings, not a recovered download history**: a visual match may be a resized, cropped, processed or reposted copy. The exact acquisition URL and permission to redistribute the original supplied files have not been established by this investigation.

Status definitions: **Match** = a matching online appearance was found; **Base** = the underlying test image is identifiable but the exact degraded rendition is unverified; **Candidate** = a possible related image/page, not confirmed; **Unresolved** = no sufficiently reliable matching source was found. The students should confirm the actual acquisition history and image-specific reuse rights. For the two added and documented sources, see G29/G30 in the preceding section.

| Group | Original file | Status | Online reference and evidence |
|---|---|---|---|
| G01 | `Dark1.png` | Match | [Li et al., FDLIE-YOLO (2025), DOI 10.3788/IRLA20240376](https://doi.org/10.3788/IRLA20240376); [paper PDF](https://www.researching.cn/ArticlePdf/m00018/2025/54/1/20240376.pdf). A matching 600 × 400 image was indexed from the paper; underlying dataset and item ID not established. |
| G02 | `Dark2.png` | Unresolved | No reliable matching online reference found. |
| G03 | `gausian noise blur 3.jpg` | Match | [Published noisy/blurred Peppers figure](https://www.researchgate.net/figure/Noisy-blurred-image-with-Gaussian-blur-a-01-and-b-50-SNR22-dB-MSSIM0525-left_fig1_261121449), associated with [Total Variation Regularization Algorithms for Images Corrupted with Different Noise Models: A Review (2013)](https://doi.org/10.1155/2013/217021). Matching size 420 × 420. Underlying Peppers test image: [USC-SIPI miscellaneous database](https://sipi.usc.edu/database/database.php?volume=misc) (4.2.07). |
| G04 | `gausian_noise1.png` | Base | [Julia TestImages image list](https://testimages.juliaimages.org/stable/imagelist/), Fabio grayscale 256 × 256; [Noise.jl additive Gaussian example](https://roflmaostc.github.io/Noise.jl/stable/man/additive_white_gaussian/) uses that same test image. Exact random noise realization unverified. |
| G04 | `salt and paper1.png` | Match | [Noise.jl salt-and-pepper example](https://roflmaostc.github.io/Noise.jl/v0.2/man/salt_pepper/) uses the same Fabio test portrait (256 × 256); [TestImages](https://testimages.juliaimages.org/stable/imagelist/) is the underlying reference. Exact acquisition and random seed unknown. |
| G05 | `gausian_noise_2.jpg` | Base | Mandrill/Baboon, [USC-SIPI miscellaneous database](https://sipi.usc.edu/database/database.php?volume=misc) (4.2.03). [Related noisy-image research example](https://www.researchgate.net/figure/Baboon-image-first-noisy-image-second-image-recovered-by-the-tv-method-third-and_fig5_305829174); the exact supplied noisy rendition is not verified. |
| G06 | `highGrayScale1.jpg` | Unresolved | No reliable matching online reference found. |
| G07 | `highGrayScale2.jpg` | Match | [Shotkit, How to Fix Overexposed Photos](https://shotkit.com/fix-overexposed-photos/); matching photograph indexed at 870 × 580. |
| G08 | `highGrayScale3.jpg` | Match | [IMA, John Divola](https://imaonline.jp/imapedia/john-divola/), matching 1000 × 750 image; photographer John Divola, *Dogs Chasing My Car in the Desert* series. [Additional publication](https://americansuburbx.com/2011/09/john-divola-dogs-chasing-my-car-1995-1998.html). Artwork reuse permission unverified. |
| G09 | `l_c2.jpg` | Match | [Unsplash photo v7zqZiowVHA](https://unsplash.com/photos/black-mountains-under-white-sky-during-daytime-v7zqZiowVHA), black mountains beneath a white sky; matching 3000 × 2000 photograph. |
| G10 | `lc_3.jpg` | Unresolved | No reliable matching online reference found. |
| G11 | `lowcontrast.jpg` | Match | [Y City News, article containing the matching aerial photograph](https://ycitynews.com/26139/news/new-chinese-spy-satellite-showcases-need-for-protected-underground-facilities/). Indexed resized copy (1200 × 800); original photographer and permission unverified. |
| G12 | `lowcontrast4.jpg` | Match | [Pinterest pin 133841420171165313](https://es.pinterest.com/pin/133841420171165313/), white Gothic church in fog; matching 736 × 736 image. Repost only; creator and license unknown. |
| G13 | `motion_blur.jpg` | Candidate | [Instagram post Dgg2YVaJ8pb](https://www.instagram.com/p/Dgg2YVaJ8pb/). Reverse-search candidate only; the exact train/window photograph was not established. |
| G14 | `motion_blur2.jpg` | Match | [Unsplash photo L7bFJYGvC1M](https://unsplash.com/photos/a-black-car-driving-down-a-street-at-night-L7bFJYGvC1M), black car at night; matching 3000 × 2000 image. |
| G15 | `motion_blur3.jpg` | Match | [iStock asset 1262832047](https://www.istockphoto.com/photo/nyc-subway-station-train-in-motion-black-and-white-gm1262832047-369553416), black-and-white NYC subway train in motion. Matching image at another resolution; stock license/authorization must be checked. |
| G16 | `motionBlur4.jpg` | Match | [Phil Penman, A Quiet Moment, Tokyo](https://www.philpenman.com/viewing-room/23-a-quiet-moment-tokyo/), matching photograph indexed at 1200 × 797. Photographer's gallery; permission unverified. |
| G17 | `normal1.jpg` | Match | [Flickr photo 2765598128](https://www.flickr.com/photos/pritt2/2765598128), visually matching puppy photograph in color; supplied grayscale crop/resolution differs. Creator and acquisition uncertain. |
| G18 | `normal2.jpg` | Unresolved | No reliable matching online reference found. |
| G19 | `normal3.jpg` | Unresolved | No reliable matching online reference found. |
| G20 | `normal4.jpg` | Candidate | [Gerald Berghammer, Silverfineart landscape gallery](https://silverfineart.com/gerald-berghammer-black-and-white-photographs/p/landscape-cherry-trees-and-dark-sky-amazing-clouds-field-austria). Related landscape imagery, exact photograph/crop not confirmed. |
| G21 | `normal5.jpg` | Match | [Pixabay image 2495495](https://pixabay.com/photos/cat-black-and-white-cute-mackerel-2495495/), matching black-and-white cat close-up, indexed at 1280 × 931; supplied copy 1920 × 1396. |
| G22 | `normal7.jpg` | Match | [Windy City Parrot, African grey parrot article](https://windycityparrot.com/what-are-the-cons-to-buying-a-mature-african-grey-parrot/), matching cropped photograph; reverse search also indexed a possible Shutterstock listing (asset 767851414). Creator and reuse permission remain unverified. |
| G23 | `normal_camera_man.webp` | Match | [GeeksforGeeks, Forward and Inverse Fourier Transform of an Image in MATLAB](https://www.geeksforgeeks.org/matlab/forward-and-inverse-fourier-transform-of-an-image-in-matlab/), matching 320 × 320 classic Cameraman example. Original photograph's rights and acquisition remain unverified. |
| G23 | `salt and paper3.jpg` | Match | [Abhishek Jain, Salt and Pepper Noise and How to Remove It in Machine Learning](https://medium.com/@abhishekjainindore24/salt-and-pepper-noise-and-how-to-remove-it-in-machine-learning-032d76b138a5), matching 225 × 225 degraded Cameraman example. |
| G24 | `salt and paper2.jpg` | Match | [Published deblurring with salt-and-pepper noise figure](https://www.researchgate.net/figure/Deblurring-in-the-presence-of-salt-and-pepper-noise-Left-Source-image-blurred-with-a_fig3_220660268), associated [research paper](https://www.math.tau.ac.il/~sochen/Articles/BSK_SC-SP_05.pdf); matching 236 × 236 figure. |
| G25 | `Uneven_Illumination_Shadow_1.png` | Unresolved | No reliable matching online reference found. |
| G26 | `Uneven_Illumination_Shadow_2.png` | Unresolved | No reliable matching online reference found. |
| G27 | `Uneven_Illumination_Shadow_3.png` | Unresolved | No reliable matching online reference found. |
| G28 | `Uneven_Illumination_Shadow_4.png` | Unresolved | No reliable matching online reference found. |

**Summary:** 17 files with matching online appearances, 2 with identifiable underlying test images, 2 unconfirmed candidates, and 9 unresolved files (30 original files total). Together with the two newly documented images, 21 of the 32 total files have source references or identifiable underlying sources, excluding the two unconfirmed candidates. This is not a claim that 21 files are licensed for redistribution. Online availability alone does not establish reuse rights; in particular, stock photographs and artists' photographs should not be treated as public-domain assets. Confirm the nine unresolved files and two candidates with the original collector, and obtain or confirm permission for original supplied photographs where required. If permission cannot be established, use properly authorized replacements and record the resulting dataset change and repeat affected experiments.

This investigation changes documentation only. Original source bytes, group assignments, manifest, frozen pipeline, experiment outputs and technical report results are unchanged. The report's provenance limitation remains applicable.

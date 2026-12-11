# شرح تجهيز الداتا

هذا الملف يشرح كيف تم إنشاء الداتا النهائية المستخدمة لتدريب موديل YOLO في مشروع:

**Capsule / Endoscopy Cancer Detection**

الفكرة العملية في المشروع هي كشف `polyp` في صور المنظار، لأن الـ polyp يعتبر مؤشرا مهما للكشف المبكر عن سرطان القولون.

## 1. اختيار نوع الداتا

لم نستخدم كل الصور الموجودة في المشروع القديم، لأن بعضها لا يخدم هدف الكشف عن السرطان مباشرة.

تم التركيز على:

- صور فيها `polyp`.
- صور معها annotations يمكن تحويلها إلى bounding boxes.
- صور مناسبة لتدريب object detection model مثل YOLO.

تم استبعاد:

- `unlabeled-images`: لأنها لا تحتوي labels.
- الصور التشريحية مثل `cecum`, `pylorus`, `z-line`: لأنها landmarks وليست lesion detection.
- فيديوهات أو ملفات لا تدخل مباشرة في تدريب YOLO.
- الصور المكررة حتى لا يتعلم الموديل نفس الصورة أكثر من مرة.

## 2. الداتا المحلية الأولى

الداتا الأولى جاءت من صور segmentation كانت تحتوي:

- صور المنظار.
- masks.
- bounding boxes بصيغة JSON.

تم تحويل هذه الداتا إلى YOLO format باستخدام:

```powershell
C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\split_capsule_cancer_data.py --force
```

الناتج كان:

- Total images: `2000`
- Total boxes: `2142`
- Train: `1400`
- Validation: `400`
- Test: `200`

ثم تم استخدام هذه الداتا كقاعدة أولى.

## 3. إضافة PolypDB

حتى لا تبقى الداتا صغيرة، تم تحميل مصدر خارجي اسمه **PolypDB**.

PolypDB يحتوي صور polyps من أكثر من مركز طبي وأكثر من modality، وهذا يساعد الموديل يتعلم أشكالا وظروف تصوير مختلفة.

روابط PolypDB محفوظة في:

```text
DATASET_SOURCES.md
```

PolypDB لم يكن جاهزا بصيغة YOLO مباشرة، لكنه يحتوي masks. لذلك تم عمل التالي:

1. قراءة كل صورة في PolypDB.
2. قراءة الـ mask المطابق لها.
3. استخراج المنطقة البيضاء في الـ mask.
4. تحويل هذه المنطقة إلى bounding box.
5. كتابة label بصيغة YOLO:

```text
class_id x_center y_center width height
```

وكان `class_id = 0` لأن عندنا class واحد فقط:

```text
0: polyp
```

## 4. حذف التكرار

بعد الدمج ظهر أن هناك صورا مكررة بين الداتا المحلية و PolypDB.

لذلك تم استخدام SHA-256 image hash لمقارنة الصور. إذا كانت الصورة نفسها موجودة مرتين، تم الاحتفاظ بنسخة واحدة فقط.

النتيجة:

- Base samples before duplicate removal: `2000`
- PolypDB samples before duplicate removal: `3934`
- Duplicate images skipped: `1000`

## 5. الداتا الإيجابية المجمعة

تم إنشاء الداتا الإيجابية المجمعة باستخدام:

```powershell
C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\build_combined_cancer_dataset.py --force
```

الناتج قبل إضافة negative images:

- Total images: `4934`
- Total bounding boxes: `5005`
- Training: `3453`
- Validation: `986`
- Testing: `495`

توزيع المصادر بعد حذف التكرار:

- PolypDB: `3934` images
- Base segmented images: `1000` images

## 6. شكل الداتا الإيجابية المجمعة

الداتا الإيجابية المجمعة موجودة هنا:

```text
combined_cancer_detection_dataset
```

وتحتوي:

```text
combined_cancer_detection_dataset/
├── images/
│   ├── train/
│   ├── val/
│   └── test/
├── labels/
│   ├── train/
│   ├── val/
│   └── test/
├── masks/
│   ├── train/
│   ├── val/
│   └── test/
├── data.yaml
├── combined_manifest.csv
└── combined_report.md
```

ملف YOLO المهم هو:

```text
combined_cancer_detection_dataset/data.yaml
```

محتواه يحدد مسارات train و validation و test، واسم الكلاس:

```yaml
names:
  0: polyp
```

## 7. التحقق من الداتا

تم فحص الداتا بعد التنظيف:

- Train images/labels: `3453 / 3453`
- Validation images/labels: `986 / 986`
- Test images/labels: `495 / 495`
- Label files: `4934`
- Label lines / boxes: `5005`
- Bad labels: `0`

هذا يعني أن كل صورة لها label، وكل label مكتوب بصيغة YOLO صحيحة.

## 8. ملاحظة مهمة

تم حذف الداتا الخام والمؤقتة بعد تجهيز الداتا النهائية لتوفير المساحة.

لا تحتاج تشغيل سكربتات تجهيز الداتا مرة ثانية. للتدريب والتقييم النهائي استخدم نسخة الداتا التي تحتوي negative images:

```text
combined_cancer_detection_dataset_with_negatives/data.yaml
```

أما `combined_cancer_detection_dataset/data.yaml` فهي نسخة positive-only قبل إضافة الصور السليمة.

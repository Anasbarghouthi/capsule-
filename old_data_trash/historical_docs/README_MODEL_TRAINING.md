# شرح تدريب موديل YOLO

هذا الملف يشرح كيف يتم تدريب موديل YOLO على الداتا النهائية التي تحتوي صور polyps وصور سليمة/negative:

```text
combined_cancer_detection_dataset_with_negatives/data.yaml
```

الموديل هدفه كشف `polyp` في صور المنظار، كخطوة مرتبطة بالكشف المبكر عن سرطان القولون.

## 1. الملفات المهمة

ملف التدريب:

```text
train_yolo_model.py
```

ملف الداتا:

```text
combined_cancer_detection_dataset_with_negatives/data.yaml
```

ملف شرح الداتا:

```text
README_DATA_PREPARATION.md
```

ملف روابط مصادر الداتا:

```text
DATASET_SOURCES.md
```

## 2. تثبيت مكتبة YOLO

التدريب يحتاج مكتبة `ultralytics`.

إذا لم تكن مثبتة، شغل:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe -m pip install ultralytics
```

أو إذا أردت استخدام بيئة radioconda:

```powershell
& C:\Users\TUF\radioconda\python.exe -m pip install ultralytics
```

## 3. فحص الداتا قبل التدريب

قبل التدريب، افحص أن الصور والـ labels جاهزة:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --check-only
```

الفحص يتأكد من:

- وجود `data.yaml`.
- وجود مجلدات `images/train`, `images/val`, `images/test`.
- وجود labels لكل صورة.
- أن كل label بصيغة YOLO صحيحة.
- أن قيم bounding boxes بين `0` و `1`.

النتيجة المتوقعة:

```text
train: 3453 images, 3453 labels
val: 986 images, 986 labels
test: 495 images, 495 labels
Dataset check passed.
```

## 4. أمر التدريب الأساسي

ابدأ بتدريب خفيف ومناسب للمشروع:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --epochs 50 --imgsz 640 --batch 8
```

هذا يستخدم:

- pretrained model: `yolov8n.pt`
- epochs: `50`
- image size: `640`
- batch size: `8`
- workers: `0` حتى يكون أكثر أمانا على Windows
- patience: `15` لإيقاف التدريب إذا لم يتحسن الأداء
- seed: `42` لجعل التجربة قابلة للتكرار

## 5. لماذا نستخدم pretrained YOLO؟

الداتا الطبية ليست ضخمة جدا مقارنة بداتا الصور العامة، لذلك التدريب من الصفر ليس أفضل خيار.

استخدمنا pretrained YOLO لأن الموديل يكون متعلما مسبقا على features عامة مثل:

- edges
- textures
- shapes
- object localization

ثم نعمل fine-tuning على صور polyps الطبية.

هذا يقلل overfitting ويعطي نتائج أفضل من تدريب موديل من الصفر.

## 6. أين تحفظ النتائج؟

بعد التدريب، النتائج تحفظ غالبا هنا:

```text
runs/yolo_polyp/polyp_combined/
```

أهم الملفات:

```text
runs/yolo_polyp/polyp_combined/weights/best.pt
runs/yolo_polyp/polyp_combined/weights/last.pt
runs/yolo_polyp/polyp_combined/results.csv
runs/yolo_polyp/polyp_combined/results.png
runs/yolo_polyp/polyp_combined/confusion_matrix.png
```

الملف الأهم للاستخدام لاحقا هو:

```text
best.pt
```

لأنه أفضل وزن وصل له التدريب على validation set.

## 7. تشغيل اختبار على test set بعد التدريب

إذا تريد بعد التدريب يعمل تقييم على test split مباشرة:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --epochs 50 --imgsz 640 --batch 8 --test-after
```

هذا سيشغل training ثم test validation باستخدام أفضل وزن `best.pt`.

## 8. إذا الجهاز ضعيف

إذا التدريب بطيء أو الذاكرة لا تكفي، قلل batch:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --epochs 50 --imgsz 640 --batch 4
```

إذا لا يوجد GPU، ممكن تستخدم CPU:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --epochs 50 --imgsz 640 --batch 4 --device cpu
```

لكن CPU سيكون أبطأ بكثير.

## 9. إذا تريد موديل أقوى

الافتراضي هو `yolov8n.pt` لأنه خفيف وسريع.

إذا الجهاز قوي، استخدم:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --model yolov8s.pt --epochs 70 --imgsz 640 --batch 8
```

`yolov8s.pt` أكبر من `yolov8n.pt` وقد يعطي دقة أفضل، لكنه يحتاج وقت وذاكرة أكثر.

## 10. كيف نشرح التدريب في التقرير

نص مناسب للتقرير:

تم تدريب YOLO باستخدام transfer learning بدلا من التدريب من الصفر. استخدمنا weights جاهزة مسبقا من YOLO، ثم تم عمل fine-tuning على داتا polyps النهائية التي تحتوي 4934 صورة و5005 bounding boxes. قسمت الداتا إلى training و validation و testing بنسبة 70% و20% و10%. أثناء التدريب، استخدم الموديل صور training لتعلم شكل الـ polyp، واستخدم validation لمراقبة الأداء ومنع overfitting. بعد انتهاء التدريب، يتم اختيار أفضل وزن `best.pt` بناء على أداء validation، ثم يمكن تقييمه على test set لقياس الأداء النهائي.

## 11. ملاحظة مهمة عن النتائج

لم يتم تسجيل metrics نهائية داخل هذا الملف لأن التدريب الفعلي يجب أن يشتغل على جهازك أولا.

بعد تشغيل التدريب، استخدم القيم التي تظهر في:

```text
runs/yolo_polyp/polyp_combined/results.csv
```

ولا تكتب أرقاما في التقرير إلا بعد تشغيل التدريب فعليا.

## 12. ربط الواجهة مع الموديل

بعد انتهاء التدريب صار عندنا ملف:

```text
runs/detect/runs/yolo_polyp/polyp_combined/weights/best.pt
```

لتشغيل الواجهة مع الموديل:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\model_web_app.py
```

افتح الرابط:

```text
http://127.0.0.1:8765
```

الواجهة ترسل الصورة إلى `/predict`، والسيرفر يشغل YOLO ثم يرجع النتيجة و bounding boxes للواجهة.

## 13. كود اختبار الأداء العام

ملف الاختبار:

```text
test_yolo_model.py
```

شغله بهذا الأمر:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\test_yolo_model.py
```

السكربت يقيس الأداء على `test` split النهائي من:

```text
combined_cancer_detection_dataset_with_negatives/data.yaml
```

ويحفظ تقريرا هنا:

```text
runs/yolo_eval/test_with_negatives/evaluation_summary.md
```

الأرقام المهمة للتقرير:

- `Precision`: كم من الاكتشافات التي قال عنها الموديل polyp كانت صحيحة.
- `Recall`: كم polyp موجود فعلا استطاع الموديل أن يكتشفه.
- `mAP50`: جودة الكشف عند IoU = 0.50.
- `mAP50-95`: معيار أصعب، يقيس الأداء على عدة IoU thresholds.
- `mAP75`: جودة الكشف عند IoU = 0.75.
- `TP / FP / FN / TN`: نتائج التصنيف على مستوى الصورة.
- `Accuracy`: نسبة الصور المصنفة بشكل صحيح.
- `F1-score`: توازن بين precision و recall.
- `Specificity`: قدرة الموديل على تمييز الصور السليمة بدون polyp.

هذه الأرقام هي التي تستخدمها في التقرير النهائي بدل أي تقدير يدوي.

## 14. ملاحظة مهمة عن الصور السليمة Negative Images

الداتا الأولى كانت مركزة على صور `polyp` لأن الهدف كان بناء موديل detection يعرف مكان الـ polyp. لكن تدريب الموديل على صور أغلبها تحتوي polyp فقط ليس كافيا للتطبيق الحقيقي، لأنه قد يجعل الموديل يعطي false positives على الصور السليمة.

التصحيح الصحيح هو إضافة صور سليمة/normal حقيقية إلى التدريب. في YOLO، الصورة السليمة يجب أن يكون لها ملف label بنفس الاسم لكنه فارغ:

```text
normal_image.jpg
normal_image.txt   ← empty file
```

هذا يخبر YOLO أن الصورة لا تحتوي أي `polyp`.

لإنشاء نسخة داتا جديدة تحتوي negative images، ضع الصور السليمة في مجلد مثلا:

```text
real_negative_images
```

ثم شغل:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\add_negative_images_to_dataset.py --negative-dir .\real_negative_images --force
```

سينتج مجلد جديد:

```text
combined_cancer_detection_dataset_with_negatives
```

في هذا المشروع تمت إضافة صور Kvasir السليمة من:

```text
kvasir-dataset/normal-cecum
kvasir-dataset/normal-pylorus
kvasir-dataset/normal-z-line
```

وكانت النتيجة بعد فحص الداتا:

```text
Train: 4503 images
Validation: 1286 images
Test: 645 images
Total: 6434 images
Negative images added: 1500
```

بعدها أعد التدريب على ملف الداتا الجديد. لا نحتاج أن نبدأ من الصفر؛ نبدأ من أفضل وزن قديم `best.pt` ونعمل fine-tuning:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --data .\combined_cancer_detection_dataset_with_negatives\data.yaml --model .\runs\detect\runs\yolo_polyp\polyp_combined\weights\best.pt --epochs 20 --imgsz 640 --batch 8 --name polyp_with_real_negatives --freeze 10
```

بهذا الشكل يتعلم الموديل حالتين:

- صورة فيها polyp: يرسم bounding box.
- صورة سليمة: لا يرسم أي box.

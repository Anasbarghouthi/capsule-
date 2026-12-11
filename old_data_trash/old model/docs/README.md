# Capsule / Endoscopy Cancer Detection

هذا المشروع يجهز ويدرّب موديل YOLO لكشف `polyp` في صور المنظار، كخطوة مرتبطة بالكشف المبكر عن سرطان القولون.

## Run Commands

افتح PowerShell داخل مجلد المشروع:

```powershell
cd "C:\Users\TUF\Desktop\Ai model for capsule endoscopy for detection cancer"
```

### 1. تثبيت مكتبة YOLO إذا لم تكن مثبتة

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe -m pip install ultralytics
```

### 2. فحص الداتا الجديدة التي تحتوي صور سليمة

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --data .\combined_cancer_detection_dataset_with_negatives\data.yaml --check-only
```

لازم يظهر:

```text
Dataset check passed.
```

### 3. تدريب Fine-Tuning بدون البدء من الصفر

هذا الأمر يبدأ من `best.pt` القديم، ويكمل التدريب على الداتا الجديدة التي تحتوي negative images:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --data .\combined_cancer_detection_dataset_with_negatives\data.yaml --model .\runs\detect\runs\yolo_polyp\polyp_combined\weights\best.pt --epochs 20 --imgsz 640 --batch 8 --name polyp_with_real_negatives --freeze 10
```

إذا بدك تجربة أسرع:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --data .\combined_cancer_detection_dataset_with_negatives\data.yaml --model .\runs\detect\runs\yolo_polyp\polyp_combined\weights\best.pt --epochs 10 --imgsz 640 --batch 8 --name polyp_with_real_negatives_fast --freeze 10
```

### 4. تقييم الموديل الجديد

بعد انتهاء التدريب، شغل:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\test_yolo_model.py --data .\combined_cancer_detection_dataset_with_negatives\data.yaml --weights .\runs\yolo_polyp\polyp_with_real_negatives\weights\best.pt --name test_with_negatives
```

إذا استخدمت التدريب السريع `polyp_with_real_negatives_fast`:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\test_yolo_model.py --data .\combined_cancer_detection_dataset_with_negatives\data.yaml --weights .\runs\yolo_polyp\polyp_with_real_negatives_fast\weights\best.pt --name test_with_negatives_fast
```

### 5. تشغيل واجهة المستخدم على الموديل الجديد

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\model_web_app.py --weights .\runs\yolo_polyp\polyp_with_real_negatives\weights\best.pt
```

ثم افتح:

```text
http://127.0.0.1:8765
```

إذا استخدمت التدريب السريع:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\model_web_app.py --weights .\runs\yolo_polyp\polyp_with_real_negatives_fast\weights\best.pt
```

### 6. إعادة بناء داتا negative images إذا احتجت

هذا الأمر يعيد بناء الداتا الجديدة من `kvasir-dataset`، ويستخدم فقط:

```text
normal-cecum
normal-pylorus
normal-z-line
```

الأمر:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\add_negative_images_to_dataset.py --negative-dir .\kvasir-dataset --force
```

### 7. أوامر مختصرة بعد ترتيب الإعدادات

تقييم الموديل النهائي تلقائيا على الداتا التي تحتوي positive و negative images:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\test_yolo_model.py
```

هذا الأمر يستخدم افتراضيا:

```text
combined_cancer_detection_dataset_with_negatives/data.yaml
runs/yolo_polyp/polyp_with_real_negatives/weights/best.pt
```

تشغيل الواجهة مع آخر `best.pt` يجده البرنامج تلقائيا:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\model_web_app.py
```

## الداتا النهائية

الداتا النهائية التي نستخدمها للتقييم النهائي والـ confusion metrics موجودة هنا:

```text
combined_cancer_detection_dataset_with_negatives
```

ملف YOLO الأساسي:

```text
combined_cancer_detection_dataset_with_negatives/data.yaml
```

أرقام test النهائية:

- Total test images: `645`
- Positive test images: `495`
- Negative test images: `150`

الأرقام التالية تخص الداتا الإيجابية قبل إضافة negative images:

- Total images: `4934`
- Total boxes: `5005`
- Train: `3453`
- Validation: `986`
- Test: `495`
- Bad labels: `0`

## شرح تجهيز الداتا

اقرأ:

```text
README_DATA_PREPARATION.md
```

هذا الملف يشرح:

- لماذا اخترنا صور `polyp`.
- كيف تم تحويل masks إلى YOLO labels.
- كيف تم دمج PolypDB.
- كيف تم حذف الصور المكررة.
- كيف أصبحت الداتا النهائية جاهزة.

## روابط مصادر الداتا

اقرأ:

```text
DATASET_SOURCES.md
```

هذا الملف يحتوي روابط Kvasir-SEG و PolypDB و PolypGen و KvasirCapsule SEG لاستخدامها في التقرير.

## كود التدريب

ملف التدريب:

```text
train_yolo_model.py
```

ملاحظة مهمة: الداتا الأولى مركزة على صور `polyp`. للتطبيق الحقيقي يجب إضافة صور سليمة/negative images حتى يتعلم الموديل متى لا يرسم أي box.

لإضافة صور سليمة حقيقية، استخدم:

```text
add_negative_images_to_dataset.py
```

ثم أعد التدريب على:

```text
combined_cancer_detection_dataset_with_negatives/data.yaml
```

لعدم التدريب من الصفر، استخدم `best.pt` القديم كبداية fine-tuning:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --data .\combined_cancer_detection_dataset_with_negatives\data.yaml --model .\runs\detect\runs\yolo_polyp\polyp_combined\weights\best.pt --epochs 20 --imgsz 640 --batch 8 --name polyp_with_real_negatives --freeze 10
```

افحص الداتا قبل التدريب:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --check-only
```

ابدأ التدريب:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --epochs 50 --imgsz 640 --batch 8
```

إذا مكتبة YOLO غير مثبتة:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe -m pip install ultralytics
```

## واجهة فحص الصور

واجهة HTML/CSS/JS موجودة هنا:

```text
web_interface/index.html
```

تم ربط الواجهة مع الموديل عن طريق:

```text
model_web_app.py
```

شغل الواجهة مع الموديل:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\model_web_app.py
```

ثم افتح:

```text
http://127.0.0.1:8765
```

شرح الواجهة:

```text
docs/README_UI.md
```

السيرفر يستخدم أحدث `best.pt` داخل مجلد `runs` تلقائيا، أو يمكن تحديده يدويا باستخدام `--weights`.

## اختبار أداء الموديل

بعد انتهاء التدريب، استخدم الأمر المختصر التالي. لا يحتاج `--data` لأن السكربت أصبح يستخدم الداتا النهائية مع negative images افتراضيا:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\test_yolo_model.py
```

هذا السكربت يقيم الموديل على test split النهائي ويخرج metrics مثل:

- Precision
- Recall
- mAP50
- mAP50-95
- mAP75
- TP / FP / FN / TN
- Accuracy
- F1-score
- Specificity

نتائج التقييم تحفظ داخل:

```text
runs/yolo_eval/test_with_negatives/
```

## شرح تدريب الموديل

اقرأ:

```text
README_MODEL_TRAINING.md
```

هذا الملف يشرح:

- كيف نشغل التدريب.
- معنى `epochs`, `imgsz`, `batch`.
- لماذا نستخدم pretrained YOLO.
- أين تظهر النتائج.
- كيف نستخدم `best.pt`.
- كيف نكتب شرح التدريب في التقرير.

## ملاحظة

الداتا الخام تم حذفها بعد تجهيز الداتا النهائية لتوفير المساحة. لا تحتاج إعادة تجهيز الداتا. استخدم `combined_cancer_detection_dataset_with_negatives/data.yaml` للتدريب والتقييم النهائي.

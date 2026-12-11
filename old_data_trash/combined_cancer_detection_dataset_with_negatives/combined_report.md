# تقرير الداتا الموسعة للتدريب

## الهدف
تم دمج الداتا الأصلية مع PolypDB حتى يصبح تدريب YOLO أقوى لمشروع **capsule endoscopy / endoscopy cancer detection**.

## المصادر المستخدمة
- الداتا الأصلية المحلية: `cancer_detection_dataset`.
- PolypDB: مصدر خارجي يحتوي صور polyps مع masks، وتم تحويل كل mask إلى bounding box بصيغة YOLO.
- Kvasir-SEG تم تحميله كمرجع، لكنه لم يضف مرة ثانية لأن كل صوره الـ 1000 موجودة أصلا داخل الداتا المحلية.

## معيار الدمج
- احتفظنا فقط بصور الـ polyp لأنها الأقرب لمهمة الكشف المبكر عن سرطان القولون.
- استخرجنا bounding box من منطقة الـ mask البيضاء في PolypDB.
- حذفنا التكرار المطابق عن طريق SHA-256 image hash حتى لا تتكرر نفس الصورة داخل train/val/test.
- أعدنا تقسيم كل العينات بعد الدمج بنسبة train=70%, validation=20%, test=10%.
- استخدمنا random seed = `42` حتى يكون التقسيم قابلا للتكرار.

## النتيجة
- عينات الداتا الأصلية قبل حذف التكرار: 2000
- عينات PolypDB قبل حذف التكرار: 3934
- صور مكررة تم تجاهلها: 1000
- إجمالي الصور النهائي: 4934
- إجمالي bounding boxes النهائي: 5005
- Training: 3453 images
- Validation: 986 images
- Testing: 495 images

## توزيع المصادر بعد حذف التكرار
- PolypDB: 3934 images
- base_segmented_images: 1000 images

## ملفات التدريب
- `data.yaml`: استخدمه مع YOLO.
- `images/train`, `images/val`, `images/test`: الصور.
- `labels/train`, `labels/val`, `labels/test`: labels بصيغة YOLO.
- `masks/train`, `masks/val`, `masks/test`: masks الأصلية للرجوع أو العرض.
- `combined_manifest.csv`: جدول يوضح مصدر كل صورة.

# FiveM Car Studio — محول السيارات إلى فايف إم

تطبيق سطح مكتب للكمبيوتر (Windows / Linux / macOS) يحوّل سيارات **Blender** والنماذج ثلاثية الأبعاد (`.blend`, `.fbx`, `.obj`, `.glb`, `.gltf`, `.dae`, `.stl`) إلى حزم **FiveM Add-on Vehicle** تلقائياً.

## المميزات الأساسية
- **معاينة ثلاثية الأبعاد تفاعلية** داخل التطبيق (تدوير، تكبير، شبكة Wireframe، عرض العظام والمحاور +Y/+Z).
- **اكتشاف تلقائي لقطع وعظام GTA V** (`chassis`, `wheel_lf/rf/lr/rr`, `door_dside_f/pside_f`, `bonnet`, `boot`, `windscreen`, `headlight_l/r`, `taillight_l/r`, `spoiler`, `exhaust`).
- **ضبط الفيزياء (`handling.meta`)** عبر 9 فئات جاهزة (رياضية، سوبر، سيدان، SUV، عضلات، أوف رود، درفت، شرطة، فان) وسلايدرات تفاعلية.
- **معالجة خامات DDS تلقائياً** (تغيير الحجم لقوى العدد 2، mipmaps، وملف `.ytd.xml` جاهز لـ CodeWalker).
- **توليد جميع ملفات FiveM** (`fxmanifest.lua`, `vehicles.meta`, `handling.meta`, `carvariations.meta`, `carcols.meta`, `README_FIVEM.txt`).
- **أتمتة Blender + Sollumz + CodeWalker** عبر `blender_convert.py` و `Run_Auto_Convert.bat` و `cw_compiler/CodeWalkerCompiler.cs`.
- **فحص تلقائي للنتيجة وضغطها في ملف `.ZIP`** مع أوامر `ensure <car>` و `/car <car>`.
- **واجهة عربية (RTL) وإنجليزية (LTR)** قابلة للتبديل بضغطة زر.

## التشغيل على ويندوز (PC)
### الطريقة 1: تشغيل مباشر بدون بناء
1. تأكد من تثبيت **Python 3.11+**.
2. افتح المجلد واضغط مرتين على **`Start_App.bat`**.

### الطريقة 2: تحويله إلى ملف `.EXE` مستقل
- **على جهازك ويندوز:** اضغط مرتين على **`build_exe.bat`** وسيتم إنتاج **`dist\FiveMCarStudio.exe`** بأيقونة التطبيق مباشرة (لا يحتاج Python بعد البناء لتشغيله).
- **بدون تثبيت Python (سحابياً عبر GitHub Actions):** ارفع محتوى المجلد لمستودع GitHub (مع مجلد `.github/workflows/build-windows-exe.yml`) وسيُبنى ملف **`FiveMCarStudio.exe`** تلقائياً داخل تبويب **Actions** كملف للتحميل (`FiveMCarStudio-Windows-EXE`).

## التشغيل على Linux / macOS
```bash
./start.sh
```

## التحويل الثنائي الكامل (`.yft` و `.ytd`)
لتحويل ملفات `.yft.xml` و `.ytd.xml` تلقائياً إلى ملفات ثنائية داخل مجلد `stream/`:
1. ثبّت **Blender 3.6/4.x**: https://www.blender.org/download/
2. ثبّت إضافة **Sollumz** داخل Blender: https://github.com/Sollumz/Sollumz/releases
3. حمّل **CodeWalker** (يحتوي على `CodeWalker.Core.dll`): https://github.com/dexyfex/CodeWalker/releases
4. حدد المسارات في تبويب **الأدوات (Tools)** داخل التطبيق واضغط حفظ.

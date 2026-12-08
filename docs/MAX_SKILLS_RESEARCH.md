# مراجعة مصادر مهارات 3ds Max

تاريخ المراجعة: 2026-12-08. الهدف تحسين المعرفة النصية للجسر اليدوي، لا
إضافة اتصال مباشر أو تثبيت خادم أو جلب مهارات خارجية تلقائيًا.

## مصادر مرجعية

- [Autodesk: Python في 3ds Max 2026](https://help.autodesk.com/cloudhelp/2026/ENU/MAXDEV-Python/files/MAXDEV_Python_about_the_3ds_max_python_api_html.html):
  مرجع أولي لواجهة `pymxs` وعلاقتها بـ MAXScript. توافق إصدار البرنامج
  والـ Python مهم؛ نسخة 2026 التي اختبرها صاحب المشروع تستخدم Python 3.11.12.
- [Autodesk: Chamfer modifier](https://help.autodesk.com/cloudhelp/2024/ENU/MAXScript-Help/files/3ds-Max-Objects-and-Interfaces/Modifier-MAXWrapper-and/Modifier-and-SpacewarpModifier/Modifiers/Mesh-Editing/GUID-BC52D8A4-E491-4AF8-B0FC-CB1A07561EF4.html):
  يوجد Modifier باسم Chamfer في 3ds Max، لكن إجراء المحوّل الحالي لا يدعمه؛
  صُحّح هذا التمييز في المعرفة والرسائل.
- [Autodesk: SplineShape](https://help.autodesk.com/cloudhelp/2023/ENU/MAXScript-Help/files/3ds-Max-Objects-and-Interfaces/Editable-Meshes-Splines-Patches/SplineShape/GUID-6C6A35EB-DD5F-40C1-9869-0938849F6842.html):
  مرجع أولي لإنشاء الخطوط وتحديث الشكل؛ الإحداثيات تعتمد نظام العمل الحالي.
- [Autodesk: البحث عن عقد المشهد](https://help.autodesk.com/cloudhelp/2024/ENU/MAXScript-Help/files/3ds-Max-Objects-and-Interfaces/Node-MAXWrapper/Node-Common-Properties-Operators/GUID-D1D7EB56-A370-4B07-99B4-BC779FB87CAF.html):
  البحث الافتراضي بالأسماء ليس حساسًا لحالة الأحرف، وقد يكون غير دقيق ويعيد
  أول نتيجة؛ لذلك لا يجوز افتراض أن الأسماء المتشابهة تستهدف كائنًا بعينه.
- [TerminalSkills/skills](https://github.com/TerminalSkills/skills/tree/main/skills):
  يتضمن مهارتين للنصوص والريندر في Max، ورخصته Apache-2.0. يفيد كفهرس
  موضوعات، لكن يلزم مراجعة الإصدارات والادعاءات مقابل المرجع الأولي.
- [scenario-labs/skills](https://github.com/scenario-labs/skills/tree/main/skills/dcc/3dsmax):
  يتضمن مهارات متخصصة عديدة ورخصته MIT. [مراجعة إضافة عائلة Max](https://github.com/scenario-labs/skills/pull/457)
  تذكر أن الاختبار الفعلي داخل Max لم يُجرَ وقتها؛ لا يُفترض أن كل مثال يعمل
  على نسخة 2026 أو مع سجل إجراءات Odaina.
- [cl0nazepamm/3dsmax-mcp](https://github.com/cl0nazepamm/3dsmax-mcp/tree/master/skills/3dsmax-mcp-dev):
  مرجع موضوعات MAXScript برخصة MIT، لكنه موجّه أيضًا لجسر MCP مختلف.
- [AUTOM8LABS/mcp-connector-skills](https://github.com/AUTOM8LABS/mcp-connector-skills/tree/main/3dsmax):
  حزمة موجّهة لموصل MCP آخر؛ لم يظهر معرّف ترخيص في بيانات المستودع عند
  المراجعة، فلا تُنسخ منها ملفات حتى تتضح شروط إعادة الاستخدام.
- [SFKislev/Flue](https://github.com/SFKislev/Flue)، و[dcc-mcp/dcc-mcp-3dsmax](https://github.com/dcc-mcp/dcc-mcp-3dsmax)،
  و[vino3dx/3dsmax-mcp](https://github.com/vino3dx/3dsmax-mcp): مستودعات
  تعرض GitHub لها ترخيص MIT؛ يُستفاد منها كفهرس للموضوعات، وليس كدليل على
  توافق وظائفها مع Odaina أو كتفويض لتثبيت جسورها.
- [maxpkg-dev/max-ultra-mcp](https://github.com/maxpkg-dev/max-ultra-mcp):
  لم تُظهر بيانات GitHub معرّف ترخيص وقت المراجعة؛ التوفر أو المجانية لا
  يثبتان إذن إعادة توزيع المحتوى. لم يُفحص عمليًا أو يُنسخ منه شيء.

## طريقة الاستخدام

نستخدم المصادر للاستدلال والتحقق، ثم نكتب إرشادات ملائمة للإجراءات المدعومة
فعليًا في هذا المشروع. لم تُنسخ ملفات المهارات الخارجية أو شيفرتها. الروابط
مراجع وليست تفويضًا لتشغيل أوامر التثبيت الواردة فيها. أمثلة Odaina تُختبر
ضد مخطط الخطة وسجل الإجراءات، ولا يُدّعى اختبارها داخل Max دون دليل.

## نسخ المستودعات التي روجعت

روابط الفروع أعلاه تتغير بمرور الوقت. تعرّف مراجعة GitHub بتاريخ المراجعة
بالتزامات الفروع التالية؛ الاقتراحات ذات الإصدارات أو الأعداد المختلفة لا
تُعتمد تلقائيًا:

| المستودع | الالتزام |
|---|---|
| scenario-labs/skills | `65cdc363ac004173c644c0758265946c1fcdef22` |
| TerminalSkills/skills | `42289059901710441bfa8081c08c3a9f36b93f9c` |
| cl0nazepamm/3dsmax-mcp | `d6dc35895648df5fce003dac32dfa0b937e2c9b6` |
| SFKislev/Flue | `840bb1a3faaddc31689b7431a899038e2d1042ba` |
| dcc-mcp/dcc-mcp-3dsmax | `0aebd3c86354ef8f79939f42d22c9f5e6804e3e6` |
| vino3dx/3dsmax-mcp | `d7ced04babcc2d564f828f6a1d5b9a01889c5ef8` |
| maxpkg-dev/max-ultra-mcp | `012f7e2fb0175c8f6e42c27252cfc6dbd748b144` |

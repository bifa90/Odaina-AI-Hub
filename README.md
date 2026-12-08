<div align="center">

<img src="docs/assets/logo.svg" alt="Odaina AI Hub logo" width="220">

# Odaina AI Hub

**جسر يدوي مجاني بين النماذج اللغوية والبرامج الهندسية**
*A free manual bridge between LLMs and engineering software*

[![CI](https://github.com/bifa90/odaina-ai-hub/actions/workflows/ci.yml/badge.svg)](https://github.com/bifa90/odaina-ai-hub/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Version](https://img.shields.io/badge/version-0.01.0--orange.svg)](CHANGELOG.md)

</div>

> **تنبيه أمني:** Odaina AI Hub ينفّذ كودًا مُولَّدًا بواسطة LLM. أنت مسؤول عن مراجعة الكود قبل التنفيذ. لا تشغّل الأداة على مشاريع لا تملك نسخة احتياطية منها. الأداة لا تُرسل مشاريعك إلى أي خادم — كل شيء محلي، لكن الكود المُولَّد قد يكون ضارًا أو خاطئًا. راجع دائمًا تقرير المرحلة 2 قبل "إدراج".

---

## العربية

### ما هو Odaina AI Hub؟

Odaina AI Hub أداة مجانية ومفتوحة المصدر (MIT) تعمل كجسر يدوي بين النماذج اللغوية الكبيرة (LLMs) وبرامج النمذجة والمحاكاة الهندسية. الفكرة بسيطة: أنت تكتب طلبك بلغة طبيعية، تولّد الأداة موجّهًا (Prompt) منظمًا يحوي سياق بيئة البرنامج ومكتبة المهارات، تلصقه في أي نموذج لغوي، ثم تعيد النتيجة (خطة + سكربت) إلى الأداة للتحقق والتنفيذ — كل ذلك محليًا ودون خوادم.

### المراحل الثلاث

1. **الإعداد وتوليد الموجّه** — تحديد الغرض (إنشاء/تعديل)، حصر بيئة البرنامج والمشهد (تجريبي)، اختيارات يدوية، ثم توليد موجّه JSON يحوي روابط/محتوى مكتبة المهارات.
2. **التوليد والتحقق** — لصق مخرجات النموذج (خطة ثم سكربت)، فحص آلي بمستويات خطورة، ملاحظات قابلة للنسخ للتصحيح، ثم زر "إدراج".
3. **التنفيذ كشجرة** — عرض السكربت شجرة (مهام ← خطوات)، اختيار ما يُطبَّق، ثلاثة أوضاع تنفيذ، وتقارير تفصيلية.

### البرامج المدعومة (v0.1)

| البرنامج | اللغة | حصر المشهد |
|---|---|---|
| 3ds Max | MAXScript | ✅ (تجريبي) |
| Blender | bpy (Python) | ✅ (تجريبي) |
| Photoshop | JSX | ❌ |

### التثبيت

> قيد التطوير — المثبّت متعدد البرامج يصل في v0.1.0 (M5).

```bash
git clone https://github.com/bifa90/odaina-ai-hub.git
cd odaina-ai-hub
pip install -e ".[dev]"
pytest
```

### مكتبة المهارات

المعرفة خارج الأداة: مكتبة مهارات على GitHub (`skills/`) تُدرج روابطها أو محتواها في الموجّه. لا تُثبَّت محليًا ولا تُضمَّن كاملة في حزمة التثبيت — فقط `SKILL_PACK.md` الاحتياطية.

### المساهمة

راجع [CONTRIBUTING.md](CONTRIBUTING.md). لإضافة مهارة جديدة: [docs/contributing_skill.md](docs/contributing_skill.md) (قريبًا).

### الترخيص

MIT — راجع [LICENSE](LICENSE).

---

## English

### What is Odaina AI Hub?

Odaina AI Hub is a free, open-source (MIT) tool that acts as a manual bridge between Large Language Models (LLMs) and engineering modeling/simulation software. The idea is simple: you write your request in natural language, the tool generates a structured prompt containing the program environment context and the skills library, you paste it into any LLM, then bring the result (plan + script) back into the tool for validation and execution — all locally, with no servers.

### The three stages

1. **Setup & prompt generation** — choose the purpose (create/modify), inventory the program environment and scene (experimental), manual choices, then generate a JSON prompt embedding skills-library links/content.
2. **Generation & validation** — paste the LLM output (plan, then script), automated severity-graded checks, copyable correction notes, then an "Insert" button.
3. **Tree execution** — view the script as a tree (tasks → steps), pick what to apply, three execution modes, detailed reports.

### Supported programs (v0.1)

| Program | Language | Scene inventory |
|---|---|---|
| 3ds Max | MAXScript | ✅ (experimental) |
| Blender | bpy (Python) | ✅ (experimental) |
| Photoshop | JSX | ❌ |

### Installation

> Under development — the multi-program installer arrives in v0.1.0 (M5).

```bash
git clone https://github.com/bifa90/odaina-ai-hub.git
cd odaina-ai-hub
pip install -e ".[dev]"
pytest
```

### Skills library

Knowledge lives outside the tool: a skills library on GitHub (`skills/`) whose links or content are embedded in the prompt. It is never installed locally nor bundled in full in the installer — only the `SKILL_PACK.md` fallback.

### Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). To add a new skill: [docs/contributing_skill.md](docs/contributing_skill.md) (coming soon).

### License

MIT — see [LICENSE](LICENSE).

---

## Screenshots

> Screenshots arrive with v0.1.0 (M7) — one per stage.

---

<p align="center"><i>Odaina AI Hub — by Arch. Bilal Fadl</i></p>

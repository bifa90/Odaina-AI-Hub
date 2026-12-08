# Security Policy — Odaina AI Hub

> **تنبيه أمني:** Odaina AI Hub ينفّذ كودًا مُولَّدًا بواسطة LLM. أنت مسؤول عن مراجعة الكود قبل التنفيذ. لا تشغّل الأداة على مشاريع لا تملك نسخة احتياطية منها. الأداة لا تُرسل مشاريعك إلى أي خادم — كل شيء محلي، لكن الكود المُولَّد قد يكون ضارًا أو خاطئًا. راجع دائمًا تقرير المرحلة 2 قبل "إدراج".

## Supported versions

| Version | Supported |
|---|---|
| 0.01.x (pre-release) | ✅ |
| 0.1.x | ✅ |

## Reporting a vulnerability

If you discover a security vulnerability, please open a **private** security
advisory on GitHub (Security → Report a vulnerability), or open an issue
clearly marked `security`. Do not disclose the vulnerability publicly until a
fix is released.

Please include:

- A description of the vulnerability.
- Steps to reproduce.
- The affected version and program (3ds Max / Blender / Photoshop).

## Security model

- **Local only.** Odaina AI Hub never sends your projects or data to any server.
- **Generated code is untrusted.** Scripts produced by an LLM may be harmful or
  incorrect. Always review the Stage-2 validation report before clicking "Insert".
- **Back up first.** Never run the tool on a project you do not have a backup of.
- **Experimental inventory.** Scene inventory is experimental and bounded
  (≤ 300 objects, no geometry vertices/faces). It only runs with explicit user
  consent when the purpose is "modify".

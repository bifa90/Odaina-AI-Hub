# اختبار M3 عبر 3ds Max Batch

شغّل هذا الاختبار على جهاز اختبار ولا تستخدمه على مشروعك. ينشئ كائنين مؤقتين
في مشهد جديد ويحاول حذفهُما بعد الاختبار. هذا فحص محدود وليس اختبارًا كاملًا.

1. نزّل أحدث نسخة من الفرع وافك ضغطها في مجلد جديد:
   https://github.com/bifa90/Odaina-AI-Hub/archive/refs/heads/arena/dd88ba8e-odaina-ai-hub.zip
2. افتح PowerShell داخل المجلد المفكوك الذي يحتوي مجلدَي `src` و`scripts`.
3. شغّل الأوامر التالية؛ الملف الناتج فريد داخل مجلد Windows المؤقت، لذا لا
   يستبدل نتيجة سابقة:

```powershell
$env:ODAINA_SMOKE_RESULT = Join-Path $env:TEMP ("odaina-m3-" + [guid]::NewGuid().ToString() + ".txt")
& "C:\Program Files\Autodesk\3ds Max 2026\3dsmaxbatch.exe" -script (Join-Path (Get-Location) "scripts\max_m3_smoke.py")
if (Test-Path -LiteralPath $env:ODAINA_SMOKE_RESULT) {
    Get-Content -LiteralPath $env:ODAINA_SMOKE_RESULT -Encoding UTF8
} else {
    Write-Host "لم يُنشأ ملف النتيجة. أرسل خرج 3dsmaxbatch كاملًا."
}
```

4. أرسل النص الذي يبدأ بـ `PASS` أو `FAIL` كاملًا، بما فيه أي `Cleanup errors`.
   لا يدل رمز خروج Batch وحده على نجاح الاختبار. لا يلزم تغيير إعداد Secure Mode.

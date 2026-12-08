# 3ds Max — gotchas.md

Common failures, why they happen, and how to fix them.
Format: **Error / Why / Fix**.

---

**Error:** `add_modifier("bevel")` returns `SKIP: 'bevel' works only on splines`.
**Why:** The Bevel modifier only applies to spline/shape objects, not to
parametric primitives or meshes.
**Fix:** Use `create_extended_primitive` with `chamfer_box` (or
`chamfer_cylinder`) for beveled solids instead.

---

**Error:** `boolean_operation` returns `SKIP: base/cutter '...' not found`.
**Why:** ProBoolean/Boolean needs both operands to exist; `getNodeByName`
returns `undefined` for a missing or misspelled name.
**Fix:** Verify both object names exist (exact, case-sensitive) before the
boolean, and that the tool supports ProBoolean.

---

**Error:** `set_dimensions` produces the wrong size on a child object.
**Why:** It scales by the world bounding box (`NodeGetBoundingBox`); a parent
transform changes the effective result.
**Fix:** Account for the parent transform, or `freeze_transform` first.

---

**Error:** `add_modifier("chamfer")` returns `SKIP: 'chamfer' is not a standalone modifier`.
**Why:** There is no standalone Chamfer modifier in 3ds Max.
**Fix:** Use `chamfer_box` / `chamfer_cylinder` extended primitives.

---

**Error:** `assign_material` assigns to the wrong object.
**Why:** Duplicate object names — the lookup returns the first match.
**Fix:** Give every object a unique, explicit ASCII name at creation time.

---

**Error:** `boolean_operation` fails with `unable to convert ... ProBoolean`.
**Why:** Known pymxs conversion bug in older tool versions.
**Fix:** Use a recent version of the runner (v1.002.2+).

---

**Error:** `add_modifier` / `create_material` returns `SKIP`.
**Why:** The modifier or material type is not available in this 3ds Max
version or render engine.
**Fix:** Check the version/engine; fall back to a supported type
(`PhysicalMaterial` is the safest default).

---

**Error:** A created primitive ends up at the wrong scale.
**Why:** `create_primitive` accepts either an absolute `size` list or a
scalar `size` combined with `scale`; mixing them is ambiguous.
**Fix:** Pass an explicit `size: [w, h, d]` list for absolute dimensions.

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
**Fix:** Verify both object names exist and are unambiguous before the
boolean, and that the tool supports ProBoolean.

---

**Error:** `set_dimensions` produces the wrong size on a child object.
**Why:** It scales by the world bounding box (`NodeGetBoundingBox`); a parent
transform changes the effective result.
**Fix:** Inspect parent transforms and world dimensions before making changes.
Do not reset transforms without explicit approval and a backup.

---

**Error:** `add_modifier("chamfer")` returns `SKIP: 'chamfer' is not supported by this adapter`.
**Why:** 3ds Max does have a Chamfer modifier; this adapter action does not
implement it.
**Fix:** For new solids, consider `chamfer_box` / `chamfer_cylinder` extended
primitives. Do not assume they modify an existing object.

---

**Error:** `assign_material` assigns to the wrong object.
**Why:** Duplicate object names — the lookup returns the first match.
**Fix:** Give every object a unique, explicit ASCII name at creation time.

---

**Error:** `boolean_operation` fails with `unable to convert ... ProBoolean`.
**Why:** Boolean operations depend on the available Max runtime and object types.
**Fix:** Check both objects and the Max version; inspect the report. Do not
assume a runner version alone resolves the failure.

---

**Error:** `add_modifier` / `create_material` returns `SKIP`.
**Why:** The modifier or material type is not available in this 3ds Max
version or render engine.
**Fix:** Check the 3ds Max version and renderer, then choose an available,
compatible type. Report the failure rather than assuming support.

---

**Error:** A created primitive ends up at the wrong scale.
**Why:** `create_primitive` accepts either an absolute `size` list or a
scalar `size` combined with `scale`; mixing them is ambiguous.
**Fix:** Pass an explicit `size: [width_X, length_Y, height_Z]` list for absolute dimensions.

### Standard material with Physical-only parameters
**Error:** Standard material ignores `base_color`, `metallic`, or `roughness`.
**Why:** The adapter handles these fields for Physical materials, not Standard.
**Fix:** Use `diffuse` for Standard color; use a compatible Physical material
if its properties are required. Verify assignment and appearance in Max.

### Renderer preferences versus implemented material classes
**Error:** A renderer name is treated as proof its native material is supported.
**Why:** Renderer/version are user-supplied and not detected; this adapter does
not create native V-Ray, Corona or Arnold materials. Unknown types fall back to
Physical. Physical is a material model, not a renderer.
**Fix:** Use only the adapter's documented types and fields, verify compatibility
and actual assignment in the target Max/renderer version, and ask before
substituting an alternative. Do not switch the scene renderer unless requested.

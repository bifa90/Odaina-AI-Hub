# 3ds Max — SKILL.md

## Golden Rules
- Always use `create_primitive` or `create_extended_primitive` for base geometry.
- Never use `add_modifier("bevel")` on non-spline objects — use `chamfer_box`.
- Name every object explicitly; duplicates break `assign_material`.
- Prefer `PhysicalMaterial` for V-Ray/Arnold workflows.

## Common Mistakes
- `boolean_operation` fails if either object is missing — check names first.
- `set_dimensions` uses bounding box; parent transforms affect results.

## Approved Patterns
See `examples/chair.md` for a complete chair plan.

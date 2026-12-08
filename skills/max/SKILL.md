# 3ds Max — SKILL.md

## Golden Rules
- Always use `create_primitive` or `create_extended_primitive` for base geometry.
- Never use `add_modifier("bevel")` on non-spline objects — use `chamfer_box`.
- Give each object a unique ASCII name; check existing names before modifying.
- Confirm scene units and renderer, and review generated code before execution.
- For boxes, size is [width_X, length_Y, height_Z]; do not swap Y and Z.
  Calculate contact surfaces of connected parts and verify them visually.
- Transform rotation vectors in this adapter are in radians. Box and cylinder
  heights extend from their base position; verify the result in the target version.
- Preserve the original scene and do not clear, overwrite, export, or render
  unless explicitly requested and reviewed.
- Check material compatibility with the installed renderer and version; do not
  assume a renderer-specific material or plugin is available.

## Common Mistakes
- `boolean_operation` fails if either object is missing — check names first.
- `set_dimensions` uses bounding box; parent transforms affect results.

## Approved Patterns
See `examples/chair.md` for a complete chair plan.

# 3ds Max — api_reference.md

Action reference for the 3ds Max adapter. Every action is a JSON object with
an `action` name plus parameters. Object names must be unique ASCII.

## Geometry
- `create_primitive` — `primitive` (cube, sphere, cylinder, cone, torus,
  plane, teapot, tube, circle), `name`, `location` [x,y,z], `size` [width_X,length_Y,height_Z]
  or `radius`/`depth`, optional `rotation`, `scale`. For unrotated boxes,
  `location` is at the base; for cylinders it is the base centre and `depth`
  sets height. Confirm this behaviour in the target Max version.
- `create_extended_primitive` — `primitive` (chamfer_box, chamfer_cylinder,
  capsule, prism, ...), `name`, `location`, size params, `fillet`.
- `create_spline` — `kind` (rectangle, circle, ellipse, ngon, helix, arc,
  text, star, line), `name`, `location`, size params. For `line`, `points`
  is an array of at least two finite `[x, y, z]` points.

## Transform
- `set_transform` — `object`, `location`, `rotation`, `scale`.
- `move_object` — `object`, `delta` [x,y,z].
- `rotate_object` — `object`, `delta` [x,y,z].
- `scale_object` — `object`, `scale` [x,y,z].
- `set_dimensions` — `object`, `size` or `dimensions` [width_X,length_Y,height_Z] (bounding box).
- `align_objects` — `object`, `target`, `axis` (x/y/z).
- `mirror_object` — `object`, `axis`.
- `freeze_transform` — `object`.

## Modifiers / Booleans / Arrays
- `add_modifier` — `object`, `modifier` (bend, twist, turbosmooth, shell,
  ...). `bevel` is splines-only; this adapter does not support `chamfer`
  through this action, although 3ds Max has a Chamfer modifier.
- `remove_modifier` — `object`, `modifier` (by name).
- `apply_modifier` / `collapse_stack` — `object`.
- `boolean_operation` — `object` (base), `cutter`, `operation`
  (union/subtract/intersect/merge). Both objects must exist.
- `create_array_linear` — `object`, `count`, `offset` [x,y,z].
- `create_array_radial` — `object`, `count`, `radius`, `center`.

## Materials
- `create_material` — `material` (name), `type` (physical/standard/
  architectural/multi). Physical accepts `base_color`, `metallic`, `roughness`,
  `opacity`, `ior`; Standard uses `diffuse`, `specular`, `glossiness`, `opacity`.
  The adapter ignores `base_color`, `metallic` and `roughness` for Standard.
  Verify material assignment and visual results inside the target Max version.
- `assign_material` — `object`, `material`.
- `set_material_property` — `material`, `property`, `value`.

## Lights / Cameras
- `create_light` — `name`, `type` (OMNI/SPOT/SUN/AREA/SKY/...), `location`,
  `target`, `energy`, `color`.
- `set_light_property` — `object`, `property`, `value`.
- `create_camera` — `name`, `location`, `target`, `fov`.
- `set_camera_fov` / `set_active_camera` — `object`, `fov`.

## Groups / Layers / Selection / Utilities
- `create_group` — `objects` [...], `name`. `ungroup` — `object`.
- `create_layer` — `name`. `move_to_layer` — `object`, `layer`.
- `set_layer_visibility` — `layer`, `hidden`.
- `select_objects` — `objects` [...]. `select_by_type` — `kind`.
  `deselect_all`.
- `rename` — `object`, `name`. `delete_object` — `object`.
  `duplicate_object` — `object`, `name`, `location`.
- `set_visibility` — `object`, `hidden`. `set_wirecolor` — `object`, `color`.

## Animation / Render / File I/O
- `set_keyframe` — `object`, `frame`, `location`/`rotation`/`scale`.
- `set_time_range` — `start`, `end`. `set_current_time` — `frame`.
- `set_render_engine` — `engine` (arnold/scanline/vray).
- `set_render_resolution` — `width`, `height`. `set_render_output` — `path`.
- `render_frame` — `frame`, `show_vfb`.
- `import_file` / `export_file` / `save_scene` / `merge_scene` — `path`.
- `set_world_background` — `color`. `clear_scene` — `keep_objects`.

## Renderer and material compatibility

Renderer name and version in `context.material_preferences` are provided by
the user, not detected or verified. Physical is a material model, not a
renderer. `create_material` implements only `physical`, `standard`,
`architectural`, and `multi`; it does **not** implement native V-Ray,
Corona, or Arnold material classes. Unknown material types currently fall
back to Physical: never invent a native type or treat fallback as success.

For Physical use `base_color`, `metallic`, `roughness`, `opacity`, `ior`;
for Standard use `diffuse`, `specular`, `glossiness`, `opacity` (Physical
fields are ignored). Architectural attempts `diffuse`, `reflectivity`, and
`roughness`; Multi creates a container without configuring sub-materials.
Property assignment can fail silently, and material lookup/assignment has
not been verified for all cases. Check availability, compatibility, applied
properties, assignment and final appearance in the user's Max and renderer
version. Do not promise identical results or switch renderers automatically.
If a requested native material is unavailable, explain and ask before using
an alternative; never assume a generic material is equivalent.

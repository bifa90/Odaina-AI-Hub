# 3ds Max — SKILL_PACK (offline fallback)

Compressed bundle of SKILL.md + gotchas.md + api_reference.md.
Used inline when the model cannot open the GitHub links.

## Golden Rules
- Use `create_primitive` / `create_extended_primitive` for base geometry.
- Never `add_modifier("bevel")` on non-splines — use `chamfer_box`.
- Name every object explicitly and uniquely (ASCII); duplicates break
  `assign_material`.
- Prefer `PhysicalMaterial` for V-Ray/Arnold workflows.
- One step per logical task; explicit `size: [w,h,d]` for absolute dims.

## Gotchas (Error / Why / Fix)
- `bevel` SKIP on a solid → Bevel is splines-only → use `chamfer_box`.
- `boolean_operation` SKIP (not found) → both operands must exist → check
  exact names first; needs ProBoolean support.
- `set_dimensions` wrong on a child → it scales by world bounding box and
  parent transforms affect it → account for parent or `freeze_transform`.
- `add_modifier("chamfer")` SKIP → not a standalone modifier → use
  `chamfer_box` / `chamfer_cylinder`.
- `assign_material` hits the wrong object → duplicate names → unique names.
- ProBoolean `unable to convert` → known pymxs bug → recent runner version.
- `add_modifier`/`create_material` SKIP → type unavailable in this version/
  engine → fall back to `PhysicalMaterial`.
- Primitive at wrong scale → mixed scalar `size` + `scale` → pass explicit
  `size: [w,h,d]`.

## Action reference (name — key params)
Geometry: `create_primitive`(primitive,name,location,size/radius/depth),
`create_extended_primitive`(primitive,name,location,fillet),
`create_spline`(kind,name,location,points: at least two [x,y,z] for line).
Transform: `set_transform`(object,location,rotation,scale),
`move_object`(object,delta), `rotate_object`(object,delta),
`scale_object`(object,scale), `set_dimensions`(object,size),
`align_objects`(object,target,axis), `mirror_object`(object,axis),
`freeze_transform`(object).
Modifiers: `add_modifier`(object,modifier), `remove_modifier`(object,modifier),
`apply_modifier`(object), `collapse_stack`(object),
`boolean_operation`(object,cutter,operation),
`create_array_linear`(object,count,offset),
`create_array_radial`(object,count,radius,center).
Materials: `create_material`(material,type,base_color,metallic,roughness),
`assign_material`(object,material),
`set_material_property`(material,property,value).
Lights/Cameras: `create_light`(name,type,location,target,energy,color),
`set_light_property`(object,property,value), `create_camera`(name,location,target,fov),
`set_camera_fov`(object,fov), `set_active_camera`(object).
Organize: `create_group`(objects,name), `ungroup`(object),
`create_layer`(name), `move_to_layer`(object,layer),
`set_layer_visibility`(layer,hidden), `select_objects`(objects),
`select_by_type`(kind), `deselect_all`, `rename`(object,name),
`delete_object`(object), `duplicate_object`(object,name,location),
`set_visibility`(object,hidden), `set_wirecolor`(object,color).
Animation/Render/IO: `set_keyframe`(object,frame,location/rotation/scale),
`set_time_range`(start,end), `set_current_time`(frame),
`set_render_engine`(engine), `set_render_resolution`(width,height),
`set_render_output`(path), `render_frame`(frame),
`import_file`/`export_file`/`save_scene`/`merge_scene`(path),
`set_world_background`(color), `clear_scene`(keep_objects).

## Approved pattern
See `examples/chair.md` for a complete chair plan (seat + legs, named
objects, `Wood_Oak` PhysicalMaterial).

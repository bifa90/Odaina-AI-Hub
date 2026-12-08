# 3ds Max — SKILL_PACK (offline fallback)

Compressed bundle of SKILL.md + gotchas.md + api_reference.md.
Used inline when the model cannot open the GitHub links.

## Golden Rules
- Use `create_primitive` / `create_extended_primitive` for base geometry.
- Never `add_modifier("bevel")` on non-splines — use `chamfer_box`.
- Name every object explicitly and uniquely (ASCII); duplicates break
  `assign_material`.
- Check material compatibility with the installed renderer and version.
- One step per logical task; explicit `size: [width_X,length_Y,height_Z]` for absolute dims.
- For unrotated box primitives, size is [width_X, length_Y, height_Z];
  location uses the base pivot, not the geometric centre. A cylinder uses
  base-centre location and positive depth as height. Verify in the target Max.
- For assembled objects, explicitly calculate contact surfaces and extents: a
  leg top should meet the seat underside, and the back bottom should meet the
  seat top; do not infer success from action execution alone.
- Confirm scene units; adapter rotation vectors are in radians. Check renderer
  compatibility and existing object names. Review code and keep a backup.
- Do not clear, overwrite, export or render unless explicitly requested.

## Gotchas (Error / Why / Fix)
- `bevel` SKIP on a solid → Bevel is splines-only → use `chamfer_box`.
- `boolean_operation` SKIP (not found) → both operands must exist → check
  exact names first; needs ProBoolean support.
- `set_dimensions` wrong on a child → it scales by world bounding box and
  parent transforms affect it → inspect them before changing the object.
- `add_modifier("chamfer")` SKIP → the adapter does not implement this action;
  3ds Max itself has a Chamfer modifier. For new solids, consider
  `chamfer_box` / `chamfer_cylinder`.
- `assign_material` hits the wrong object → duplicate names → unique names.
- ProBoolean failure → check operands and runtime; inspect the report.
- `add_modifier`/`create_material` SKIP → type may be unavailable → check
  the version and renderer and choose a compatible type.
- Primitive at wrong scale → mixed scalar `size` + `scale` → pass explicit
  `size: [width_X,length_Y,height_Z]`.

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
Materials: `create_material`(material,type): Physical uses base_color, metallic,
roughness; Standard uses diffuse, specular, glossiness, not those Physical fields.
Architectural attempts diffuse, reflectivity, roughness; Multi is an unconfigured
container. These constructors and setters may fail or silently ignore properties.
User-supplied renderer/version are not detected. Physical is a material, not a
renderer; native V-Ray, Corona and Arnold materials are not implemented. Unknown
types fall back to Physical, so do not invent native types or claim equivalence.
Check version, compatibility, actual properties and assignment in Max; explain
limitations and ask before substituting. Do not change renderer unless requested.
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

## Illustrative pattern
The full example is `examples/chair.md`. The following plan is an offline
fallback: dimensions are scene units; confirm the scene scale before use.

```json
{"steps":[{"title":"Seat and back","actions":[
{"action":"create_primitive","primitive":"box","name":"Chair_Seat","location":[0,0,450],"size":[450,450,50]},
{"action":"create_primitive","primitive":"box","name":"Chair_Back","location":[0,200,500],"size":[450,50,450]}]},
{"title":"Four legs","actions":[
{"action":"create_primitive","primitive":"cylinder","name":"Chair_Leg_01","location":[-180,-180,0],"radius":20,"depth":450},
{"action":"create_primitive","primitive":"cylinder","name":"Chair_Leg_02","location":[180,-180,0],"radius":20,"depth":450},
{"action":"create_primitive","primitive":"cylinder","name":"Chair_Leg_03","location":[-180,180,0],"radius":20,"depth":450},
{"action":"create_primitive","primitive":"cylinder","name":"Chair_Leg_04","location":[180,180,0],"radius":20,"depth":450}]}]}
```

# Example — Chair plan (3ds Max)

A complete, approved plan for building a simple chair. Use it as the pattern
for `create` requests: one step per logical task, explicit unique names,
`PhysicalMaterial` by default.

```json
{
  "meta": { "title": "Chair creation plan", "language": "maxscript" },
  "steps": [
    {
      "title": "Create chair base",
      "actions": [
        { "action": "create_primitive",
          "primitive": "cube",
          "name": "Chair_Seat",
          "location": [0, 0, 45],
          "size": [450, 450, 50] },
        { "action": "assign_material",
          "object": "Chair_Seat",
          "material": "Wood_Oak" }
      ]
    },
    {
      "title": "Create chair legs",
      "actions": [
        { "action": "create_primitive",
          "primitive": "cylinder",
          "name": "Chair_Leg_01",
          "location": [-180, -180, 0],
          "radius": 20, "depth": 45 }
      ]
    }
  ]
}
```

Notes:
- `create_primitive` for base geometry (Golden Rule).
- Every object named explicitly and uniquely (ASCII).
- Material assigned after the object exists; `Wood_Oak` is created on demand
  as a `PhysicalMaterial`.

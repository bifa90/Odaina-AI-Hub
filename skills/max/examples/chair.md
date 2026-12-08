# Example — Simple chair plan (3ds Max)

Illustrative plan using the adapter action format, not a production asset.
Dimensions below are in scene units; confirm the scene units and scale before
running. The seat and back are boxes; the four cylindrical legs start at Z=0.
Review the plan, save a backup, and validate it before execution.

```json
{
  "meta": {"title": "Simple chair", "language": "maxscript"},
  "steps": [
    {
      "title": "Create the seat and back",
      "actions": [
        {"action": "create_primitive", "primitive": "box", "name": "Chair_Seat",
         "location": [0, 0, 450], "size": [450, 450, 50]},
        {"action": "create_primitive", "primitive": "box", "name": "Chair_Back",
         "location": [0, 200, 500], "size": [450, 50, 450]}
      ]
    },
    {
      "title": "Create four legs",
      "actions": [
        {"action": "create_primitive", "primitive": "cylinder", "name": "Chair_Leg_01",
         "location": [-180, -180, 0], "radius": 20, "depth": 450},
        {"action": "create_primitive", "primitive": "cylinder", "name": "Chair_Leg_02",
         "location": [180, -180, 0], "radius": 20, "depth": 450},
        {"action": "create_primitive", "primitive": "cylinder", "name": "Chair_Leg_03",
         "location": [-180, 180, 0], "radius": 20, "depth": 450},
        {"action": "create_primitive", "primitive": "cylinder", "name": "Chair_Leg_04",
         "location": [180, 180, 0], "radius": 20, "depth": 450}
      ]
    }
  ]
}
```

The example names each object uniquely. It does not assign materials, change
render settings, clear the scene, or save over an existing file. It has not
been validated visually inside every supported 3ds Max version.

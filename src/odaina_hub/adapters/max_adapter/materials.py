"""Materials, lights and cameras (ported from the original 3ds Max tool)."""

from __future__ import annotations

from . import helpers as h


class MaterialMixin:
    """Real (pymxs) material / light / camera handlers. Requires self._rt."""

    def create_material(self, a):
        rt = self._rt
        name = h.safe_name(a.get("material") or a.get("name"), "Material")
        mat_type = str(a.get("type", "physical")).lower()
        existing = h.get_material(rt, name)
        if existing is not None:
            return existing.name
        if mat_type == "standard":
            mat = rt.StandardMaterial()
        elif mat_type == "architectural":
            mat = rt.Arch___Design__mi()
        elif mat_type == "multi":
            mat = rt.MultiMaterial()
        else:
            mat = rt.PhysicalMaterial()
        mat.name = name
        if mat_type == "physical":
            if "base_color" in a:
                try:
                    mat.base_color = h.to_color(rt, a["base_color"])
                except Exception:
                    pass
            if "metallic" in a:
                try:
                    mat.metalness = float(a["metallic"])
                except Exception:
                    pass
            if "roughness" in a:
                try:
                    mat.roughness = float(a["roughness"])
                except Exception:
                    pass
            if "opacity" in a:
                try:
                    mat.opacity = float(a["opacity"])
                except Exception:
                    pass
            if "ior" in a:
                try:
                    mat.ior = float(a["ior"])
                except Exception:
                    pass
        elif mat_type == "standard":
            if "diffuse" in a:
                try:
                    mat.diffuse = h.to_color(rt, a["diffuse"])
                except Exception:
                    pass
            if "specular" in a:
                try:
                    mat.specular = h.to_color(rt, a["specular"])
                except Exception:
                    pass
            if "glossiness" in a:
                try:
                    mat.glossiness = float(a["glossiness"])
                except Exception:
                    pass
            if "opacity" in a:
                try:
                    mat.opacity = float(a["opacity"])
                except Exception:
                    pass
        elif mat_type == "architectural":
            if "diffuse" in a:
                try:
                    mat.diffuse = h.to_color(rt, a["diffuse"])
                except Exception:
                    pass
            if "reflectivity" in a:
                try:
                    mat.reflectivity = float(a["reflectivity"])
                except Exception:
                    pass
            if "roughness" in a:
                try:
                    mat.roughness = float(a["roughness"])
                except Exception:
                    pass
        return mat.name

    def assign_material(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        mat_name = h.safe_name(a.get("material"), "Material")
        mat = h.get_material(rt, mat_name)
        if mat is None:
            mat = rt.PhysicalMaterial()
            mat.name = mat_name
        obj.material = mat
        return mat.name

    def set_material_property(self, a):
        rt = self._rt
        mat = h.get_material(rt, a.get("material"))
        if mat is None:
            return "SKIP"
        prop = str(a.get("property", "")).lower()
        val = a.get("value")
        if prop in ("diffuse", "base_color", "color"):
            if hasattr(mat, "diffuse"):
                mat.diffuse = h.to_color(rt, val)
            elif hasattr(mat, "base_color"):
                mat.base_color = h.to_color(rt, val)
        elif prop == "roughness" and hasattr(mat, "roughness"):
            mat.roughness = float(val)
        elif prop == "metallic":
            if hasattr(mat, "metalness"):
                mat.metalness = float(val)
            elif hasattr(mat, "metallic"):
                mat.metallic = float(val)
        elif prop == "opacity" and hasattr(mat, "opacity"):
            mat.opacity = float(val)
        elif prop == "glossiness" and hasattr(mat, "glossiness"):
            mat.glossiness = float(val)
        elif prop == "ior" and hasattr(mat, "ior"):
            mat.ior = float(val)
        elif prop == "reflectivity" and hasattr(mat, "reflectivity"):
            mat.reflectivity = float(val)
        return "updated"

    def create_light(self, a):
        rt = self._rt
        name = h.safe_name(a.get("name"), "Light")
        loc = h.vec3(a.get("location"), (0, 0, 100))
        tgt = h.vec3(a.get("target"), (0, 0, 0))
        ltype = str(a.get("type", "OMNI")).upper()
        energy = float(a.get("energy", 1000))
        color = a.get("color")
        light = None
        fallback_used = False
        try:
            if ltype in ("SUN", "DIRECTIONAL"):
                try:
                    light = rt.DirectionalLight(pos=h.to_point3(rt, loc), target=h.to_point3(rt, tgt))
                except Exception:
                    light = rt.DirectionalLight(pos=h.to_point3(rt, loc))
            elif ltype == "SPOT":
                try:
                    target_helper = rt.Point(pos=h.to_point3(rt, tgt), size=5.0)
                    try:
                        target_helper.name = f"{name}_Target"
                    except Exception:
                        pass
                    light = rt.TargetSpot(pos=h.to_point3(rt, loc), target=target_helper)
                except Exception:
                    light = rt.FreeSpot(pos=h.to_point3(rt, loc))
                    fallback_used = True
            elif ltype == "FREE_SPOT":
                light = rt.FreeSpot(pos=h.to_point3(rt, loc))
            elif ltype == "AREA":
                for cls_name in ("FreeArea", "TargetArea", "AreaLight", "FreeAreaLight", "PhotometricArea", "Area"):
                    cls = getattr(rt, cls_name, None)
                    if cls is None:
                        continue
                    try:
                        light = cls(pos=h.to_point3(rt, loc))
                        break
                    except Exception:
                        continue
                if light is None:
                    light = rt.OmniLight(pos=h.to_point3(rt, loc))
                    fallback_used = True
            elif ltype == "SKY":
                try:
                    light = rt.SkyLight(pos=h.to_point3(rt, loc))
                except Exception:
                    light = rt.DirectionalLight(pos=h.to_point3(rt, loc))
                    fallback_used = True
            else:
                light = rt.OmniLight(pos=h.to_point3(rt, loc))
        except Exception as e:
            try:
                light = rt.OmniLight(pos=h.to_point3(rt, loc))
                fallback_used = True
            except Exception:
                return f"SKIP: {e}"
        if light is None:
            return "SKIP: light could not be created"
        try:
            light.name = name
        except Exception:
            pass
        try:
            light.multiplier = energy / 100.0
        except Exception:
            pass
        if color:
            try:
                light.color = h.to_color(rt, color)
            except Exception:
                pass
        suffix = " (fallback)" if fallback_used else ""
        return f"{light.name}{suffix}"

    def set_light_property(self, a):
        rt = self._rt
        light = h.get_object(rt, a.get("object"))
        if light is None:
            return "SKIP"
        prop = str(a.get("property", "")).lower()
        val = a.get("value")
        if prop in ("intensity", "energy"):
            light.multiplier = float(val) / 100.0
        elif prop == "color":
            light.color = h.to_color(rt, val)
        return "updated"

    def create_camera(self, a):
        rt = self._rt
        name = h.safe_name(a.get("name"), "Camera")
        loc = h.vec3(a.get("location"), (0, -200, 100))
        tgt = h.vec3(a.get("target"), (0, 0, 0))
        cam = None
        try:
            target_helper = rt.Point(pos=h.to_point3(rt, tgt), size=5.0)
            try:
                target_helper.name = f"{name}_Target"
            except Exception:
                pass
            cam = rt.TargetCamera(pos=h.to_point3(rt, loc), target=target_helper)
        except Exception:
            cam = None
        if cam is None:
            try:
                cam = rt.FreeCamera(pos=h.to_point3(rt, loc))
                try:
                    target_helper = rt.Point(pos=h.to_point3(rt, tgt), size=1.0)
                    rt.lookAt(cam, target_helper, roll=0)
                except Exception:
                    pass
            except Exception as e:
                return f"SKIP: camera creation failed - {e}"
        try:
            cam.name = name
        except Exception:
            pass
        if "fov" in a:
            try:
                cam.fov = float(a["fov"])
            except Exception:
                pass
        return cam.name

    def set_camera_fov(self, a):
        rt = self._rt
        cam = h.get_object(rt, a.get("object"))
        if cam is None:
            return "SKIP"
        cam.fov = float(a.get("fov", 45))
        return "updated"

    def set_active_camera(self, a):
        rt = self._rt
        cam = h.get_object(rt, a.get("object"))
        if cam is None:
            return "SKIP"
        try:
            rt.viewport.setCamera(cam)
        except Exception:
            try:
                rt.maxops.SetActiveViewportCamera(cam)
            except Exception as e:
                return f"SKIP: {e}"
        return "active"

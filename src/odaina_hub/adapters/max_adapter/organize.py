"""Groups/layers, selection, animation, render and file I/O (ported)."""

from __future__ import annotations

import os

from . import helpers as h


class OrganizeMixin:
    """Real (pymxs) organize / selection / animation / render handlers."""

    # -- groups / layers ----------------------------------------------------
    def create_group(self, a):
        rt = self._rt
        names = a.get("objects", [])
        if not isinstance(names, list) or len(names) < 1:
            return "SKIP"
        objs = [o for o in (h.get_object(rt, n) for n in names) if o is not None]
        if not objs:
            return "SKIP"
        grp = rt.group(objs)
        grp.name = h.safe_name(a.get("name"), "Group")
        return grp.name

    def ungroup(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        rt.explodeGroup(obj)
        return "ungrouped"

    def create_layer(self, a):
        rt = self._rt
        layer = rt.LayerManager.newLayerFromName(h.safe_name(a.get("name"), "Layer"))
        return layer.name

    def move_to_layer(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        layer_name = h.safe_name(a.get("layer"), "Layer")
        layer = rt.LayerManager.getLayerFromName(layer_name)
        if layer is None:
            layer = rt.LayerManager.newLayerFromName(layer_name)
        layer.addNode(obj)
        return "moved"

    def set_layer_visibility(self, a):
        rt = self._rt
        layer = rt.LayerManager.getLayerFromName(h.safe_name(a.get("layer"), ""))
        if layer is None:
            return "SKIP"
        layer.isHidden = bool(a.get("hidden", False))
        return "updated"

    # -- selection + utilities ----------------------------------------------
    def select_objects(self, a):
        rt = self._rt
        names = a.get("objects", [])
        if isinstance(names, str):
            names = [names]
        rt.clearSelection()
        for n in names:
            o = h.get_object(rt, n)
            if o:
                rt.selectMore(o)
        return f"selected {len(names)}"

    def select_by_type(self, a):
        rt = self._rt
        kind = str(a.get("kind", "geometry")).lower()
        rt.clearSelection()
        if kind == "geometry":
            rt.select(rt.Geometry)
        elif kind == "lights":
            rt.select(rt.Light)
        elif kind == "cameras":
            rt.select(rt.Camera)
        elif kind == "shapes":
            rt.select(rt.Shape)
        return "selected"

    def deselect_all(self, a):
        self._rt.clearSelection()
        return "cleared"

    def rename(self, a):
        obj = h.get_object(self._rt, a.get("object"))
        if obj is None:
            return "SKIP"
        obj.name = h.safe_name(a.get("name"), "Object")
        return obj.name

    def delete_object(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        rt.delete(obj)
        return "deleted"

    def duplicate_object(self, a):
        rt = self._rt
        src = h.get_object(rt, a.get("object"))
        if src is None:
            return "SKIP"
        new_obj = rt.copy(src)
        if "location" in a:
            new_obj.pos = h.to_point3(rt, h.vec3(a["location"]))
        if "name" in a:
            new_obj.name = h.safe_name(a["name"])
        return new_obj.name

    def set_visibility(self, a):
        obj = h.get_object(self._rt, a.get("object"))
        if obj is None:
            return "SKIP"
        obj.isHidden = bool(a.get("hidden", False))
        return "updated"

    def set_wirecolor(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        obj.wirecolor = h.to_color(rt, a.get("color", [0.5, 0.5, 0.5]))
        return "updated"

    # -- animation ----------------------------------------------------------
    def set_keyframe(self, a):
        rt = self._rt
        obj = h.get_object(rt, a.get("object"))
        if obj is None:
            return "SKIP"
        frame = int(a.get("frame", 0))
        rt.sliderTime = frame
        if "location" in a:
            obj.pos = h.to_point3(rt, h.vec3(a["location"]))
            rt.setKey(obj.pos.controller, frame)
        if "rotation" in a:
            obj.rotation = h.to_euler_radians(rt, h.vec3(a["rotation"]))
            rt.setKey(obj.rotation.controller, frame)
        if "scale" in a:
            obj.scale = h.to_point3(rt, h.vec3(a["scale"]))
            rt.setKey(obj.scale.controller, frame)
        return f"keyframe at {frame}"

    def set_time_range(self, a):
        rt = self._rt
        rt.animationRange = rt.Interval(int(a.get("start", 0)), int(a.get("end", 100)))
        return "range set"

    def set_current_time(self, a):
        self._rt.sliderTime = int(a.get("frame", 0))
        return "moved"

    # -- render + file I/O + scene ------------------------------------------
    def set_render_engine(self, a):
        rt = self._rt
        engine = str(a.get("engine", "")).lower()
        if engine == "arnold":
            rt.renderers.current = rt.Arnold_Production_Renderer()
        elif engine == "scanline":
            rt.renderers.current = rt.Default_Scanline_Renderer()
        elif engine == "vray":
            rt.renderers.current = rt.V_Ray_Adv()
        return "engine set"

    def set_render_resolution(self, a):
        rt = self._rt
        rt.renderWidth = int(a.get("width", 1920))
        rt.renderHeight = int(a.get("height", 1080))
        return "resolution set"

    def set_render_output(self, a):
        self._rt.rendOutputFilename = str(a.get("path", ""))
        return "output set"

    def render_frame(self, a):
        rt = self._rt
        frame = int(a.get("frame", 0))
        rt.sliderTime = frame
        rt.render(outputwidth=rt.renderWidth, outputheight=rt.renderHeight, vfb=bool(a.get("show_vfb", True)))
        return f"rendered frame {frame}"

    def import_file(self, a):
        rt = self._rt
        path = str(a.get("path", ""))
        if not os.path.exists(path):
            return "SKIP: file not found"
        rt.importFile(path, rt.Name("noPrompt"))
        return "imported"

    def export_file(self, a):
        rt = self._rt
        rt.exportFile(str(a.get("path", "")), rt.Name("noPrompt"), selectedOnly=bool(a.get("selected_only", False)))
        return "exported"

    def save_scene(self, a):
        rt = self._rt
        path = str(a.get("path", ""))
        if not path:
            return "SKIP: no path"
        rt.saveMaxFile(path)
        return "saved"

    def merge_scene(self, a):
        rt = self._rt
        path = str(a.get("path", ""))
        if not os.path.exists(path):
            return "SKIP: file not found"
        rt.mergeMAXFile(path)
        return "merged"

    def set_world_background(self, a):
        self._rt.backgroundColor = h.to_color(self._rt, a.get("color", [0.05, 0.05, 0.05]))
        return "updated"

    def clear_scene(self, a):
        if bool(a.get("keep_objects", False)):
            return "SKIP: keep_objects=True"
        self._rt.resetMaxFile(self._rt.name("noPrompt"))
        return "cleared"

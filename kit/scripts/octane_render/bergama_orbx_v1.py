# -*- coding: utf-8 -*-
"""Bergama: a complete Greyscalegorilla .orbx as a Blender material, nothing taken out and nothing tinted.  v1, 28 Dec 2026
orbx_load(path, tile_m, uv_set)   the maker's whole node tree (colour, roughness, normal, height with displacement, all values); only the UV set and the picture size are set
box_uv(mesh, uv_set)              UVs in metres from the three sides, written into that UV set (1 = first)
check(path, loader)               compares every node, link and value of project.ocs with the nodes in Blender
Route: the add-on's own OctaneOcsMaterialLoader on the unpacked file (no server call, so it cannot disturb a running render); server=True uses the add-on's command "Import ORBX Materials" instead."""
import os, re
from xml.etree import ElementTree as E
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(os.environ.get("BGA_ASSETS") or os.path.join(HERE, "..", "..", "..", "Assets"), "cached", "orbx_unpacked")
IMAGES = ("OctaneRGBImage", "OctaneGreyscaleImage")


def _num(b, i):
    a = b[i]
    if a < 0x80: return a, i + 1
    if a < 0xc0: return (a & 0x3f) << 8 | b[i + 1], i + 2
    if a < 0xe0: return (a & 0x1f) << 16 | b[i + 1] << 8 | b[i + 2], i + 3
    return (a & 0xf) << 24 | b[i + 1] << 16 | b[i + 2] << 8 | b[i + 3], i + 4


def unpack(path, folder=None, log=print):
    """project.ocs and its pictures -> folder; names from the file table of the .orbx, matched by size (method of orbx_unpack.py)"""
    folder = folder or os.path.join(CACHE, re.sub(r"\W+", "_", os.path.splitext(os.path.basename(path))[0]))
    if os.path.isfile(os.path.join(folder, "project.ocs")):
        return folder
    b = open("\\\\?\\" + os.path.abspath(path) if os.name == "nt" else path, "rb").read()
    i, C = b.index(b"\x00?", b.index(b"octane_version")) + 1, []
    while b[i] in (0x3f, 0):
        if b[i] == 0:
            i += 1
            continue
        n, j = _num(b, i + 1)
        C.append((j, n)); i = j + n
    t, T = b[i:], {}
    for m in re.finditer(rb"[\w ./\\()\-&+,]+?\.(?:png|jpg|jpeg|exr|tif|tiff|hdr|ocs)", t, re.I):
        for s in range(m.start(), m.end() - 4):
            if t[s - 2:s - 1] == b">" and t[s - 1] == m.end() - s:
                for k in range(1, 5):
                    if t[s - 3 - k:s - 2 - k] == b"3" and _num(t, s - 2 - k)[1] == s - 2:
                        T[t[s:m.end()].decode().replace("\\", "/")] = _num(t, s - 2 - k)[0]
                break
    S, P, cur = set(T.values()), [], b""
    for j, n in C:
        cur += b[j:j + n]
        if len(cur) in S:
            P.append(cur); cur = b""
    if cur:
        P.append(cur)
    ocs = next(p for p in P if p.startswith(b"<?xml"))
    os.makedirs(os.path.join(folder, "assets"), exist_ok=True)
    for w in sorted({w.replace("\\", "/") for w in re.findall(r"<attr name='filename'[^>]*>([^<]+)</attr>", ocs.decode("utf-8"))}):
        h = [p for p in P if T.get(w) == len(p)]
        if len(h) != 1:
            raise RuntimeError("%s: %d parts fit the picture %s" % (os.path.basename(path), len(h), w))
        open(os.path.join(folder, "assets", os.path.basename(w)), "wb").write(h[0])
    open(os.path.join(folder, "project.ocs"), "wb").write(ocs)      # last: its presence means the folder is complete
    return folder


def _loader(folder):
    from octane.core.ocs_loader import OctaneOcsMaterialLoader
    x = open(os.path.join(folder, "project.ocs"), encoding="utf-8").read()
    r = E.Element("octaneDb")
    E.SubElement(r, "name").text = E.fromstring(x.encode()).find("graph").get("name")
    E.SubElement(r, "content").text = re.sub(r"<\?xml.*?\?>", "", x)
    q = OctaneOcsMaterialLoader(r, folder, False, None, "Orbx")
    q.load()
    if q.material is None:
        raise RuntimeError("no material in " + folder)
    return q


def _server(path):
    old = set(bpy.data.materials)
    bpy.ops.octane.orbx_importer("EXEC_DEFAULT", filepath=path)
    new = [m for m in bpy.data.materials if m not in old]
    if len(new) != 1:
        raise RuntimeError("the add-on's command gave %d materials for %s" % (len(new), path))
    return new[0]


def check(folder, loader):
    """list of differences between project.ocs and the nodes in Blender; values of pins that Blender does not have are named too"""
    out, n, v, li = [], 0, 0, 0
    g = E.parse(os.path.join(folder, "project.ocs")).getroot().find("graph")
    ids, real = loader.node_id_to_blender_node_data, {q.as_pointer() for q in loader.material.node_tree.nodes}      # the loader takes out empty colour space nodes itself: never touch those
    for x in g.iter("node"):
        d = ids.get(x.get("id"))
        if d is None or d.node is None or d.node.as_pointer() not in real:
            continue
        n += 1
        S = {getattr(s, "octane_pin_name", "") or s.name: s for s in d.node.inputs}
        for p in x.findall("pin"):
            s, c, q = S.get(p.get("name")), p.get("connect"), p.find("node")
            if s is None:
                out.append("%s: pin %s is not in Blender" % (x.get("name"), p.get("name")))
            elif c:
                li += 1
                a = ids.get(c)
                if not s.is_linked or a is None or s.links[0].from_node != a.node:
                    out.append("%s: link to %s is lost" % (x.get("name"), p.get("name")))
            elif q is not None and not s.is_linked:
                a = next((a for a in q.findall("attr") if a.get("name") == "value"), None)
                if a is None or not hasattr(s, "default_value"):
                    continue
                w, z = [float(f) for f in a.text.split()], s.default_value
                if isinstance(z, str):                      # a list to choose from: compare the number behind the name
                    z = next((e[-1] for e in getattr(type(s), "items", []) if e[0] == z), None)
                    if z is None:
                        continue
                z = [float(f) for f in z] if hasattr(z, "__len__") else [float(z)]
                v += 1
                if any(abs(a_ - b_) > 1e-4 for a_, b_ in zip(w, z)):
                    out.append("%s: %s is %s, the file says %s" % (x.get("name"), p.get("name"), z, w[:len(z)]))
    return out, "%d nodes, %d links, %d values compared" % (n, li, v)


def small(im, px=2048):
    """a picture above px as a copy of px, kept in cached/render_library_kit/small: at 1 to 2 mm a dot it is still finer than a pixel of our renders, and the 4096 ones filled the 8 GB card (28 Dec)"""
    if im is None or max(im.size) <= px:
        return im
    src = bpy.path.abspath(im.filepath)
    d = os.path.join(os.environ.get("BGA_ASSETS") or os.path.join(os.path.expanduser("~"), "Downloads", "Bergama", "Assets"), "cached", "render_library_kit", "small")
    p = os.path.join(d, os.path.basename(src))
    if not os.path.isfile(p):
        os.makedirs(d, exist_ok=True)
        c = im.copy()
        c.scale(max(1, im.size[0] * px // max(im.size)), max(1, im.size[1] * px // max(im.size)))
        c.filepath_raw, c.file_format = p, "OPEN_EXR" if p.lower().endswith(".exr") else "JPEG" if p.lower().endswith((".jpg", ".jpeg")) else "PNG"
        c.save()
        bpy.data.images.remove(c)
    n = bpy.data.images.load(p, check_existing=True)
    n.colorspace_settings.name = im.colorspace_settings.name
    return n


def towards(nt, hexa, k, path, log):
    """factor per channel that brings the mean of the colour picture to a wanted colour; grain, stains and roughness stay the maker's"""
    lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    i = next((n.image for n in nt.nodes if n.bl_idname in IMAGES and n.image and re.search("basecolor|albedo|diffuse|color", n.image.filepath + n.image.name, re.I)), None)
    if i is None:
        log("FLAG orbx %s: no colour picture found, colour not changed" % os.path.basename(path))
        return None
    a = np.empty(i.size[0] * i.size[1] * 4, np.float32)
    i.pixels.foreach_get(a)
    a = a.reshape(-1, 4)[::37, :3]
    mean = (a if i.is_float else lin(a)).mean(0)
    f = lin(np.array([int(hexa[q:q + 2], 16) / 255 for q in (0, 2, 4)])) * k / np.maximum(mean, .002)
    log("orbx %s: brought to %s x %.2f, factor %s" % (os.path.basename(path), hexa, k, np.round(f, 2).tolist()))
    return tuple(float(q) for q in np.clip(f, .15, 4))


def orbx_load(path, tile_m=None, uv_set=1, server=False, lift=1.0, lod=1024, edit=None, log=print):
    """-> material.  path: the .orbx (or a folder with project.ocs).  tile_m: width of the picture in metres on UVs in metres (box_uv).
    tile_m None: nothing touched, the size comes from the UVs of the mesh (use this one: with a number, colour and relief sat in different places on a wall, 28 Dec).
    uv_set: 1 = first UV layer.  lift: factor on the maker's displacement height (1 = untouched, 0 = no displacement: for bodies that are modelled).
    edit: (r, g, b) factor on the material's own colour picture
    lod: steps of the relief across the picture; the maker's 4096 for 14 materials filled an 8 GB card and the render stood still (28 Dec)"""
    key = "orbx|%s|%.2f|%d|%.3f|%s" % (("%s%02d" % (edit[0], edit[1] * 50) if edit and isinstance(edit[0], str) else "".join("%02d" % (q * 99) for q in edit or ())), lift, uv_set, tile_m or 0, os.path.splitext(os.path.basename(path))[0])
    if key[:63] in bpy.data.materials:
        return bpy.data.materials[key[:63]]
    if server:
        m = _server(path)
    else:
        folder = path if os.path.isdir(path) else unpack(path, log=log)
        q = _loader(folder)
        m = q.material
        lost, n = check(folder, q)
        log("orbx %s: %s, %d differences" % (os.path.basename(path), n, len(lost)))
        for z in lost:
            log("FLAG orbx " + z)
    nt = m.node_tree
    for i in [i for i in nt.nodes if i.bl_idname in IMAGES]:
        if i.image is None:
            log("FLAG orbx %s: picture of %s missing" % (os.path.basename(path), i.name))
        i.image = small(i.image)
        if tile_m is None:                                  # every mapping stays as the maker made it (UV set 1)
            continue
        p = nt.nodes.new("OctaneMeshUVProjection")
        p.inputs["UV set"].default_value = uv_set
        nt.links.new(p.outputs[0], i.inputs["Projection"])
        if tile_m != 1:
            s = nt.nodes.new("OctaneScale")                 # the picture itself grows with the number
            s.inputs["Scale"].default_value = (tile_m, tile_m, 1.0)
            nt.links.new(s.outputs[0], i.inputs["UV transform"])
    for d in [d for d in nt.nodes if d.bl_idname == "OctaneTextureDisplacement"]:
        if not lift:
            nt.nodes.remove(d)
            continue
        d.inputs["Height"].default_value *= lift          # metres
        d.inputs["Level of detail"].default_value = "%dx%d" % (lod, lod)
    if edit and isinstance(edit[0], str):                   # (mean colour, factor): measured on the material's own colour picture
        edit = towards(nt, *edit, path, log)
    if edit:                                                # colour picture x factor, inside the maker's tree: grain, roughness and relief stay
        s = next((s for n in nt.nodes for s in n.inputs if s.is_linked and s.name.lower() in ("base color", "albedo", "albedo color", "diffuse")), None)
        if s is None:
            log("FLAG orbx %s: no colour picture to edit" % os.path.basename(path))
        else:
            k, c, a = nt.nodes.new("OctaneMultiplyTexture"), nt.nodes.new("OctaneRGBColor"), s.links[0].from_socket
            c.a_value = tuple(edit)
            nt.links.new(a, k.inputs["Texture 1"]); nt.links.new(c.outputs[0], k.inputs["Texture 2"]); nt.links.new(k.outputs[0], s)
    m.name = key[:63]
    return m


def box_uv(me, uv_set=2):
    """UVs in metres, each face laid on from the side it looks to; u runs level and v upwards on upright faces"""
    while len(me.uv_layers) < uv_set:
        me.uv_layers.new(name="UV%d" % (len(me.uv_layers) + 1))
    n, k = len(me.polygons), len(me.loops)
    co, vi, no, tot = np.empty(len(me.vertices) * 3, np.float32), np.empty(k, np.int32), np.empty(n * 3, np.float32), np.empty(n, np.int32)
    me.vertices.foreach_get("co", co); me.loops.foreach_get("vertex_index", vi); me.polygons.foreach_get("normal", no); me.polygons.foreach_get("loop_total", tot)
    c, N = co.reshape(-1, 3)[vi], np.repeat(no.reshape(-1, 3), tot, 0)
    ax = np.abs(N).argmax(1)
    u = np.where(ax == 0, c[:, 1] * np.sign(N[:, 0]), np.where(ax == 1, -c[:, 0] * np.sign(N[:, 1]), c[:, 0]))      # not mirrored seen from outside
    v = np.where(ax == 2, c[:, 1], c[:, 2])
    me.uv_layers[uv_set - 1].data.foreach_set("uv", np.stack([u, v], 1).astype(np.float32).ravel())

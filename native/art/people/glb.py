"""A small .glb writer for numpy meshes with a skeleton. Vertices with the same position, normal and UV are merged by `weld`."""
import json, struct
import numpy as np

FLOAT, USHORT, UINT, UBYTE = 5126, 5123, 5125, 5121
SIZE = {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4", 16: "MAT4"}


class Glb:
    def __init__(self):
        self.bin = bytearray()
        self.j = dict(asset=dict(version="2.0", generator="rust-to-riches people"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[],
                      accessors=[], bufferViews=[], buffers=[{}], materials=[])

    def view(self, data, target=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        v = dict(buffer=0, byteOffset=len(self.bin), byteLength=len(data))
        if target:
            v["target"] = target
        self.bin += data
        self.j["bufferViews"].append(v)
        return len(self.j["bufferViews"]) - 1

    def acc(self, a, kind=FLOAT, target=None, bounds=False):
        a = np.asarray(a); a = a.reshape(len(a), -1)
        t = {FLOAT: "<f4", USHORT: "<u2", UINT: "<u4", UBYTE: "u1"}[kind]
        d = dict(bufferView=self.view(a.astype(t).tobytes(), target), componentType=kind, count=len(a), type=SIZE[a.shape[1]])
        if bounds:
            d["min"], d["max"] = a.astype("<f4").min(0).tolist(), a.astype("<f4").max(0).tolist()
        self.j["accessors"].append(d)
        return len(self.j["accessors"]) - 1

    def material(self, name, color=(0.8, 0.8, 0.8, 1), rough=0.8, metal=0.0, two_sided=False):
        self.j["materials"].append(dict(name=name, doubleSided=two_sided, pbrMetallicRoughness=dict(baseColorFactor=list(color), roughnessFactor=rough, metallicFactor=metal)))
        return len(self.j["materials"]) - 1

    def node(self, name, parent=None, t=None, r=None, **more):
        n = dict(name=name, **more)
        if t is not None:
            n["translation"] = [float(x) for x in t]
        if r is not None:
            n["rotation"] = [float(x) for x in r]  # xyzw
        self.j["nodes"].append(n); i = len(self.j["nodes"]) - 1
        (self.j["scenes"][0]["nodes"] if parent is None else self.j["nodes"][parent].setdefault("children", [])).append(i)
        return i

    def skeleton(self, bones, name="skin"):
        """bones: [(name, parent index or -1, global 4x4 rest)]. Returns the skin index. Node order is bone order."""
        first, ids = len(self.j["nodes"]), []
        root = self.node("skeleton")
        for n, p, m in bones:
            l = m if p < 0 else np.linalg.inv(bones[p][2]) @ m
            ids.append(self.node(n, root if p < 0 else ids[p], l[:3, 3], quat(l[:3, :3])))
        inv = np.stack([np.linalg.inv(m).T.reshape(16) for _, _, m in bones])
        self.j.setdefault("skins", []).append(dict(name=name, joints=ids, inverseBindMatrices=self.acc(inv), skeleton=root))
        self.bone_nodes = ids
        return len(self.j["skins"]) - 1

    def mesh(self, name, surfaces, skin=None, parent=None):
        """surfaces: dicts with pos, tri, nrm, uv, optional uv2, tan, col, jnt, wgt, mat, morphs [(name, dpos, dnrm)]."""
        prims, names = [], []
        for s in surfaces:
            a = dict(POSITION=self.acc(s["pos"], target=34962, bounds=True), NORMAL=self.acc(s["nrm"], target=34962))
            for k, q in (("TEXCOORD_0", "uv"), ("TEXCOORD_1", "uv2"), ("TANGENT", "tan"), ("COLOR_0", "col"), ("WEIGHTS_0", "wgt")):
                if s.get(q) is not None:
                    a[k] = self.acc(s[q], target=34962)
            if s.get("jnt") is not None:
                s = dict(s, jnt=np.where(np.asarray(s["wgt"]) > 0, s["jnt"], 0))
                a["JOINTS_0"] = self.acc(s["jnt"], USHORT, 34962)
            p = dict(attributes=a, indices=self.acc(np.asarray(s["tri"]).reshape(-1), UINT, 34963), material=s.get("mat", 0))
            if s.get("morphs"):
                p["targets"] = [dict(POSITION=self.acc(dp, target=34962, bounds=True), NORMAL=self.acc(dn, target=34962)) for _, dp, dn in s["morphs"]]
                names = [m[0] for m in s["morphs"]]
            prims.append(p)
        m = dict(name=name, primitives=prims)
        if names:
            m["extras"], m["weights"] = dict(targetNames=names), [0.0] * len(names)
        self.j["meshes"].append(m)
        return self.node(name, parent, mesh=len(self.j["meshes"]) - 1, **({} if skin is None else dict(skin=skin)))

    def save(self, path):
        while len(self.bin) % 4:
            self.bin.append(0)
        self.j["buffers"][0]["byteLength"] = len(self.bin)
        if not self.j["materials"]:
            self.material("plain")
        js = json.dumps(self.j, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 20 + len(js) + 8 + len(self.bin)))
            f.write(struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(self.bin), 0x004E4942) + self.bin)


def quat(m):
    """3x3 -> xyzw"""
    m = np.asarray(m, float); t = np.trace(m)
    if t > 0:
        s = np.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3
        s = np.sqrt(max(1e-12, m[i, i] - m[j, j] - m[k, k] + 1)) * 2
        q = [0, 0, 0, (m[k, j] - m[j, k]) / s]; q[i], q[j], q[k] = s / 4, (m[j, i] + m[i, j]) / s, (m[k, i] + m[i, k]) / s
    q = np.array(q); return q / np.linalg.norm(q)


def normals(pos, tri):
    """Smooth, weighted by corner angle, so uneven triangles do not tilt it."""
    p = pos[tri]; n = np.zeros_like(pos)
    f = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12)
    for i in range(3):
        a, b = p[:, (i + 1) % 3] - p[:, i], p[:, (i + 2) % 3] - p[:, i]
        c = (a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-12)
        np.add.at(n, tri[:, i], f * np.arccos(np.clip(c, -1, 1))[:, None])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def tangents(pos, nrm, uv, tri):
    p, t = pos[tri], uv[tri]; e1, e2, d1, d2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    r = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; r = np.where(np.abs(r) < 1e-14, 1e-14, r)[:, None]
    T, B = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / r, (e2 * d1[:, :1] - e1 * d2[:, :1]) / r
    area = np.abs(r)
    tt, bb = np.zeros_like(pos), np.zeros_like(pos)
    for i in range(3):
        np.add.at(tt, tri[:, i], T * area); np.add.at(bb, tri[:, i], B * area)
    tt -= nrm * (tt * nrm).sum(1, keepdims=True); tt /= np.maximum(np.linalg.norm(tt, axis=1, keepdims=True), 1e-12)
    w = np.where((np.cross(nrm, tt) * bb).sum(1) < 0, -1.0, 1.0)
    return np.concatenate([tt, -w[:, None]], 1)  # glTF v points down, uv here is already in glTF space


def top4(w):
    """Dense weights -> joints, weights (4 each)."""
    j = np.argsort(-w, axis=1)[:, :4]; x = np.take_along_axis(w, j, 1); x[x < 0.004] = 0
    x /= np.maximum(x.sum(1, keepdims=True), 1e-9); j[x == 0] = 0
    return j, x


def split_uv(fv, ft):
    """Face-varying uv -> one vertex per (position, uv). Returns (vertex source, uv source, new faces)."""
    k = np.stack([fv.reshape(-1), ft.reshape(-1)], 1); u, inv = np.unique(k, axis=0, return_inverse=True)
    return u[:, 0], u[:, 1], inv.reshape(fv.shape)


def tris(q):
    return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]) if q.shape[1] == 4 else q

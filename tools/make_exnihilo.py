#!/usr/bin/env python3
"""Writes the Ex Nihilo port's tables, models and textures from data/exnihilo.json. Usage: python3 tools/make_exnihilo.py

Every texture here is newly drawn. Upstream's artwork is All Rights Reserved: it was not opened, traced or recoloured.
Sieves and wooden crucibles point at Minecraft's own plank and log textures.
"""
import colorsys, json, os, random, zlib
from PIL import Image
from art_helpers import Art, P, ROOT, rot, rough, split, tint, lumps
def second(c):
    """A cooler, darker partner for colours that only define one value."""
    r, g, b = c >> 16, c >> 8 & 255, c & 255
    return int(r * .55) << 16 | int(g * .55) << 8 | min(255, int(b * .62) + 10)
NS = "exnihilosequentia"; M = f"{ROOT}/mods/{NS}"; A = f"{M}/assets/{NS}"; D = json.load(open(f"{ROOT}/data/exnihilo.json"))
C = dict(stone=0x9A9DA6, andesite=0x9BA39C, basalt=0x5E5C66, blackstone=0x453C4E, calcite=0xE6E8E0, deepslate=0x5B5D68, diorite=0xD8DADF, dripstone=0x9A7560, end_stone=0xE6E3A4, granite=0xB47A66, netherrack=0x8E3B3C, tuff=0x7F8577, dust=0xE8DCBC,
         wooden=0xA9824F, bamboo=0xD3BE5C, cherry=0xE7ADB6, bone=0xEFE8CF, copper=0xDE8157, crimson_fungus=0xA62F3F, warped_fungus=0x2FA08F, diamond=0x64E5DC, golden=0xF7CF4B, iron=0xDCDDE2, netherite=0x5A4C52, nether_brick=0x54303A,
         red_nether_brick=0x8A2430, prismarine=0x72B5A2, terracotta=0xB36B4B, string=0xF1ECDD, flint=0x5C5B62, emerald=0x3FD27A)

def js(o, p): f = f"{M}/{p}"; os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(o, open(f, "w"), indent=1)
def png(im, n): f = f"{A}/textures/{n}.png"; os.makedirs(os.path.dirname(f), exist_ok=True); im.save(f, optimize=True)
def dye(draw, c, d=None): a = Art(); draw(a); L = split(a.shrink()); return Image.alpha_composite(Image.alpha_composite(tint(L[0], c), tint(L[1], d or second(c))), L[2])
WOOD = (0x9A713F, 0x5F4224)

def handle(a, x0=5, x1=27): a.poly([(x0, 27), (x1 - 3, 27 - (x1 - 3 - x0)), (x1, 30 - (x1 - x0)), (x0 + 3, 30)], P.lo); a.poly([(x0, 27), (x1 - 3, 27 - (x1 - 3 - x0)), (x1 - 2, 28 - (x1 - 3 - x0)), (x0 + 1, 28)], P.md)
def hammer_head(a): q = lambda p: rot(20, 11, -.785, p); a.poly(q([(-5, -10), (5, -10), (5, 10), (-5, 10)]), P.dk); a.poly(q([(-4, -10), (3, -10), (3, 10), (-4, 10)]), P.md); a.poly(q([(-4, -10), (-1.5, -10), (-1.5, 10), (-4, 10)]), P.hi); a.poly(q([(-5, 6), (5, 6), (5, 10), (-5, 10)]), P.lo); a.poly(q([(-5, -10), (5, -10), (5, -7), (-5, -7)]), P.lo); a.poly(q([(-3.5, -5), (-2.6, -5), (-2.6, 4), (-3.5, 4)]), P.sp)
def crook(a): a.poly([(5, 29), (3, 27), (20, 10), (23, 13)], P.md); a.poly([(5, 29), (4.4, 28.4), (22, 12), (23, 13)], P.lo); a.arc(12, 2, 29, 19, 170, 45, P.md, 3.6); a.arc(12, 2, 29, 19, 200, 300, P.hi, 1.4); a.oval(11, 9, 16, 14, P.lo); a.poly([(6, 25), (17, 14), (18, 15), (7, 26)], P.sp)
def mesh(a):
    a.box(4, 4, 28, 28, P.dk); a.box(5, 5, 27, 27, P.md); a.box(5, 5, 27, 6.5, P.hi)
    for i in range(4):
        for k in range(4): a.d.rectangle([(8 + i * 4.4) * 4, (8 + k * 4.4) * 4, (10.6 + i * 4.4) * 4, (10.6 + k * 4.4) * 4], fill=(0,) * 4)
def pebble(a): lumps(a, ((14, 19, 8, 3), (23, 12, 4.5, 2)))
def seeds(a): [(a.poly(rot(x, y, t, [(-4, 0), (0, -2.6), (4, 0), (0, 2.6)]), P.lo), a.poly(rot(x, y, t, [(-3, -.4), (0, -2), (3, -.4), (0, .8)]), P.hi)) for x, y, t in ((9, 12, .5), (18, 8, -.4), (24, 16, 1.1), (13, 21, -.9), (21, 24, .3), (7, 25, 1.4))]
def spores(a): [(a.oval(x - r, y - r, x + r, y + r, P.lo), a.oval(x - r, y - r, x + r * .5, y + r * .5, P.hi)) for x, y, r in ((9, 10, 3), (19, 7, 2.2), (24, 15, 3.4), (14, 17, 4), (8, 23, 2.4), (20, 25, 3))]
def grub(a): [(a.oval(x - 4.6, y - 4, x + 4.6, y + 5, P.lo), a.oval(x - 4.4, y - 4, x + 3.8, y + 3.4, P.md), a.oval(x - 2.8, y - 3, x + .6, y - .6, P.hi)) for x, y in ((8, 21), (13, 17), (18, 15), (23, 12))]; a.box(24, 10, 25.4, 11.6, P.dk)
def lump(a): a.oval(4, 9, 28, 27, P.dk); a.oval(4, 7, 28, 25, P.md); a.oval(8, 9, 20, 16, P.hi); a.poly([(17, 18), (23, 16), (24, 20), (19, 22)], P.lo); a.oval(10, 10, 14, 12, P.sp)
def larva(a): a.oval(9, 14, 23, 28, P.lo); a.oval(9, 13, 22, 26, P.md); [a.poly(rot(16, 16, t, [(-1.4, -6), (0, -14), (1.4, -6)]), P.hi) for t in (-.9, -.45, 0, .45, .9)]; a.oval(12, 16, 17, 20, P.sp)
def frame(a): a.box(4, 4, 28, 28, P.dk); a.box(5, 5, 27, 27, P.md); a.box(9, 9, 23, 23, P.lo); [a.box(9 + (k % 2) * 2 + i * 5, 10 + k * 4, 12 + (k % 2) * 2 + i * 5, 12.4 + k * 4, P.hi) for k in range(3) for i in range(2 if k % 2 else 3)]
FIX = dict(silkworm=(grub, 0xF0EBD8), cooked_silkworm=(grub, 0xB9793F), mycelium_spores=(spores, 0x9A8397), crimson_nylium_spores=(spores, 0xB03040), warped_nylium_spores=(spores, 0x2BA596), grass_seeds=(seeds, 0x7FB04A), porcelain_clay=(lump, 0xEDEAE6),
           tube_coral_larva=(larva, 0x3D63DE), brain_coral_larva=(larva, 0xDB6BA8), bubble_coral_larva=(larva, 0xB22FC0), fire_coral_larva=(larva, 0xCB3440), horn_coral_larva=(larva, 0xE4D04A), beehive_frame=(frame, 0xD9A441))

def pail(a): a.arc(6, 1, 26, 19, 180, 360, P.lo, 2); a.poly([(4, 9), (28, 9), (24, 29), (8, 29)], P.dk); a.poly([(5.4, 10), (26.6, 10), (23, 28), (9, 28)], P.md); a.poly([(6, 10), (12, 10), (12.6, 28), (9, 28)], P.hi); a.oval(4, 5, 28, 14, P.lo)
def brim(a): a.oval(6.4, 6.4, 25.6, 12.6, P.md); a.oval(9, 7, 17, 10, P.hi)

def item_icon(i):
    base = i["id"].rsplit("_", 1)[0]
    if i["kind"] == "hammer": return Image.alpha_composite(dye(handle, *WOOD), dye(hammer_head, C[base]))
    if i["kind"] == "crook": return dye(crook, C[base])
    if i["kind"] == "mesh": return dye(mesh, C[base])
    if i["kind"] == "bucket": return Image.alpha_composite(dye(pail, 0xD5D7DC), dye(brim, 0x5B2A86 if base.startswith("witch") else 0x1F8FA6))
    if i["kind"] == "pebble": return dye(pebble, C[base])
    return dye(*FIX[i["id"]])

def grains(c, seed, size=2.0):
    """A 16 pixel gravel-like tile that wraps at its edges: light grains with dark gaps."""
    r = random.Random(seed); pts = [(r.random() * 16, r.random() * 16, .8 + r.random() * .5) for _ in range(int(64 / size))]; im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            q = sorted((min(abs(x - a), 16 - abs(x - a)) ** 2 + min(abs(y - b), 16 - abs(y - b)) ** 2, k, a, b) for a, b, k in pts); k = q[0][1] * (.7 if q[1][0] - q[0][0] < 1.4 else 1) * (1.1 if y < q[0][3] else .95)
            im.putpixel((x, y), tuple(max(0, min(255, int((c >> s & 255) * k))) for s in (16, 8, 0)) + (255,))
    return im
def leaves(c, webs):
    r = random.Random(7); im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            v = r.random()
            if v < .17: continue
            k = .62 + .5 * r.random(); im.putpixel((x, y), tuple(int((c >> s & 255) * k) for s in (16, 8, 0)) + (255,))
    for x, y in [(k, (k * w + o) % 16) for w, o in webs for k in range(16)]: im.putpixel((x, y), (244, 242, 232, 255))
    return im
def el(a, b, t, faces=("up", "down", "north", "south", "east", "west")): return {"from": a, "to": b, "faces": {d: {"texture": t} for d in faces}}
def ceramic(c, seed):
    """Smooth fired clay: soft mottling, a lit upper rim and a darker foot."""
    r = random.Random(seed); im = Image.new("RGBA", (16, 16)); soft = [[r.uniform(-.035, .035) for _ in range(5)] for _ in range(5)]
    for y in range(16):
        for x in range(16):
            k = soft[y // 4][x // 4] + soft[(y + 2) // 4][(x + 2) // 4] + r.uniform(-.012, .012) + (1.06 if y in (1, 2) else .86 if y in (0, 15) else .93 if y in (3, 14) else 1 - y * .006); im.putpixel((x, y), tuple(max(0, min(255, int((c >> s & 255) * k))) for s in (16, 8, 0)) + (255,))
    return im
def sift_model(w, fitted, full=False):
    t = {"wood": f"minecraft:block/{w}_planks", "particle": f"minecraft:block/{w}_planks", "mesh": f"{NS}:block/mesh", "load": f"{NS}:block/load"}
    e = [el([x, 0, z], [x + 2, 10, z + 2], "#wood") for x in (0, 14) for z in (0, 14)] + [el([0, 10, 0], [16, 16, 1], "#wood"), el([0, 10, 15], [16, 16, 16], "#wood"), el([0, 10, 1], [1, 16, 15], "#wood"), el([15, 10, 1], [16, 16, 15], "#wood"), el([1, 4, 1], [2, 5, 15], "#wood"), el([14, 4, 1], [15, 5, 15], "#wood")]
    return {"parent": "minecraft:block/block", "textures": t, "elements": e + ([el([1, 11.5, 1], [15, 14, 15], "#load", ("up", "down"))] if full else []) + ([el([1, 11, 1], [15, 11.5, 15], "#mesh", ("up", "down"))] if fitted else [])}
def fluid(m, box, lava): t = "minecraft:block/lava_still" if lava else f"{NS}:block/water"; return {**m, "textures": {**m["textures"], "fluid": t}, "elements": m["elements"] + [el(box[0], box[1], "#fluid", ("up",))]}
def pot_model(t): return {"parent": "minecraft:block/block", "textures": {"side": t, "particle": t}, "elements": [el([x, 0, z], [x + 3, 3, z + 3], "#side") for x in (0, 13) for z in (0, 13)] + [el([0, 3, 0], [16, 5, 16], "#side"), el([0, 5, 0], [16, 16, 2], "#side"), el([0, 5, 14], [16, 16, 16], "#side"), el([0, 5, 2], [2, 16, 14], "#side"), el([14, 5, 2], [16, 16, 14], "#side")]}

def barrel_model(t): return {"parent": "minecraft:block/block", "textures": {"side": t, "particle": t}, "elements": [el([1, 0, 1], [15, 1, 15], "#side"), el([1, 1, 1], [15, 16, 2], "#side"), el([1, 1, 14], [15, 16, 15], "#side"), el([1, 1, 2], [2, 16, 14], "#side"), el([14, 1, 2], [15, 16, 14], "#side"), el([.5, 4, .5], [15.5, 5, 15.5], "#side", ("up", "down", "north", "south", "east", "west")), el([.5, 11, .5], [15.5, 12, 1], "#side"), el([.5, 11, 15], [15.5, 12, 15.5], "#side"), el([.5, 11, 1], [1, 12, 15], "#side"), el([15, 11, 1], [15.5, 12, 15], "#side")]}

def fills(b, m, box):
    for n, lava in (("water", False), ("lava", True)): js(fluid(m, box, lava), f"assets/{NS}/models/block/{b}_{n}.json")
    return {"active=false": {"model": f"{NS}:block/{b}"}, "active=true,lit=false": {"model": f"{NS}:block/{b}_water"}, "active=true,lit=true": {"model": f"{NS}:block/{b}_lava"}}

def main():
    lang = {f"itemGroup.{NS}": "Ex Nihilo: Sequentia"}; pics = []; title = lambda s: " ".join(w.capitalize() for w in s.split("_"))
    for i in D["items"]:
        im = item_icon(i); pics.append(im); png(im, "item/" + i["id"]); lang[f"item.{NS}.{i['id']}"] = i["name"]
        js({"parent": "minecraft:item/" + ("handheld" if i["kind"] in ("hammer", "crook") else "generated"), "textures": {"layer0": f"{NS}:item/{i['id']}"}}, f"assets/{NS}/models/item/{i['id']}.json"); js({"model": {"type": "minecraft:model", "model": f"{NS}:item/{i['id']}"}}, f"assets/{NS}/items/{i['id']}.json")
    m16 = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            if x % 4 == 1 or y % 4 == 1: m16.putpixel((x, y), (242, 236, 220, 255) if (x + y) % 3 else (206, 198, 176, 255))
    png(m16, "block/mesh"); png(grains(0x9C9186, "load"), "block/load"); w16 = ceramic(0x3B6FD8, "water"); png(w16, "block/water")
    for b in D["blocks"]:
        lang[f"block.{NS}.{b}"] = lang[f"item.{NS}.{b}"] = title(b); var = {"": {"model": f"{NS}:block/{b}"}}
        if b.endswith("_sieve"):
            w = b[:-6]; js(sift_model(w, False), f"assets/{NS}/models/block/{b}.json"); js(sift_model(w, True), f"assets/{NS}/models/block/{b}_mesh.json"); js(sift_model(w, True, True), f"assets/{NS}/models/block/{b}_full.json")
            var = {"lit=false": {"model": f"{NS}:block/{b}"}, "active=false,lit=true": {"model": f"{NS}:block/{b}_mesh"}, "active=true,lit=true": {"model": f"{NS}:block/{b}_full"}}
        elif b.endswith("_crucible"):
            w = b[:-9]; t = f"{NS}:block/{b}" if w in ("fired", "unfired") else "minecraft:block/" + ("bamboo_block" if w == "bamboo" else w + ("_stem" if w in ("crimson", "warped") else "_log"))
            if w in ("fired", "unfired"): png(ceramic(0xE4D3BE if w == "fired" else 0xB9B4B0, w), "block/" + b)
            js(pot_model(t), f"assets/{NS}/models/block/{b}.json")
            if w != "unfired": var = fills(b, pot_model(t), ([2, 5, 2], [14, 14, 14]))
        elif b.endswith("_barrel"):
            w = b[:-7]; m = barrel_model("minecraft:block/" + ("stone" if w == "stone" else w + "_planks")); js(m, f"assets/{NS}/models/block/{b}.json"); var = fills(b, m, ([2, 1, 2], [14, 14.5, 14]))
        else:
            if "leaves" in b: im = leaves(0xCDD2B4 if b == "infested_leaves" else 0x9DB27A, ((3, 0), (5, 7), (7, 3)) if b == "infested_leaves" else ((5, 4),))
            else: c = C[b.replace("crushed_", "")]; im = grains(c, b, 1.1 if b == "dust" else 2.0)
            png(im, "block/" + b); js({"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/{b}"}}, f"assets/{NS}/models/block/{b}.json"); pics.append(im.resize((32, 32), 0))
        js({"variants": var}, f"assets/{NS}/blockstates/{b}.json"); js({"model": {"type": "minecraft:model", "model": f"{NS}:block/{b}" + ("_mesh" if b.endswith("_sieve") else "")}}, f"assets/{NS}/items/{b}.json")
        if "leaves" not in b: js({"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{NS}:{b}"}]}]}, f"data/{NS}/loot_table/blocks/{b}.json")
    js(lang, f"assets/{NS}/lang/en_us.json")
    for n, r in D["recipes"].items(): js(r, f"data/{NS}/recipe/{n}.json")
    # Item tags as upstream has them (one quest asks for "any crook"), plus the pack's own "mesh".
    tag = lambda k, v: js({"replace": False, "values": [f"{NS}:{x}" for x in v]}, f"data/{NS}/tags/item/{k}.json")
    for k, kind in (("crook", "crook"), ("hammer", "hammer"), ("pebbles", "pebble")): tag(k, [i["id"] for i in D["items"] if i["kind"] == kind])
    for k, end in (("barrels", "_barrel"), ("crucibles", "_crucible"), ("sieves", "_sieve")): tag(k, [b for b in D["blocks"] if b.endswith(end) and b != "unfired_crucible"])
    tag("mesh", ["string_mesh"])
    for k, v in D["mineable"].items(): js({"replace": False, "values": v}, f"data/{NS}/tags/block/mineable/{k}.json")
    js({"replace": False, "values": [f"{NS}:{b}" for b in D["blocks"] if b.startswith("crushed") or b == "dust"]}, "data/minecraft/tags/block/mineable/shovel.json"); js({"replace": False, "values": [f"{NS}:{b}" for b in D["blocks"] if b.endswith(("_sieve", "_crucible", "_barrel")) and "fired" not in b and b != "stone_barrel"]}, "data/minecraft/tags/block/mineable/axe.json"); js({"replace": False, "values": [f"{NS}:{b}" for b in D["blocks"] if "fired" in b or b == "stone_barrel"]}, "data/minecraft/tags/block/mineable/pickaxe.json")
    q = lambda s: json.dumps(s); bl = lambda v: "true" if v else "false"
    L = [f"namespace {NS}", "", "// Generated by tools/make_exnihilo.py from data/exnihilo.json. Do not edit by hand.", ""]
    def table(fn, ty, rows, doc):
        L.extend([f"/// {doc}", f"pub fn {fn}() -> Vec<{ty}> {{", f"    let v: Vec<{ty}> = Vec.new<{ty}>()"]); L.extend("    " + r for r in rows); L.extend(["    v", "}", ""])
    K = dict(item=0, hammer=1, crook=2, mesh=3, pebble=4, bucket=5); MESH = dict(string=1, flint=2, iron=3, diamond=4, emerald=5, netherite=6)
    table("load_items", "ItemRow", [f'item(mut v, {q(i["id"])}, {K[i["kind"]]}u8, {i["uses"]}u32, {i["tier"]}u8, {q("minecraft:" + i["seed"][0] if i["seed"] else "")}, {q("minecraft:" + i["seed"][1] if i["seed"] else "")})' for i in D["items"]], "Every item that is not a block.")
    kind = lambda b: 1 if b.endswith("_sieve") else 3 if b == "fired_crucible" else 5 if b == "unfired_crucible" else 7 if b == "stone_barrel" else 6 if b.endswith("_barrel") else 2 if b.endswith("_crucible") else 4 if "leaves" in b else 0
    table("load_blocks", "BlockRow", [f"block(mut v, {q(b)}, {kind(b)}u8)" for b in D["blocks"]], "Every block.")
    table("load_crushing", "Pair", [f"pair(mut v, {q(a)}, {q(b)})" for a, b in D["crush"]], "What a hammer turns each block into.")
    table("load_melting", "Melt", [f"melt(mut v, {q(a)}, {bl(t == 'wood')}, {bl(f == 'minecraft:lava')}, {n}i64)" for a, t, f, n in D["melt"]], "What crucibles melt.")
    table("load_heat", "Heat", [f"heat(mut v, {q(a)}, {bl(l)}, {n}i64)" for a, l, n in D["heat"]], "Heat given by the block under a crucible.")
    table("load_sifting", "Sift", [f"sift(mut v, {q(a)}, {MESH[m]}u8, {bl(w)}, {q(r)}, {c}u64)" for a, m, w, r, c in D["sift"]], "Sieve results. Chances are out of 10000.")
    open(f"{M}/tables_gen.blood", "w").write("\n".join(L))
    w = 16; sh = Image.new("RGBA", (w * 72, -(-len(pics) // w) * 72), (139, 139, 139, 255))
    for n, im in enumerate(pics): b = im.convert("RGBA").resize((64, 64), 0); sh.paste(b, (n % w * 72 + 4, n // w * 72 + 4), b)
    sh.save(f"{ROOT}/docs/exnihilo_textures.png"); print(len(pics), "textures drawn")

if __name__ == "__main__": main()

#!/usr/bin/env python3
"""Reads Ex Nihilo: Sequentia's ids, numbers and recipes, plus Star Technology's changes to them, into data/exnihilo.json.

Usage: python3 -I tools/extract_exnihilo.py <ExNihiloSequentia, branch 1.20> <Star-Technology>
Sources are read as text, never run. Artwork is All Rights Reserved upstream and is never opened.
Left out because Star Technology removes them: dolls, end cake, mechanical blocks, metal pieces, and every mesh recipe but string.
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NS = "exnihilosequentia"
TAGS = {"forge:rods/wooden": "minecraft:stick", "forge:rods": "minecraft:stick", "forge:string": "minecraft:string", "forge:bones": "minecraft:bone", "forge:clay": "minecraft:clay_ball", "forge:gems/diamond": "minecraft:diamond",
        "forge:gems/emerald": "minecraft:emerald", "forge:ingots/iron": "minecraft:iron_ingot", "forge:ingots/gold": "minecraft:gold_ingot", "forge:ingots/copper": "minecraft:copper_ingot", "forge:ingots/nether_brick": "minecraft:nether_brick",
        "forge:ingots/brick": "minecraft:brick", "forge:nuggets/iron": "minecraft:iron_nugget", "forge:nuggets/gold": "minecraft:gold_nugget", "forge:nuggets/copper": "minecraft:copper_nugget", "forge:raw_materials/gold": "minecraft:raw_gold", "forge:stone": "minecraft:stone"}

def main(up, start):
    j = f"{up}/src/main/java/novamachina/exnihilosequentia"; r = f"{up}/src/generated/resources/data"; load = lambda p: json.load(open(p))
    toml = dict(re.findall(r"(?m)^\s*(\w+)\s*=\s*([\d.]+|true|false)\s*$", open(f"{start}/config/exnihilosequentia-common.toml").read()))
    src = re.sub(r"\s+", " ", open(f"{j}/world/item/EXNItems.java").read()); items = []
    for m in re.finditer(r"> (\w+) = (.*?);", src):
        q = re.findall(r'"([^"]+)"', m[2])
        if len(q) < 2 or "doll" in q[1] or q[1].endswith("_bucket"): continue
        k, d = m[1].split("_")[0], re.search(r"Config\.get(\w+?)(Durability|Value)\(", m[2]); kind = dict(CROOK="crook", HAMMER="hammer", MESH="mesh", PEBBLE="pebble").get(k, "item")
        use = 0
        if d and kind in ("crook", "hammer"): use = int(toml[d[1][0].lower() + d[1][1:] + "Value"])
        tier = re.search(r"Tiers\.(\w+)", m[2])
        items.append(dict(id=q[1], name=q[0], kind=kind, uses=use, tier=("WOOD", "STONE", "IRON", "DIAMOND", "NETHERITE").index(tier[1]) if tier else 0, seed=[x.lower() for x in re.findall(r"Blocks\.(\w+)", m[2])]))
    # These two hold what Star Technology's barrels make. The fluids themselves are not in the world yet.
    items += [dict(id=f"{x}_water_bucket", name=f"{x.capitalize()} Water Bucket", kind="bucket", uses=0, tier=0, seed=[]) for x in ("witch", "sea")]
    ing = lambda v: v["item"] if "item" in v else TAGS.get(v["tag"], "#" + v["tag"])
    crush = [[x["input"]["item"], (x["results"][0].get("item") or x["results"][0])["id"]] for x in (load(f"{r}/{NS}/recipes/crushing/{f}") for f in sorted(os.listdir(f"{r}/{NS}/recipes/crushing")))]
    melt = [[ing(x["input"]), x["crucibleType"], x["fluidResult"]["FluidName"], x["fluidResult"]["Amount"]] for x in (load(f"{r}/{NS}/recipes/melting/{f}") for f in sorted(os.listdir(f"{r}/{NS}/recipes/melting")))]
    heat = [[x["block"], (x.get("state") or {}).get("lit") == "true", x["amount"]] for x in (load(f"{r}/{NS}/recipes/heat/{f}") for f in sorted(os.listdir(f"{r}/{NS}/recipes/heat")))]
    gone = {"#forge:gravel", "minecraft:gravel", "#minecraft:sand", "minecraft:sand", "minecraft:soul_sand", "minecraft:dirt", "minecraft:mud"} | {f"{NS}:{x}" for x in ("crushed_netherrack", "dust", "crushed_end_stone")}
    sift = []
    for f in sorted(os.listdir(f"{r}/{NS}/recipes/sifting")):
        x = load(f"{r}/{NS}/recipes/sifting/{f}"); a = ing(x["input"])
        if a not in gone: sift += [[a, y["mesh"], bool(x["waterlogged"]), x["result"]["id"], round(y["chance"] * 10000)] for y in x["rolls"]]
    s = open(f"{start}/kubejs/server_scripts/additions/progression/early_game/sieving.js").read(); s = re.sub(r"(?m)^\s*//.*$", "", re.sub(r"/\*.*?\*/", "", s, flags=re.S))
    csi = dict(re.findall(r"(\w+): '([\w:]+)'", s[:s.index("SIEVING_RECIPE_HANDLER")])); mesh, wet, a = "string", False, None
    for m in re.finditer(r"\.mesh\('(\w+)'\)|\.waterlogged\((\w+)\)|\.input\(csi\.(\w+)\)|\badd\(\s*'([\w:]+)',\s*([\d.]+)\)", s[s.index("SIEVING_RECIPE_HANDLER.mesh('string')"):]):
        if m[1]: mesh = m[1]
        elif m[2]: wet = m[2] == "true"
        elif m[3]: a = csi[m[3]]
        else: sift.append([a, mesh, wet, m[4], round(float(m[5]) * 10000)])
    ids = {f"{NS}:{i['id']}" for i in items}; rec = {}
    blocks = re.findall(r'"([a-z_]+)"', open(f"{j}/world/level/block/EXNBlocks.java").read()); blocks = [b for b in dict.fromkeys(blocks) if b not in ("end_cake", "witch_water", "sea_water", "barrel", "crucible", "sieve")]
    ids |= {f"{NS}:{b}" for b in blocks}
    for d in (f"{r}/{NS}/recipes", f"{r}/minecraft/recipes"):
        for f in sorted(os.listdir(d)):
            if not f.endswith(".json"): continue
            x = load(f"{d}/{f}"); t = x["type"].split(":")[1]; out = x.get("result"); out = out if isinstance(out, dict) else {"item": out}
            if t not in ("crafting_shaped", "crafting_shapeless", "smelting", "blasting", "smoking", "campfire_cooking"): continue
            o = out.get("item") or out.get("id"); n = f[:-5].replace("ens_", "")
            if (o.startswith(NS) and o not in ids) or (o.endswith("_mesh") and not o.endswith("string_mesh")) or n in ("ancient_debris",): continue
            y = {"type": "minecraft:" + t, "category": "misc"}
            if t == "crafting_shaped": y.update(pattern=x["pattern"], key={k: ing(v) for k, v in x["key"].items()})
            elif t == "crafting_shapeless": y["ingredients"] = [ing(v) for v in x["ingredients"]]
            else: y.update(ingredient=ing(x["ingredient"]), experience=x.get("experience", 0), cookingtime=x.get("cookingtime", 200))
            use = json.dumps(y)
            if any(i not in ids for i in re.findall(NS + r":\w+", use)) or "forge:" in use: print("skipped", n, re.findall(r"#?forge:[\w/]+|" + NS + r":\w+", use)[:3]); continue
            y["result"] = {"id": o, "count": out.get("count", 1)}; rec[n] = y
    cfg = {k: float(toml[k]) for k in ("maxSieveClicks", "sieveRange", "maxBonusStringCount", "minStringCount", "vanillaDropSimulateCount", "ticksBetweenMelts", "crucibleNumberOfBuckets", "woodHeatRate", "secondsToTransformLeaves", "ticksBetweenSpreadAttempt", "spreadChance")}
    mine = {k: load(f"{r}/{NS}/tags/blocks/mineable/{k}.json")["values"] for k in ("hammer", "crook")}
    json.dump(dict(mineable=mine, items=items, blocks=blocks, crush=crush, melt=melt, heat=heat, sift=sift, recipes=rec, config=cfg), open(f"{ROOT}/data/exnihilo.json", "w"), indent=0, sort_keys=True)
    print(len(items), "items,", len(blocks), "blocks,", len(crush), "crushing,", len(melt), "melting,", len(heat), "heat,", len(sift), "sifting rolls,", len(rec), "recipes"); print(blocks)

if __name__ == "__main__": main(*sys.argv[1:3])

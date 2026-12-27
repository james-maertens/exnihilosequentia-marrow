#!/usr/bin/env python3
"""Writes the Ex Nihilo port's game scenarios (mods/exnihilosequentia/tests/e2e/*.json) for `marrow mc-driver`.

Usage: python3 tools/make_exnihilo_scenarios.py
A passing run only means the steps ran. Compare the `ST_` lines the server said with the `expect` list in each file.
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NS = "exnihilosequentia:"
step = lambda phase, path, body: {"phase": phase, "method": "POST", "path": path, "body": body}
act = lambda **b: step("play", "/act", b)
wait = lambda n: step("play", "/wait", {"frames": n})
shot = lambda n: {"phase": "play", "method": "GET", "path": "/screenshot?stage=final", "save": n + ".png", "non_blank": True}
cmd = lambda t: act(type="cmd", text="/" + t)
hold = lambda item, n=1: [cmd("clear @p"), cmd(f"item replace entity @p hotbar.0 with {item} {n}"), act(type="select_hotbar", slot=0), wait(20)]
empty = lambda: [cmd("clear @p"), act(type="select_hotbar", slot=0), wait(20)]
use = lambda x, y, z, sneak=False: [act(type="interact", pos=[x, y, z], face="north", hit_uv=[.5, .5], sneak=sneak), wait(18)]
dig = lambda x, y, z, t=60: [act(type="dig", pos=[x, y, z], face="north", expected_ticks=t), wait(60 + t * 3)]
JOIN = [step("boot", "/wait", {"splash_done": True, "timeout_ms": 90000}), step("join", "/wait", {"state_eq": {"field": "in_world", "value": True}, "timeout_ms": 90000}), wait(300)]
QUIT = [wait(30), {"phase": "end", "method": "GET", "path": "/logs?since=0"}, {"phase": "end", "method": "GET", "path": "/state"}, {**step("quit", "/act", {"type": "quit"}), "expect_exit_code": 0, "max_exit_ms": 20000}]
STAGE = [cmd("gamemode survival @p"), cmd("gamerule random_tick_speed 0"), cmd("fill -5 63 -5 5 63 5 minecraft:smooth_stone"), cmd("fill -5 64 -5 5 69 5 minecraft:air"), act(type="teleport", pos=[.5, 64, .5], yaw=0, pitch=35, dim=0), wait(40)]
marks = []

def got(item, mark):
    """Says the mark when the item is lying around or already picked up."""
    marks.append(mark); item = item if ":" in item else NS + item
    return [wait(40), cmd(f"execute if items entity @p container.* {item} run say ST_{mark}"), cmd(f"execute if items entity @e[type=item] contents {item} run say ST_{mark}")]
def block(x, y, z, b, mark): marks.append(mark); return [wait(40), cmd(f"execute if block {x} {y} {z} {b} run say ST_{mark}")]
def tidy(): return [cmd("kill @e[type=item]"), cmd("clear @p"), wait(20)]

def write(name, title, steps, again=None, stage=True, mods=("exnihilosequentia",), preset="superflat", home="exnihilosequentia"):
    flat = lambda v: [y for x in v for y in (flat(x) if isinstance(x, list) else [x])]
    s = dict(version=1, id="exnihilo_" + name, title=title, description=title, java_version=25, mods=list(mods), mc_versions=["26.4.1"], seed="0x6D6172726F77", seed_u64=120265299357559, viewport=[1280, 720], gui_scale=2, timeout_ms=120000,
             world=dict(name="marrow_" + name, preset=preset, time=6000, weather="clear", difficulty="peaceful", mode="survival", cheats=True), env={"ALSOFT_DRIVERS": "null"}, forbidden_log_patterns=[], expect=sorted(set("ST_" + m for m in marks if not m.startswith("BAD_"))), forbidden=sorted(set("ST_" + m for m in marks if m.startswith("BAD_"))),
             options=dict(tutorialStep="none", narrator=0, soundCategory_master=0, guiScale=2, overrideWidth=1280, overrideHeight=720, pauseOnLostFocus=False), steps=flat([JOIN, STAGE if stage else [], steps, QUIT]),
             assertions=[dict(type="state_eq", field=f, value=v) for f, v in (("in_world", True), ("trap_count", 0), ("quarantined_count", 0))])
    if again: s.update(relaunch={"world": "marrow_" + name}, reload_steps=flat([JOIN, again, QUIT]))
    if not os.path.isdir(f"{ROOT}/mods/{home}"): home = "exnihilosequentia"  # standalone checkout: the core-mod scenario lives with the core mod
    d = f"{ROOT}/mods/{home}/tests/e2e"; os.makedirs(d, exist_ok=True); json.dump(s, open(f"{d}/{name}.json", "w"), indent=1); marks.clear()

chain = [("minecraft:stone", "minecraft:cobblestone"), ("minecraft:cobblestone", "minecraft:gravel"), ("minecraft:gravel", "minecraft:sand"), ("minecraft:sand", "dust"), ("minecraft:andesite", "crushed_andesite")]
write("tools", "Hammers, crooks, silkworms, seeds, pebbles and falling blocks", [
    [[cmd(f"setblock 0 64 2 {a}"), hold(NS + "diamond_hammer"), dig(0, 64, 2, 40), got(b, "HAMMER_" + b.split(":")[-1].upper()), tidy()] for a, b in chain],
    [cmd("setblock 0 64 2 minecraft:cobblestone"), hold(NS + "diamond_hammer"), dig(0, 64, 2, 40)], got(NS + "diamond_hammer[damage=1]", "HAMMER_WORN"), got("minecraft:cobblestone", "BAD_BOTH_DROPS"), tidy(),
    [cmd(f"setblock 0 64 2 {NS}infested_leaves"), hold(NS + "wooden_crook"), dig(0, 64, 2, 20)], got("minecraft:string", "CROOK_STRING"), got(NS + "wooden_crook[damage=1]", "CROOK_WORN"), got("#exnihilosequentia:crook", "CROOK_TAG"), tidy(),
    [cmd("setblock 0 64 2 minecraft:grass_block"), empty(), [use(0, 64, 2, True) for _ in range(6)], shot("a_pebbles")], got("stone_pebble", "PEBBLE"), tidy(),
    [cmd("setblock 0 64 2 minecraft:dirt"), hold(NS + "grass_seeds", 2), use(0, 64, 2)], block(0, 64, 2, "minecraft:grass_block", "SEEDS"), got(NS + "grass_seeds[count=1]", "SEED_USED"), tidy(),
    [cmd("fill 0 64 2 2 65 3 minecraft:oak_leaves[persistent=true]"), hold(NS + "silkworm"), use(0, 64, 2)], block(0, 64, 2, NS + "infesting_leaves", "INFESTING"),
    [cmd("tick sprint 230"), wait(120)], block(0, 64, 2, NS + "infested_leaves", "INFESTED"), [cmd("tick sprint 3000"), wait(300)], block(1, 64, 2, NS + "infested_leaves", "SPREAD"), shot("b_leaves"),
    [cmd(f"setblock -2 67 3 {NS}crushed_granite"), wait(80)], block(-2, 64, 3, NS + "crushed_granite", "FALLS")])
load = lambda x, n: [use(x, 64, 2) for _ in range(n)]
write("sieve", "Sieve: mesh, sifting, teamwork, water, mesh removal and a restart", [
    [cmd("fill -4 63 2 4 63 2 minecraft:smooth_stone"), hold(NS + "oak_sieve", 2), act(type="place", pos=[0, 63, 2], face="up", hit_uv=[.5, .5], sneak=False, hotbar_slot=0), wait(40)], block(0, 64, 2, NS + "oak_sieve[lit=false]", "PLACED"),
    [hold("minecraft:gravel", 4), use(0, 64, 2)], got("minecraft:gravel[count=4]", "NO_MESH_NO_SIFT"), [hold(NS + "string_mesh", 2), use(0, 64, 2)], block(0, 64, 2, NS + "oak_sieve[lit=true]", "MESH_IN"), got(NS + "string_mesh[count=1]", "MESH_USED"), shot("a_mesh"),
    [cmd(f"setblock 1 64 2 {NS}birch_sieve"), hold(NS + "string_mesh"), use(1, 64, 2)], [hold("minecraft:gravel", 16), use(0, 64, 2)], got("minecraft:gravel[count=14]", "BOTH_FILLED"), block(1, 64, 2, NS + "birch_sieve[active=true,lit=true]", "SHOWS_LOAD"), load(0, 45), shot("b_sifted"),
    got("minecraft:gravel[count=14]", "BAD_NEVER_REFILLED"), block(0, 64, 1, "minecraft:gravel", "BAD_GRAVEL_PLACED"), tidy(), [hold("minecraft:coarse_dirt", 6), use(0, 64, 2, False), [use(0, 64, 2) for _ in range(36)]], got("minecraft:dirt", "COARSE_DIRT_GIVES_DIRT"),
    [cmd("execute if entity @e[type=item] run say ST_SIFTED_SOMETHING"), cmd("say done"), marks.append("SIFTED_SOMETHING") or [], tidy()],
    [cmd("fill -5 64 -5 5 64 5 minecraft:gravel replace minecraft:gravel"), cmd("fill 0 64 2 1 64 2 minecraft:air"), cmd(f"setblock 0 64 2 {NS}oak_sieve[lit=false,waterlogged=true]"), wait(20)],
    [hold(NS + "string_mesh"), use(0, 64, 2)], block(0, 64, 2, NS + "oak_sieve[lit=true,waterlogged=true]", "WET_MESH"), [hold("minecraft:sand", 8), use(0, 64, 2)], got("minecraft:sand[count=7]", "WET_FILLED"), shot("c_wet"),
    [cmd("setblock 0 64 2 minecraft:air"), cmd("fill -5 64 -5 5 64 5 minecraft:air replace minecraft:water"), tidy(), cmd(f"setblock 0 64 2 {NS}oak_sieve"), hold(NS + "string_mesh"), use(0, 64, 2), empty(), use(0, 64, 2, True)], got("string_mesh", "MESH_OUT"), block(0, 64, 2, NS + "oak_sieve[lit=false]", "MESH_GONE"), tidy(),
    [cmd("setblock 1 64 2 minecraft:air"), hold(NS + "string_mesh"), use(0, 64, 2), hold("minecraft:gravel"), use(0, 64, 2), use(0, 64, 2), tidy()]],
    [[cmd("clear @p"), hold("minecraft:diamond_axe"), dig(0, 64, 2, 30)], got("string_mesh", "RELOAD_MESH"), got("minecraft:gravel", "RELOAD_GRAVEL"), got("oak_sieve", "RELOAD_SIEVE")])
fill4 = lambda x, item: [hold(item, 9), [use(x, 64, 2) for _ in range(9)]]
write("fluids", "Crucibles and barrels", [
    [cmd("setblock 0 63 2 minecraft:campfire[lit=true]"), cmd(f"setblock 0 64 2 {NS}oak_crucible"), cmd("setblock 2 63 2 minecraft:lava"), cmd(f"setblock 2 64 2 {NS}fired_crucible"), cmd(f"setblock -2 64 2 {NS}oak_barrel"), cmd(f"setblock -1 64 3 {NS}stone_barrel"), cmd(f"setblock 1 64 3 {NS}unfired_crucible"), wait(20), shot("a_all")],
    fill4(0, "minecraft:oak_leaves"), got("minecraft:oak_leaves[count=4]", "ONE_MELTS_FOUR_WAIT"), [hold("minecraft:cobblestone", 5), use(0, 64, 2)], got("minecraft:cobblestone[count=5]", "WOOD_REFUSES_STONE"), fill4(2, "minecraft:cobblestone"), [hold("minecraft:bucket"), use(0, 64, 2)], got("minecraft:bucket", "NOT_READY"),
    [cmd("tick sprint 12000"), [wait(150) for _ in range(6)]], block(0, 64, 2, NS + "oak_crucible[active=true,lit=false]", "SHOWS_WATER"), block(2, 64, 2, NS + "fired_crucible[active=true,lit=true]", "SHOWS_LAVA"), shot("b_full"), [hold("minecraft:bucket"), use(0, 64, 2)], got("minecraft:water_bucket", "WATER"), [hold("minecraft:bucket"), use(2, 64, 2)], got("minecraft:lava_bucket", "LAVA"),
    [use(-2, 64, 2)], got("minecraft:lava_bucket", "WOOD_REFUSES_LAVA"), [use(-1, 64, 3)], got("minecraft:bucket", "STONE_TAKES_LAVA"), [cmd("weather rain"), wait(60), cmd("tick sprint 900"), wait(200)], [hold("minecraft:bucket"), use(-2, 64, 2)], got("minecraft:water_bucket", "RAIN"), block(0, 64, 2, NS + "oak_crucible[active=false]", "EMPTY_AGAIN"), shot("c_end")])
def craft(slots, out, mark, n=0):
    return [cmd("setblock 3 65 3 minecraft:crafter[orientation=up_north]"), [cmd(f"item replace block 3 65 3 container.{i} with {v if ':' in v else NS + v}") for i, v in slots.items()], cmd("setblock 3 65 4 minecraft:redstone_block"), wait(60), got(out, mark), cmd("setblock 3 65 4 minecraft:air"), cmd("setblock 3 65 3 minecraft:air"), wait(20), tidy()]
P, S, L = "minecraft:oak_planks", "minecraft:stick", "minecraft:oak_log"
write("recipes", "Recipes made by a crafter", [cmd("setblock 3 64 3 minecraft:stone"),
    craft({0: P, 2: P, 3: P, 4: "minecraft:oak_slab", 5: P, 6: S, 8: S}, "oak_sieve", "SIEVE"), craft({i: "minecraft:string" for i in range(9)}, "string_mesh", "MESH"), craft({0: L, 2: L, 3: L, 4: "minecraft:oak_slab", 5: L, 6: S, 8: S}, "oak_crucible", "CRUCIBLE"),
    craft({1: "minecraft:cobblestone", 4: S, 5: "minecraft:cobblestone", 6: S}, "stone_hammer", "HAMMER"), craft({0: "minecraft:clay_ball", 1: "minecraft:bone_meal"}, "porcelain_clay", "PORCELAIN"), craft({i: "stone_pebble" for i in (0, 1, 3, 4)}, "minecraft:cobblestone", "COBBLE")])
WB = "woodenbucket:wooden_"
write("wooden_bucket", "First water without iron: a wooden bucket with crucibles and barrels", [cmd("setblock 3 64 3 minecraft:stone"), craft({0: L, 2: L, 4: L}, WB + "bucket", "BUCKET_CRAFTED"),
    [cmd("setblock 0 63 2 minecraft:campfire[lit=true]"), cmd(f"setblock 0 64 2 {NS}oak_crucible"), cmd(f"setblock -2 64 2 {NS}oak_barrel"), cmd(f"setblock 2 64 2 {NS}stone_barrel"), wait(20)],
    [hold("minecraft:oak_leaves", 9), [use(0, 64, 2) for _ in range(9)]], [cmd("tick sprint 8000"), [wait(150) for _ in range(5)]], block(0, 64, 2, NS + "oak_crucible[active=true]", "CRUCIBLE_FULL"),
    [hold(WB + "bucket"), use(0, 64, 2)], got(WB + "water_bucket", "WATER_IN_WOOD"), shot("a_water"), block(0, 64, 2, NS + "oak_crucible[active=false]", "CRUCIBLE_EMPTIED"), block(0, 64, 1, "minecraft:water", "BAD_WATER_SPILLED"),
    [use(-2, 64, 2)], got(WB + "bucket[damage=1]", "EMPTIED_ONE_USE"), block(-2, 64, 2, NS + "oak_barrel[active=true]", "BARREL_FULL"), block(-2, 64, 1, "minecraft:water", "BAD_WATER_SPILLED"),
    [use(-2, 64, 2)], got(WB + "water_bucket[damage=1]", "WEAR_KEPT"), [hold(WB + "lava_bucket"), use(-2, 64, 2)], got(WB + "lava_bucket", "WOOD_REFUSES_LAVA"), block(-2, 64, 1, "minecraft:lava", "BAD_LAVA_SPILLED"),
    [use(2, 64, 2)], block(2, 64, 2, NS + "stone_barrel[active=true,lit=true]", "STONE_TAKES_LAVA"), marks.append("LAVA_BURNS_BUCKET") or [cmd("execute unless items entity @p container.* * run say ST_LAVA_BURNS_BUCKET")], shot("b_end")],
    mods=("exnihilosequentia", "woodenbucket"))
ORE = [got(f"gtceu:crushed_{m}_ore", "ORE_" + m.upper()) for m in ("iron", "copper", "tin")]
write("ores", "Sifting gravel with the core mod loaded gives its ores", [cmd("fill -4 63 2 4 63 2 minecraft:smooth_stone"), [[cmd(f"setblock {x} 64 2 {NS}oak_sieve"), hold(NS + "string_mesh"), use(x, 64, 2)] for x in (-1, 0, 1)], hold("minecraft:gravel", 64), [use(0, 64, 2) for _ in range(60)], shot("a_ores"), ORE, block(0, 64, 1, "minecraft:gravel", "BAD_GRAVEL_PLACED")], mods=("startechnology", "exnihilosequentia"))
def solid_below(tag):
    marks.append(tag)
    return cmd(f"execute at @p unless block ~ ~-1 ~ minecraft:air run say ST_{tag}")
rel = lambda v: "~" if v == 0 else "~" + str(v)
def at(tag, dx, dy, dz, block_name, mark):
    marks.append(tag + mark)
    return cmd(f"execute at @p if block {rel(dx)} {rel(dy)} {rel(dz)} {block_name} run say ST_{tag}{mark}")
def island(tag):
    """Checks the classic Skyblock v2.1 main island (no chest, no bedrock) around the player's spawn block."""
    leaf = "minecraft:oak_leaves[persistent=true]"
    return [at(tag, 0, -1, 0, "minecraft:grass_block", "GRASS"), at(tag, 0, 0, 0, "minecraft:air", "AIR_FEET"), at(tag, 0, 1, 0, "minecraft:air", "AIR_HEAD"),
            at(tag, 2, -1, -4, "minecraft:dirt", "TRUNK_DIRT"), at(tag, 2, 0, -4, "minecraft:oak_log", "LOG_LOW"), at(tag, 2, 5, -4, "minecraft:oak_log", "LOG_TOP"),
            at(tag, 2, 6, -4, leaf, "LEAF_TOP"), at(tag, 0, 3, -5, leaf, "LEAVES"),
            at(tag, -3, -1, -4, "minecraft:air", "CORNER_AIR"), at(tag, -3, 6, -4, "minecraft:air", "SKY"),
            at(tag, -1, -3, -1, "minecraft:dirt", "BOTTOM"), at(tag, -1, -4, -1, "minecraft:air", "BELOW"), at(tag, -3, -1, 1, "minecraft:grass_block", "ARM")]
def probe(tag, dx, dy, dz, mark):
    """Says the mark when the block `dx, dy, dz` from the player's feet (65 in a void world) is air."""
    marks.append(tag + mark)
    return cmd(f"execute at @p positioned {rel(dx)} {rel(dy)} {rel(dz)} if block ~ ~ ~ minecraft:air run say ST_{tag}{mark}")
def at_height(tag, y, mark):
    marks.append(tag + mark)
    return cmd(f"execute at @p if entity @s[y={y},dy=0] run say ST_{tag}{mark}")
def void_checks(tag):
    """Probes in a new overworld: the island sits at y 64 and there is no terrain anywhere around it.
    Terrain would be solid stone at y 0 and y 32, so those probes fail unless the world really is empty."""
    return [at(tag, 0, -10, 0, "minecraft:air", "SKY_BELOW"), at(tag, 0, -129, 0, "minecraft:air", "WORLD_BOTTOM_AIR"),
            probe(tag, 48, -65, 48, "EMPTY_A"), probe(tag, -48, -65, -48, "EMPTY_B"), probe(tag, 48, -65, -48, "EMPTY_C"),
            probe(tag, -48, -65, 48, "EMPTY_D"), probe(tag, 0, -65, 0, "EMPTY_E"), probe(tag, 20, -33, 20, "EMPTY_F"),
            probe(tag, 48, -1, 48, "EMPTY_G"), at_height(tag, 65, "AT_64")]
write("island_void", "Classic Skyblock start island in an empty world (needs --world)", [wait(120), shot("a_island"), solid_below("ISLAND"), island("ISLAND_")], [solid_below("ISLAND_AGAIN"), shot("b_again")], stage=False)
write("island_world", "Classic Skyblock start island in a new, empty overworld", [wait(120), shot("a_island"), solid_below("ISLAND_W"), island("ISLAND_W_"), void_checks("ISLAND_W_")],
      [solid_below("ISLAND_W_AGAIN"), island("ISLAND_W_"), void_checks("ISLAND_W_")], stage=False, preset="default")

# Star Technology's own barrels live in the core mod. They are here because they need this port and the bucket.
click = lambda i: [act(type="click", id="mod:startechnology/stb:" + i), wait(40)]
close = lambda: [act(type="key", key="escape"), wait(30)]
place = lambda x, b: [hold(b), act(type="place", pos=[x, 63, 2], face="up", hit_uv=[.5, .5], sneak=False, hotbar_slot=0), wait(40)]
CORE = ("startechnology", "exnihilosequentia", "woodenbucket")
SL, WS, ST = "minecraft:stripped_oak_log", "minecraft:oak_slab", "minecraft:stone_slab"
write("barrels", "Star Technology's wooden and stone barrels: crafting, clicks, screen, recipes and a restart", [cmd("setblock 3 64 3 minecraft:stone"),
    craft({0: SL, 1: WS, 2: SL, 3: SL, 4: WB + "bucket", 5: SL, 6: SL, 7: WS, 8: SL}, "gtceu:barrel", "CRAFT_WOOD"),
    craft({0: "minecraft:stone", 1: ST, 2: "minecraft:granite", 3: "minecraft:stone", 4: "minecraft:bucket", 5: "minecraft:stone", 6: "minecraft:stone", 7: ST, 8: "minecraft:stone"}, "gtceu:stone_barrel", "CRAFT_STONE"),
    [place(-2, "gtceu:stone_barrel"), place(-1, "gtceu:barrel"), place(0, "gtceu:barrel"), place(1, "gtceu:stone_barrel")], block(0, 64, 2, "gtceu:barrel", "PLACED"), block(-2, 64, 2, "gtceu:stone_barrel", "PLACED_STONE"), tidy(), [cmd("setblock 2 64 2 gtceu:tempered_glass"), shot("a_blocks")],
    # Clay, by clicking with things in hand.
    [hold(WB + "water_bucket"), use(0, 64, 2)], got(WB + "bucket[damage=1]", "BUCKET_IN"), [hold(NS + "dust", 3), use(0, 64, 2)], [wait(80), empty(), use(0, 64, 2), wait(60), shot("b_clay"), click("out"), close()], got("minecraft:clay[count=1]", "CLAY"), tidy(),
    [empty(), use(0, 64, 2), wait(60), click("in"), close()], got("dust[count=2]", "ONE_DUST_USED"), tidy(),
    # Compost, from the screen.
    [cmd("item replace entity @p hotbar.3 with minecraft:oak_leaves 9"), act(type="select_hotbar", slot=0), wait(20), use(-1, 64, 2), wait(60), click("p:3"), wait(240), shot("c_compost"), click("out"), click("in"), close()], got("minecraft:dirt[count=2]", "TWO_DIRT"), got("minecraft:oak_leaves[count=1]", "ONE_LEAF_LEFT"), tidy(),
    # Sea water: the sand stays.
    [hold("minecraft:water_bucket"), use(-1, 64, 2), hold("minecraft:sand"), use(-1, 64, 2), cmd("tick sprint 420"), wait(200), hold("minecraft:bucket"), use(-1, 64, 2)], got("sea_water_bucket", "SEA_WATER"),
    [use(-1, 64, 2)], got("minecraft:bucket", "POURED_IN"), tidy(), [hold(WB + "bucket"), use(-1, 64, 2)], got(WB + "bucket", "WOOD_REFUSES_SEA_WATER"), close(), tidy(),
    # Cobblestone, then obsidian with circuit 10.
    [hold("minecraft:water_bucket"), use(1, 64, 2), hold("minecraft:lava_bucket"), use(1, 64, 2), wait(80), empty(), use(1, 64, 2), wait(60), shot("d_stone"), click("out"), [click("c:1") for _ in range(10)], close()], got("minecraft:cobblestone", "COBBLESTONE"), tidy(),
    [hold("minecraft:water_bucket"), use(1, 64, 2), wait(80), empty(), use(1, 64, 2), wait(60), shot("e_obsidian"), click("out"), close()], got("minecraft:obsidian", "OBSIDIAN"), tidy(),
    # Glass and lava, left over a restart.
    [hold("minecraft:lava_bucket"), use(-2, 64, 2), hold("minecraft:glass"), use(-2, 64, 2), wait(60), empty()], block(-2, 65, 2, "minecraft:glass", "BAD_GLASS_PLACED"), block(-2, 64, 1, "minecraft:glass", "BAD_GLASS_PLACED")],
    [[cmd("tick sprint 640"), wait(200), empty(), use(-2, 64, 2), wait(60), shot("f_glass"), click("out"), close()], got("gtceu:tempered_glass", "RELOAD_GLASS"), tidy(),
     [wait(40), hold("minecraft:sand", 5), use(0, 64, 2), wait(40)], got("minecraft:sand", "BAD_SAND_REFUSED"), [shot("g_before"), hold("minecraft:diamond_axe"), wait(40), dig(0, 64, 2, 60), shot("h_after")], got("gtceu:barrel", "BREAK_BARREL"), got("minecraft:sand[count=5]", "BREAK_GIVES_ITEMS")], mods=CORE, home="startechnology")

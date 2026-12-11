"""Cast, venue and paint-style data pools for the backend script laws."""

from __future__ import annotations

import re
from typing import Any

# World cast pool. Every look starts with the gender word, so it cannot blur.
# Each entry is (name, age, look). Same names as web/src/engine/chat/script_cast_pool.ts.
LEAD_MEN = [
    ("Arjun", 29, "thin man, 29, Indian, mustard kurta, steel tiffin, chews his pen when nervous"),
    ("Daniel", 33, "tall man, 33, British, white shirt with rolled sleeves, cracked phone, taps the table twice"),
    ("Kenji", 24, "boyish man, 24, Japanese, oversized denim jacket, wired earphones, repeats his last word"),
    ("Marcus", 36, "broad man, 36, Black American, grey hoodie, gym bottle, talks with his hands"),
    ("Tunde", 31, "lean man, 31, Nigerian, green print shirt, faded cap, laughs before his own joke"),
    ("Rafael", 27, "man, 27, Brazilian, yellow football jersey, old keys, says so before each point"),
    ("Lukas", 38, "tall man, 38, German, navy work jacket, folded map, checks his watch twice"),
    ("Jae-won", 26, "man, 26, Korean, black bomber jacket, phone tripod, never blinks"),
    ("Ahmed", 35, "man, 35, Egyptian, sand shirt, tea glass, drums his fingers when waiting"),
    ("Diego", 30, "man, 30, Mexican, grey shirt, paper folder, mouths the words he reads"),
]
LEAD_WOMEN = [
    ("Priya", 34, "short woman, 34, Indian, teal cotton saree, jhola bag, says matlab before each point"),
    ("Emma", 27, "woman, 27, British, grey hoodie and gold hoops, neon water bottle, talks with her hands"),
    ("Yuki", 25, "small woman, 25, Japanese, white blouse, tablet stylus, covers her mouth when shocked"),
    ("Grace", 32, "woman, 32, Black American, blue blazer, lanyard, counts on her fingers"),
    ("Amara", 29, "woman, 29, Nigerian, yellow headwrap, cloth bag, claps once per point"),
    ("Sofia", 31, "woman, 31, Brazilian, red blouse, bright phone case, raises one eyebrow"),
    ("Hannah", 28, "tall woman, 28, Canadian, green flannel shirt, paper cup, tucks hair behind her ear"),
    ("Min-seo", 24, "woman, 24, Korean, beige cardigan, small notebook, says okay then pauses"),
    ("Layla", 37, "woman, 37, Emirati, cream abaya, leather folder, speaks very slowly"),
    ("Camila", 26, "woman, 26, Mexican, denim jacket, takeaway bag, points with her chin"),
]
NPC_MEN = [
    ("Vikram", 52, "round man, 52, Indian, safari shirt and thick moustache, red rubber stamp, speaks slowly"),
    ("Oliver", 61, "old man, 61, British, brown cardigan, steel torch, clicks his tongue"),
    ("Hiroshi", 48, "lean man, 48, Japanese, grey suit, laminated list, reads names out loud"),
    ("Samuel", 45, "tall man, 45, Black American, khaki uniform, whistle, taps the badge twice"),
    ("Chidi", 40, "broad man, 40, Nigerian, orange vest, hand trolley, grunts instead of words"),
    ("Pedro", 57, "man, 57, Brazilian, straw hat, paper ledger, wipes his forehead"),
    ("Franz", 66, "old man, 66, German, tweed jacket, brass ruler, clears his throat"),
    ("Sung-ho", 43, "man, 43, Korean, shop apron, box cutter, bows after each answer"),
    ("Omar", 50, "man, 50, Moroccan, brown djellaba, prayer beads, nods slowly"),
    ("Bruno", 55, "round man, 55, Italian, striped shirt, espresso cup, shrugs with both hands"),
]
NPC_WOMEN = [
    ("Meera", 68, "old woman, 68, Indian, printed saree and wool shawl, steel torch, clicks her tongue"),
    ("Charlotte", 45, "woman, 45, British, starched blouse, red brooch, paper ledger, never blinks"),
    ("Aiko", 22, "young woman, 22, Japanese, shop apron, weighing scale, quotes rules"),
    ("Blessing", 39, "woman, 39, Nigerian, bold print dress, calculator, laughs at her own rules"),
    ("Valeria", 33, "woman, 33, Brazilian, white lab coat, clipboard, snaps her fingers once"),
    ("Ingrid", 59, "tall woman, 59, Swedish, wool coat, reading glasses, says hmm before speaking"),
    ("Ji-woo", 47, "woman, 47, Korean, grey cardigan, phone wallet, tilts her head when doubtful"),
    ("Fatima", 62, "woman, 62, Moroccan, long coat, wicker basket, mutters a count"),
    ("Rosa", 70, "old woman, 70, Italian, black dress, wooden spoon, points it like a pen"),
    ("Nora", 30, "woman, 30, Canadian, beanie and puffer vest, delivery scanner, stamps her feet"),
]

VENUES: list[dict[str, Any]] = [
    {"match": r"traffic|cop|auto|driver|car|bike|bus|road|signal|challan|helmet", "zones": [
        "road signal, 6 PM, orange street light, painted stop line",
        "roadside kerb, 6 PM, headlight glare, parked auto",
        "traffic booth, 6 PM, tube light, challan book",
        "flyover ramp, 6 PM, dusk sky, broken railing",
        "bus stop edge, 6 PM, flickering panel light, waiting crowd"]},
    {"match": r"gym|trainer|workout|protein|diet|leg day|fitness|dumbbell", "zones": [
        "gym floor, 7 AM, tube glare, dumbbell rack",
        "mirror wall, 7 AM, white light, smudged glass",
        "treadmill row, 7 AM, blue light, whirring belts",
        "supplement counter, 7 AM, counter lamp, protein tins",
        "washroom door, 7 AM, one bulb, wet floor"]},
    {"match": r"school|teacher|class|exam|attendance|student|homework|principal", "zones": [
        "classroom, 10 AM, tube light, dusty blackboard",
        "staff room, 10 AM, fan hum, attendance register",
        "corridor, 10 AM, window glare, row of bags",
        "principal office, 11 AM, desk lamp, framed rules",
        "playground edge, 11 AM, harsh sun, painted line"]},
    {"match": r"lift|society|watchman|flat|apartment|housing", "zones": [
        "society gate, 8 AM, yellow tubelight, watchman chair",
        "lift lobby, 8 AM, one flickering tube, wet-floor sign",
        "staircase landing, 8 AM, half bulb, paint buckets",
        "terrace, 8 AM, morning haze, water tank and bedsheets",
        "security cabin, 8 AM, monitor glow, visitor register"]},
    {"match": r"bank|cashier|coin|deposit|cheque|loan|passbook", "zones": [
        "bank counter, noon, tube glare, token machine",
        "queue area, noon, fan squeak, velvet rope",
        "cashier window, noon, stamp pad, glass slot",
        "manager cabin, 1 PM, desk lamp, dusty files",
        "lobby notice board, 1 PM, white tube light, old posters"]},
    {"match": r"wedding|dj|baraat|sangeet|shaadi|bride|groom", "zones": [
        "wedding stage, 11 PM, harsh spotlights, flower wall",
        "DJ console, 11 PM, blue LED glow, tangled cables",
        "dining lawn, 11 PM, fairy lights, stacked steel plates",
        "parking row, 12 AM, orange bulb, dusty cars",
        "kitchen tent, 12 AM, white tube, onion crates"]},
    {"match": r"barber|haircut|salon|shave|clippers|fringe", "zones": [
        "barber chair, afternoon, cracked mirror, radio",
        "waiting bench, afternoon, tube light, old magazines",
        "wash basin, afternoon, dim bulb, wet towels",
        "shop door, afternoon, street glare, hanging poster",
        "back shelf, afternoon, one bulb, powder bottles"]},
    {"match": r"chai|tea|cafe|kettle|snack|maggi|kitchen", "zones": [
        "chai counter, dusk, kettle steam, plastic stools",
        "tapri bench, dusk, one bulb, biscuit jar",
        "road edge, dusk, headlight glare, parked scooter",
        "washing corner, dusk, tap drip, steel glasses",
        "cash box, dusk, tube light, chalk rate board"]},
    {"match": r"office|boss|meeting|standup|salary|intern|desk|corporate", "zones": [
        "cubicle row, 10 AM, tube glare, sticky notes",
        "meeting room, 10 AM, projector glow, whiteboard",
        "pantry, 11 AM, fridge hum, stained mugs",
        "printer corner, 11 AM, blinking light, paper tray",
        "reception, 11 AM, glass door glare, visitor pass"]},
    {"match": r"train|metro|station|platform|commute", "zones": [
        "platform, 7 AM, tube light, crowd line",
        "second-class coach, 7 AM, yellow light, chain handle",
        "doorway, 7 AM, daylight rush, hanging bags",
        "ticket counter, 7 AM, tube glare, queue rope",
        "overbridge, 7 AM, morning sun, pigeons"]},
    {"match": r"shop|kirana|grocery|store|bill|price|customer", "zones": [
        "shop counter, 9 PM, tube light, weighing scale",
        "biscuit rack, 9 PM, dim bulb, hanging packets",
        "cash drawer, 9 PM, calculator glow, loose coins",
        "shop door, 9 PM, street light, crates",
        "back store, 9 PM, one bulb, flour sacks"]},
]

# Only two allowed looks: real place, animated character layer.
PAINT_STYLES = [
    "2D anime characters in a real place: the set is real 4K street footage with true walls "
    "and real shadows; the two characters are flat 2D anime drawings with clean cel shading",
    "3D anime characters in a real place: the set is real 4K street footage with true walls "
    "and real shadows; the two characters are simple 3D anime figures with smooth matte shapes",
    "real people in a real place: the set is real 4K street footage with true walls and real "
    "shadows; the two people are real actors with natural skin and one wardrobe colour each",
]
REAL_LOOK_RE = re.compile(r"cinematic|live[- ]action|real\s+people|photoreal|realistic", re.I)

HINGLISH_WORDS = re.compile(
    r"\b(hai|hain|yaar|bhai|arre|matlab|bas|nahi|kya|abhi|phir|chalo|dekho|karo|paisa|paise)\b",
    re.I,
)

MAX_WORDS = 8

"""Petakan nomor slide lama ke nomor baru di file .md pendukung.

Pemakaian: python3 remap_old_slides.py {37to58|58to38} file.md ...
37to58 = deck baseline → versi 58 slide; 58to38 = versi 58 slide → versi 38 slide (ADDENDUM 3)."""
import re, sys
from pathlib import Path
M37 = {1:[1],2:[2],3:[4],4:[5],5:[6],6:[7],7:[8],8:[9],9:[10],10:[11,12],11:[13],12:[14],13:[16],14:[19,20,21],
     15:[22],16:[24],17:[26],18:[29],19:[31],20:[32],21:[33],22:[34],23:[36],24:[38],25:[42],26:[44],27:[45],
     28:[43],29:[46],30:[48],31:[49],32:[50],33:[51],34:[55],35:[56],36:[57],37:[58]}
M58 = {1:[1],2:[2],3:[2],4:[3],5:[3],6:[4],7:[4],8:[4],9:[5],10:[5],11:[6],12:[7],13:[8],14:[8],15:[9],16:[9],17:[10],
       18:[11],19:[12],20:[12],21:[13],22:[14],23:[15],24:[15],25:[16],26:[28],27:[35],28:[17],29:[17],30:[18],31:[19],
       32:[20],33:[20],34:[21],35:[22],36:[22],37:[35],38:[23],39:[23],40:[24],41:[24],42:[25],43:[25],44:[26],45:[27],
       46:[27],47:[35],48:[28],49:[29],50:[30],51:[30],52:[31],53:[32],54:[33],55:[34],56:[36],57:[37],58:[38]}
M = M37


def expand(s):
    out = []
    for part in re.split(r",\s*", s):
        if "–" in part:
            a, b = map(int, part.split("–")); out += list(range(a, b + 1))
        else:
            out.append(int(part))
    return out

def compress(nums):
    nums = sorted(set(nums)); res = []; i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1: j += 1
        res.append(str(nums[i]) if i == j else f"{nums[i]}–{nums[j]}"); i = j + 1
    return ", ".join(res)

def remap(s):
    return compress([n for o in expand(s) for n in M[o]])

NUM = r"\d+(?:–\d+)?(?:,\s*\d+(?:–\d+)?)*"
M = {'37to58': M37, '58to38': M58}[sys.argv[1]]
for f in sys.argv[2:]:
    p = Path(f); t = p.read_text(encoding="utf-8")
    t = re.sub(r"\((%s)\)(?= \|)" % NUM, lambda m: f"({remap(m.group(1))})", t)          # mapping: 'Concept (3–4) |'
    t = re.sub(r"(slides? )(%s)" % NUM, lambda m: m.group(1) + remap(m.group(2)), t)
    t = re.sub(r"\| (%s) \|(?=[^|]*$)" % NUM, lambda m: f"| {remap(m.group(1))} |", t, flags=re.M)  # last column
    p.write_text(t, encoding="utf-8")
    print("remapped", f)

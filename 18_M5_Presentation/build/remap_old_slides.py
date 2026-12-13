"""Satu kali pakai: petakan nomor slide lama (deck 37 slide) ke deck 58 slide di file .md pendukung."""
import re, sys
from pathlib import Path
M = {1:[1],2:[2],3:[4],4:[5],5:[6],6:[7],7:[8],8:[9],9:[10],10:[11,12],11:[13],12:[14],13:[16],14:[19,20,21],
     15:[22],16:[24],17:[26],18:[29],19:[31],20:[32],21:[33],22:[34],23:[36],24:[38],25:[42],26:[44],27:[45],
     28:[43],29:[46],30:[48],31:[49],32:[50],33:[51],34:[55],35:[56],36:[57],37:[58]}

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
for f in sys.argv[1:]:
    p = Path(f); t = p.read_text(encoding="utf-8")
    t = re.sub(r"\((%s)\)(?= \|)" % NUM, lambda m: f"({remap(m.group(1))})", t)          # mapping: 'Concept (3–4) |'
    t = re.sub(r"(slides? )(%s)" % NUM, lambda m: m.group(1) + remap(m.group(2)), t)
    t = re.sub(r"\| (%s) \|(?=[^|]*$)" % NUM, lambda m: f"| {remap(m.group(1))} |", t, flags=re.M)  # last column
    p.write_text(t, encoding="utf-8")
    print("remapped", f)

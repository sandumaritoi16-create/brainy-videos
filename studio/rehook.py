"""Prepend a hook voice line to an episode: rehook.py EPDIR HOOK.wav 'ms ms word|...'"""
import sys, os, shutil, numpy as np
from scipy.io import wavfile
ep, hook, words = sys.argv[1], sys.argv[2], sys.argv[3]
if not os.path.exists(f"{ep}/voice_orig.wav"):
    shutil.copy(f"{ep}/voice.wav", f"{ep}/voice_orig.wav"); shutil.copy(f"{ep}/words.tsv", f"{ep}/words_orig.tsv")
sr, a = wavfile.read(f"{ep}/voice_orig.wav"); sr2, h = wavfile.read(hook)
assert sr == sr2, (sr, sr2)
hw = [x.split(" ", 2) for x in words.split("|")]
hend = int(hw[-1][1]) / 1000 + 0.12
off = hend + 0.18
h = h[: int(hend * sr)]
out = np.concatenate([h, np.zeros(int(0.18 * sr), dtype=h.dtype), a])
wavfile.write(f"{ep}/voice.wav", sr, out)
rows = [f"{s}\t{e}\t{w}\n" for s, e, w in hw]
for l in open(f"{ep}/words_orig.tsv"):
    s, e, w = l.rstrip("\n").split("\t"); rows.append(f"{int(int(s)+off*1000)}\t{int(int(e)+off*1000)}\t{w}\n")
open(f"{ep}/words.tsv", "w").writelines(rows)
open(f"{ep}/hook_off", "w").write(f"{off:.3f}")
print(ep, "offset", round(off, 3), "total", round(len(out) / sr, 2))

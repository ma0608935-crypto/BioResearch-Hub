"""Pure-Python sequence tools (no compiled dependencies)."""
import math, re

VERSION = "built-in Python implementation"
AA = set("ACDEFGHIKLMNPQRSTVWY")
_COMP = str.maketrans("ACGTN", "TGCAN")
_CODONS = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
_TABLE = {a + b + c: _CODONS[i] for i, (a, b, c) in enumerate((x, y, z) for x in "TCAG" for y in "TCAG" for z in "TCAG")}
_MASS = dict(A=89.0932, C=121.1582, D=133.1027, E=147.1293, F=165.1891, G=75.0666, H=155.1546, I=131.1729, K=146.1876, L=131.1729,
             M=149.2113, N=132.1179, P=115.1305, Q=146.1445, R=174.201, S=105.0926, T=119.1192, V=117.1463, W=204.2252, Y=181.1885)
_KD = dict(A=1.8, R=-4.5, N=-3.5, D=-3.5, C=2.5, Q=-3.5, E=-3.5, G=-0.4, H=-3.2, I=4.5, L=3.8, K=-3.9, M=1.9, F=2.8, P=-1.6, S=-0.8, T=-0.7, W=-0.9, Y=-1.3, V=4.2)
# SantaLucia 1998 unified nearest-neighbor parameters: (dH kcal/mol, dS cal/mol/K)
_NN = {"AA": (-7.9, -22.2), "AT": (-7.2, -20.4), "TA": (-7.2, -21.3), "CA": (-8.5, -22.7), "GT": (-8.4, -22.4),
       "CT": (-7.8, -21.0), "GA": (-8.2, -22.2), "CG": (-10.6, -27.2), "GC": (-9.8, -24.4), "GG": (-8.0, -19.9)}

def revcomp(s): return s.translate(_COMP)[::-1]
def translate(s): return "".join(_TABLE.get(s[i:i + 3], "X") for i in range(0, len(s) // 3 * 3, 3))
def gc(s): return 100 * (s.count("G") + s.count("C")) / len(s)

def parse(text):
    text = text.strip()
    if not text.startswith(">"): return [("sequence", text)]
    recs, name, buf = [], None, []
    for line in text.splitlines():
        if line.startswith(">"):
            if name is not None: recs.append((name, "".join(buf)))
            name, buf = (line[1:].split() or ["unnamed"])[0], []
        else: buf.append(line.strip())
    if name is not None: recs.append((name, "".join(buf)))
    if not recs: raise ValueError("No FASTA records found")
    return recs

def clean(seq, kind="nuc"):
    s = re.sub(r"[\s\d]", "", seq).upper()
    if not s: raise ValueError("Sequence is empty")
    bad = sorted(set(s) - (set("ACGTUN") if kind == "nuc" else AA))
    if bad: raise ValueError("Invalid characters for this sequence type: " + ", ".join(bad))
    return s

def nuc_report(s):
    s = s.replace("U", "T")
    return {"length": len(s), "gc": round(gc(s), 2), "composition": {b: s.count(b) for b in "ACGTN" if s.count(b)},
            "reverse_complement": revcomp(s), "translation_frame1": translate(s)}

def find_orfs(s, min_aa=30):
    s = s.replace("U", "T"); out = []
    for strand, sq in (("+", s), ("-", revcomp(s))):
        n = len(sq)
        for frame in range(3):
            prot = translate(sq[frame:]); pos = 0; chunks = prot.split("*")
            for k, ch in enumerate(chunks):
                m = ch.find("M")
                if m != -1 and len(ch) - m >= min_aa:
                    a = pos + m; ln = len(ch) - m
                    out.append({"strand": strand, "frame": frame + 1, "start": frame + 3 * a + 1,
                                "end": frame + 3 * (a + ln) + (3 if k < len(chunks) - 1 else 0), "aa_length": ln, "protein": ch[m:]})
                pos += len(ch) + 1
    return sorted(out, key=lambda o: -o["aa_length"])

def _charge(s, ph):
    pos = [("N", 9.0)] + [(c, {"K": 10.0, "R": 12.0, "H": 5.98}[c]) for c in s if c in "KRH"]
    neg = [("C", 2.0)] + [(c, {"D": 4.05, "E": 4.45, "C": 9.0, "Y": 10.0}[c]) for c in s if c in "DECY"]
    return sum(1 / (1 + 10 ** (ph - pk)) for _, pk in pos) - sum(1 / (1 + 10 ** (pk - ph)) for _, pk in neg)

def protein_report(s):
    lo, hi = 0.0, 14.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _charge(s, mid) > 0 else (lo, mid)
    mw = sum(_MASS[c] for c in s) - 18.0153 * (len(s) - 1)
    return {"length": len(s), "molecular_weight_Da": round(mw, 2), "isoelectric_point": round((lo + hi) / 2, 2),
            "gravy": round(sum(_KD[c] for c in s) / len(s), 3), "aromaticity": round(sum(s.count(c) for c in "FWY") / len(s), 3),
            "composition_pct": {c: round(100 * s.count(c) / len(s), 2) for c in sorted(AA) if s.count(c)}}

def _tm(p, na=0.05, ct=2.5e-7):
    if set(p) - set("ACGT"): raise ValueError("Primers can only contain A, C, G and T")
    dh, ds = (0.1, -2.8) if p[0] in "GC" else (2.3, 4.1)
    dh += 0.1 if p[-1] in "GC" else 2.3; ds += -2.8 if p[-1] in "GC" else 4.1
    for i in range(len(p) - 1):
        d = p[i:i + 2]; d = d if d in _NN else revcomp(d)
        dh += _NN[d][0]; ds += _NN[d][1]
    selfc = p == revcomp(p)
    if selfc: ds += -1.4
    ds += 0.368 * (len(p) - 1) * math.log(na)
    return dh * 1000 / (ds + 1.987 * math.log(ct if selfc else ct / 4)) - 273.15

def primer_report(p):
    g = gc(p); runs = re.search(r"(A{4,}|C{4,}|G{4,}|T{4,})", p)
    checks = [("Length 18–30 nt", 18 <= len(p) <= 30), ("GC content 40–60%", 40 <= g <= 60),
              ("Ends in G or C (3′ clamp)", p[-1] in "GC"), ("No run of 4+ identical bases", not runs)]
    return {"length": len(p), "gc": round(g, 1), "tm_nn": round(_tm(p), 1), "checks": checks}

def amplicon(template, fwd, rev):
    i = template.find(fwd); rc = revcomp(rev); j = template.find(rc)
    if i == -1: raise ValueError("Forward primer not found in template")
    if j == -1: raise ValueError("Reverse primer binding site not found in template")
    if j < i: raise ValueError("Reverse primer binds upstream of the forward primer")
    return j + len(rc) - i

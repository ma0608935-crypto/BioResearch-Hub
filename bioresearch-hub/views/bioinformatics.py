import json
import pandas as pd
import streamlit as st
from core import bio, db

st.title("Bioinformatics")
st.markdown(f'<div class="note">Computed with {bio.VERSION}. Paste a sequence or FASTA, or upload a FASTA file.</div>', unsafe_allow_html=True)
t1, t2, t3 = st.tabs(["DNA / RNA", "Protein", "Primers"])

def get_input(key):
    up = st.file_uploader("FASTA file (optional)", type=["fa", "fasta", "txt"], key=key + "u")
    txt = st.text_area("Sequence", height=140, key=key + "t", placeholder=">name\nATGGCC...")
    return up.getvalue().decode("utf-8", "ignore") if up else txt

with t1:
    raw = get_input("nuc"); min_aa = st.slider("Minimum ORF length (amino acids)", 10, 300, 30)
    if st.button("Analyze", key="nb") and raw.strip():
        try:
            for name, seq in bio.parse(raw):
                s = bio.clean(seq, "nuc"); r = bio.nuc_report(s); orfs = bio.find_orfs(s, min_aa)
                st.subheader(name)
                a, b, c = st.columns(3); a.metric("Length (nt)", r["length"]); b.metric("GC content", f'{r["gc"]}%'); c.metric("ORFs found", len(orfs))
                st.bar_chart(pd.Series(r["composition"], name="count"))
                st.text_area("Reverse complement", r["reverse_complement"], height=90, key="rc" + name)
                if orfs:
                    st.caption("ORF coordinates are relative to the strand shown.")
                    st.dataframe(pd.DataFrame(orfs), hide_index=True, use_container_width=True)
                st.download_button("Download report (JSON)", json.dumps({"tool": bio.VERSION, **r, "orfs": orfs}, indent=2), f"{name}_nucleotide_report.json", key="dl" + name)
                db.log_run("DNA/RNA", f"{name}: {r['length']} nt, GC {r['gc']}%")
        except ValueError as e: st.error(str(e))

with t2:
    raw = get_input("prot")
    if st.button("Analyze", key="pb") and raw.strip():
        try:
            for name, seq in bio.parse(raw):
                s = bio.clean(seq, "protein"); r = bio.protein_report(s); st.subheader(name)
                a, b, c, d = st.columns(4); a.metric("Length (aa)", r["length"]); b.metric("Mass (Da)", f'{r["molecular_weight_Da"]:,}')
                c.metric("Isoelectric point", r["isoelectric_point"]); d.metric("GRAVY", r["gravy"])
                st.caption(f'Aromaticity {r["aromaticity"]}')
                st.bar_chart(pd.Series(r["composition_pct"], name="%"))
                db.log_run("Protein", f"{name}: {r['length']} aa, pI {r['isoelectric_point']}")
        except ValueError as e: st.error(str(e))

with t3:
    f = st.text_input("Forward primer (5′→3′)"); rv = st.text_input("Reverse primer (5′→3′)"); tpl = st.text_area("Template (optional, for amplicon size)", height=100)
    if st.button("Check primers", key="prb") and f.strip():
        try:
            for label, p in (("Forward", f), ("Reverse", rv)):
                if not p.strip(): continue
                r = bio.primer_report(bio.clean(p, "nuc")); st.subheader(label)
                a, b, c = st.columns(3); a.metric("Length", r["length"]); b.metric("GC", f'{r["gc"]}%'); c.metric("Tm (nearest-neighbor)", f'{r["tm_nn"]} °C')
                for text, ok in r["checks"]: st.write(("✅ " if ok else "⚠️ ") + text)
            if rv.strip() and tpl.strip():
                size = bio.amplicon(bio.clean(tpl, "nuc"), bio.clean(f), bio.clean(rv))
                st.success(f"Amplicon size: {size} bp"); db.log_run("Primers", f"amplicon {size} bp")
            st.caption("Tm uses SantaLucia 1998 nearest-neighbor values at 50 mM Na+ and 250 nM primer; your buffer and primer concentration will shift it.")
        except ValueError as e: st.error(str(e))

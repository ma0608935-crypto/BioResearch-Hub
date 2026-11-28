import streamlit as st

st.title("Protocols")
st.markdown('<div class="note warn">Educational summaries. Follow your lab\'s approved SOP and the manufacturer\'s datasheet, and work under supervision.</div>', unsafe_allow_html=True)
P = {
 "PCR (standard endpoint)": dict(
  goal="Amplify a specific DNA region using a thermostable polymerase.",
  equip="Thermocycler, micropipettes, PCR tubes, ice or cold block.",
  mat="2× PCR master mix, forward and reverse primers (10 µM), template DNA, nuclease-free water.",
  steps=["Thaw reagents on ice and mix gently.", "Per 25 µL reaction: 12.5 µL 2× master mix, 1 µL each primer, template (about 1–100 ng genomic DNA), water to 25 µL.", "Initial denaturation 95 °C for 3 min.", "30–35 cycles: 95 °C 30 s, annealing at about 3–5 °C below the lower primer Tm for 30 s, 72 °C for about 1 min per kb (check your polymerase).", "Final extension 72 °C for 5 min, then hold at 4 °C.", "Check 5 µL on an agarose gel."],
  expect="A single band at the predicted amplicon size; no band in the no-template control.",
  trouble="No product: lower annealing temperature, check template quality, more cycles. Smears or extra bands: raise annealing temperature, less template. Band in the negative control: contamination, so replace reagents and clean the workspace.",
  safety="Use gloves. Run a no-template control every time. Keep pre- and post-PCR areas separate to avoid contamination."),
 "Agarose gel electrophoresis": dict(
  goal="Separate DNA fragments by size and estimate their length.",
  equip="Gel tank, power supply, casting tray and comb, microwave or hot plate, UV or blue-light imager.",
  mat="Agarose, 1× TAE or TBE buffer, DNA stain (a safer stain such as SYBR Safe is preferable to ethidium bromide), loading dye, DNA ladder.",
  steps=["Dissolve agarose in 1× buffer by heating: about 1% (1 g/100 mL) suits 0.5–10 kb fragments; use higher percentages for smaller fragments.", "Cool to about 55–60 °C, add stain, pour into the tray with the comb, and let it set for 20–30 min.", "Place the gel in the tank and cover with 1× buffer; remove the comb.", "Mix samples with loading dye and load them next to a ladder.", "Run at roughly 5–8 V per cm of gel length until the dye front is about two thirds along.", "Image the gel and compare bands to the ladder."],
  expect="Sharp bands whose sizes match the ladder.",
  trouble="Smeared bands: too much DNA, degraded sample or too high voltage. Faint bands: add more DNA or stain. Bands curved or 'smiling': voltage too high, lower it.",
  safety="Wear gloves. Hot agarose can scald. Ethidium bromide is a mutagen, so handle and dispose of it per your lab's rules. UV light damages eyes and skin, so use a shield or goggles."),
}
for name, d in P.items():
    with st.expander(name):
        st.markdown(f"**Objective.** {d['goal']}"); st.markdown(f"**Equipment.** {d['equip']}"); st.markdown(f"**Materials and reagents.** {d['mat']}")
        st.markdown("**Procedure**"); [st.markdown(f"{i}. {s}") for i, s in enumerate(d["steps"], 1)]
        st.markdown(f"**Expected result.** {d['expect']}"); st.markdown(f"**Troubleshooting.** {d['trouble']}")
        st.warning(d["safety"]); st.caption("References: add your lab's validated SOP and the datasheet of the products you use.")

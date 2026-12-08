"""Something Sounds Off: Streamlit client.

    streamlit run client/app.py            (from the repository root, with the server running)

Set the server address with the SSOFF_SERVER environment variable or a Streamlit secret of the same name;
it defaults to http://127.0.0.1:8000.
"""
import hashlib
import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import api  # noqa: E402
import charts  # noqa: E402
from content import FIX, HEARD, LABEL, ORDER  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "data" / "examples"
# Optional, local only: the ML project's data/raw folder, so the app can play the real test recordings.
# They are our own voices, so they are not in this repository.
REAL_AUDIO = Path(os.environ["SSOFF_REAL_AUDIO"]) if os.environ.get("SSOFF_REAL_AUDIO") else None

st.set_page_config(page_title="Something Sounds Off", page_icon="🎙️", layout="wide")


def default_server() -> str:
    try:
        return st.secrets["SSOFF_SERVER"]
    except Exception:
        return os.environ.get("SSOFF_SERVER", "http://127.0.0.1:8000")


@st.cache_data(ttl=600, show_spinner=False)
def get_info(base: str) -> dict:
    return api.model_info(base)


@st.cache_data(ttl=3600, show_spinner="Listening...")
def get_check(base: str, digest: str, filename: str, data: bytes) -> dict:
    """Cached by (server, file contents): checking the same clip twice does not send it twice."""
    return api.check_audio(base, filename, data)


def pct(x) -> str:
    return "n/a" if x is None else f"{x:.0%}"


def describe(text: str) -> None:
    st.caption(f"**Chart description:** {text}")


# --- sidebar ---------------------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Something Sounds Off")
    st.caption("A defect checker for voice recordings.")
    base = st.text_input("Model server", default_server()).rstrip("/")
    try:
        info = get_info(base)
        st.success(f"Server is up. Model: {info['version']}", icon="✅")
    except api.ServerError as e:
        info = None
        st.error(str(e))
    st.caption("The server does the listening; this page only shows what it sends back.")

st.title("Something Sounds Off")
st.markdown("#### Find out what is wrong with a voice recording, and how much to trust the answer.")
if info is None:
    st.warning("The app needs its model server. Start it (see the README), or check the address in the sidebar.")
    st.stop()

m = info["metrics"]
tab_check, tab_how, tab_fail, tab_about = st.tabs(
    ["🎧 Check a recording", "📊 How well it works", "⚠️ Where it fails", "ℹ️ About"])

# ===================================================================================================
with tab_check:
    st.markdown("Record a few seconds, upload a file from your phone or computer, or try an example. The app names "
                "the most likely problem (clean, wind, hum, clipping or background noise) and suggests a fix.")
    how = st.radio("Input", ["Upload a file", "Record in the browser", "Try an example"], horizontal=True,
                   label_visibility="collapsed")
    name, data = None, None
    if how == "Upload a file":
        f = st.file_uploader("Audio file (WAV, MP3, M4A, FLAC, OGG), 1 second to 2 minutes",
                             type=["wav", "mp3", "m4a", "flac", "ogg", "aac", "webm"])
        if f:
            name, data = f.name, f.getvalue()
    elif how == "Record in the browser":
        rec = st.audio_input("Speak for about 5 seconds")
        if rec:
            name, data = "browser_recording.wav", rec.getvalue()
    else:
        options = {}
        if REAL_AUDIO:
            for p in sorted((REAL_AUDIO / "team" / "real_test").glob("*/*")):
                if p.parent.name in LABEL:
                    options[f"Real recording ({LABEL[p.parent.name]}): {p.stem}"] = p
        for p in sorted(EXAMPLES.glob("*.wav")):
            options[f"Synthetic example: {LABEL.get(p.stem.split('_')[-1], p.stem)}"] = p
        pick = st.selectbox("Example", list(options))
        name, data = options[pick].name, options[pick].read_bytes()
    if data:
        st.audio(data)

    if data and st.button("Check this recording", type="primary"):
        st.session_state["result"] = (name, hashlib.sha256(data).hexdigest(), data)
    if "result" in st.session_state and data and st.session_state["result"][1] == hashlib.sha256(data).hexdigest():
        name, digest, data = st.session_state["result"]
        try:
            r = get_check(base, digest, name, data)
        except api.ServerError as e:
            st.error(str(e))
            st.stop()

        p, conf, rw = r["prediction"], r["confidence"], r["real_world"]
        st.divider()
        left, right = st.columns([1.05, 1])
        with left:
            trusted = conf >= 0.8 and (rw["label_precision"] is None or rw["label_precision"] >= 0.5)
            st.markdown(f"### {'Most likely' if trusted else 'Possibly'}: **{LABEL[p]}**")
            st.markdown(f"**What it heard:** {HEARD[p]}")
            if trusted:
                st.markdown(f"**What to do:** {FIX[p]}")
            elif p == "clean":
                st.markdown("**What to do:** listen to it first. The model leans towards clean but is not sure.")
            else:
                st.markdown(f"**What to do:** listen to it first. If you hear it too: {FIX[p][0].lower() + FIX[p][1:]}")
            if r["note"]:
                st.warning(r["note"], icon="⚠️")
        with right:
            st.markdown("#### How sure is it?")
            c1, c2, c3 = st.columns(3)
            c1.metric("Model says", f"{conf:.0%}")
            c2.metric("Real: same level", pct(rw["band_accuracy"]),
                      help=f"Of our real test recordings where the model was {rw['confidence_band']} confident, "
                           f"this share was labelled correctly (n = {rw['band_n']}).")
            c3.metric(f"Real: '{p}'", pct(rw["label_precision"]),
                      help=f"Of our real test recordings the model called {LABEL[p].lower()}, this share really "
                           f"were (n = {rw['label_n']}).")
            st.caption(f"**Model says:** its own confidence. **Real: same level:** how often answers this confident "
                       f"were right on our 121 real recordings. **Real: '{p}':** how often a '{p}' answer was right "
                       "there. The model learned only from synthetic defects, so go by the lower of the two real "
                       "numbers.")
        st.altair_chart(charts.probabilities(r["probabilities"]), width="stretch")
        second = sorted(r["probabilities"].items(), key=lambda kv: -kv[1])[1]
        describe(f"Bar chart of the model's probability for each of the five classes. {LABEL[p]} is highest at "
                 f"{conf:.0%}; the runner-up is {LABEL[second[0]]} at {second[1]:.0%}.")

        a, b = st.columns(2)
        with a:
            st.markdown("**What the model listened to**")
            st.altair_chart(charts.spectrogram(r["spectrogram"]), width="stretch")
            describe(f"Spectrogram of the 3 seconds the model analysed (from {r['audio']['analysed_start_s']:.1f} s of a "
                     f"{r['audio']['duration_s']:.1f} s file): time across, pitch up, brighter is louder. Hum shows as "
                     "a straight line at the bottom, wind as a low smear, noise as a haze over everything, clipping "
                     "as extra brightness up high.")
        with b:
            st.markdown("**Where your clip sits among the clips the model knows**")
            st.altair_chart(charts.clip_map(info["map_points"], r["map_xy"], p), width="stretch")
            describe("Scatter plot that squeezes the 38 audio measurements into two axes (PCA). Faint dots are "
                     "synthetic training clips; outlined shapes are real recordings (circle: model right, cross: "
                     "model wrong). The black diamond is your clip. A clip far from every cloud is unlike anything "
                     "the model trained on, so trust the answer less.")
        st.caption(f"Model {r['model_version']}, answered in {r['latency_ms']:.0f} ms.")

# ===================================================================================================
with tab_how:
    st.markdown("The model learned from **synthetic** defects: clean speech with wind, hum, clipping or noise added "
                f"by a script. Then we tested it on **{m['real_n']} real phone recordings** it had never heard, each "
                "labelled by two people listening separately.")
    rel = {b["name"]: b for b in info["reliability"]}
    top = info["reliability"][-1]
    rest = [b for b in info["reliability"][:-1] if b["n"]]
    rest_acc = sum(b["accuracy"] * b["n"] for b in rest) / max(1, sum(b["n"] for b in rest))
    best = [LABEL[c] for c, v in info["real_precision"].items() if (v["precision"] or 0) >= 0.9 and v["n"] >= 5]
    st.info(f"**In short:** trust an answer the model gives at {top['name']} confidence "
            f"(right {pct(top['accuracy'])} of the time on real recordings, {top['n']} clips); below that it was "
            f"right only {pct(rest_acc)}. Its most dependable answers are: {', '.join(best) or 'none'}. "
            "Treat any other answer as 'something may be off, listen to it'.", icon="💡")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Score on synthetic test clips", f"{m['synthetic_macro_f1']:.2f}", help="Macro-F1, 0 to 1.")
    k2.metric("Score on real recordings", f"{m['real_macro_f1']:.2f}",
              help=f"Macro-F1. 95% bootstrap interval {m['real_macro_f1_ci95'][0]:.2f} to {m['real_macro_f1_ci95'][1]:.2f}.")
    k3.metric("Always guessing one class", f"{m['majority_baseline_real_macro_f1']:.2f}", help="Majority-class baseline.")
    k4.metric("Real clips right", f"{m['real_accuracy']:.0%}")
    st.caption("Macro-F1 averages how well each of the five classes is found, so a rare class counts as much as a "
               f"common one. Real score 95% interval: {m['real_macro_f1_ci95'][0]:.2f} to {m['real_macro_f1_ci95'][1]:.2f}.")

    if info.get("gap_table"):
        st.markdown("#### The synthetic-to-real gap, for every model we tried")
        st.altair_chart(charts.gap(info["gap_table"]), width="content")
        describe("Bars for three models and two training recipes. Blue is the score on synthetic test clips, orange "
                 "the score on real recordings with a 95% interval. Every orange bar is far below its blue bar.")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### What it calls each real recording")
        st.altair_chart(charts.confusion(info["confusion_real"]), width="stretch")
        worst = min(ORDER, key=lambda c: info["real_precision"][c]["recall"] or 0)
        describe("Confusion matrix on the real recordings. Each row is the true defect, each column what the model "
                 f"said; cells show the share of the row (hover for counts). The weakest class is {LABEL[worst]}, found "
                 f"{pct(info['real_precision'][worst]['recall'])} of the time.")
    with c2:
        st.markdown("#### Is its confidence honest?")
        st.altair_chart(charts.reliability(info["reliability"]), width="stretch")
        describe("Bars show, for each confidence band, how often the model was right on real recordings, with the "
                 "number of clips. The dashed diagonal is where confidence would equal accuracy; bars below it mean "
                 "the model is overconfident.")
    st.markdown("#### Per class, on real recordings")
    st.dataframe(pd.DataFrame([{"Class": LABEL[c], "Real clips": v["support"], "Found (recall)": pct(v["recall"]),
                                "Right when it says so (precision)": pct(v["precision"])}
                               for c, v in info["real_precision"].items()]), hide_index=True, width="stretch")
    st.markdown("#### Which measurements matter")
    st.altair_chart(charts.importance(info["importance"]), width="stretch")
    describe(f"Bars for the {len(info['importance'])} audio features whose shuffling hurts the real-world score most "
             f"(permutation importance). The top one is {info['importance'][0]['feature']}.")

# ===================================================================================================
with tab_fail:
    st.markdown("Real recordings the model got wrong, most confident mistakes first. Listen to a few: they show where "
                "synthetic training falls short.")
    fails = pd.DataFrame(info["failures"])
    if fails.empty:
        st.info("No mistakes recorded.")
    else:
        st.dataframe(fails.assign(true=fails["true"].map(LABEL), predicted=fails["predicted"].map(LABEL),
                                  confidence=fails["confidence"].map(pct))[["id", "true", "predicted", "confidence"]]
                     .rename(columns={"id": "Recording", "true": "Really", "predicted": "Model said",
                                      "confidence": "Confidence"}), hide_index=True, width="stretch")
        playable = [f for f in info["failures"] if REAL_AUDIO and (REAL_AUDIO / f.get("file", "")).is_file()]
        if not REAL_AUDIO:
            st.caption("The real recordings are our own voices, so they are not shipped with the app.")
        if playable:
            pick = st.selectbox("Listen to one", [f["id"] for f in playable])
            row = next(f for f in playable if f["id"] == pick)
            st.audio((REAL_AUDIO / row["file"]).read_bytes())
            st.caption(f"Really {LABEL[row['true']]}; the model said {LABEL[row['predicted']]} at {row['confidence']:.0%}.")
    st.markdown("#### Limits")
    for line in info["limits"]:
        st.markdown(f"- {line}")

# ===================================================================================================
with tab_about:
    st.markdown(f"""
**What it is for.** Podcasters, video editors and anyone recording voice run into four common problems. Each needs a
different fix, so knowing *which* one a recording has saves listening time.

**How it works.** This page sends your audio to a model server (FastAPI). The server picks the 3 seconds with the most
talking, measures 38 things about the sound (MFCCs, spectral shape, crest factor) and runs a support vector machine
trained on {info['trained_on']}. It answers with every class's probability, so you can see how sure it is.

**Data.** Clean speech and wind and noise recordings from Freesound (Creative Commons), with defects mixed in by
script; real test recordings made by the two of us on our phones.

**Built by** Eungdap Kim and teammate, for DATS 6401 (Visualization of Complex Data) and CSCI 6364 (Machine Learning)
at George Washington University, Fall 2026.
""")

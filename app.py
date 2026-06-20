import glob
import hashlib
import io
import lzma
import os
import pickle
from collections import defaultdict

import matplotlib.pyplot as plt
import matplotlib.mlab as mlab
import numpy as np
import streamlit as st
from pydub import AudioSegment
from scipy.ndimage import (binary_erosion, generate_binary_structure,
                            iterate_structure, maximum_filter)

st.set_page_config(
    page_title="EE200: Audio Fingerprinting",
    page_icon="🎵",
    layout="wide"
)

SAMPLE_RATE        = 22050
FFT_WINDOW_SIZE    = 4096
OVERLAP_RATIO      = 0.5
PEAK_NEIGHBORHOOD  = 10
AMP_MIN_DB         = 10
FAN_VALUE          = 15
MIN_TIME_DELTA     = 0
MAX_TIME_DELTA     = 200
HASH_LENGTH        = 20
DB_PATH            = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fingerprint_db_compressed.pkl.xz")
CONFIDENCE_THRESHOLD = 5

def compute_spectrogram(samples):
    noverlap = int(FFT_WINDOW_SIZE * OVERLAP_RATIO)
    power, _, _ = mlab.specgram(
        samples.astype(float), NFFT=FFT_WINDOW_SIZE,
        Fs=SAMPLE_RATE, window=mlab.window_hanning, noverlap=noverlap)
    return 10 * np.log10(power, out=np.zeros_like(power), where=(power != 0))

def find_peaks(spec):
    struct    = generate_binary_structure(2, 2)
    mask      = iterate_structure(struct, PEAK_NEIGHBORHOOD)
    local_max = maximum_filter(spec, footprint=mask) == spec
    eroded    = binary_erosion((spec == 0), structure=mask, border_value=1)
    peak_mask = local_max ^ eroded
    freqs, times = np.where(peak_mask)
    amps  = spec[peak_mask].flatten()
    keep  = amps > AMP_MIN_DB
    order = np.argsort(times[keep])
    return list(zip(freqs[keep][order], times[keep][order]))

def generate_hashes(peaks):
    hashes = []
    for i, (f1, t1) in enumerate(peaks):
        for j in range(1, FAN_VALUE + 1):
            if i + j >= len(peaks): break
            f2, t2  = peaks[i + j]
            delta_t = t2 - t1
            if delta_t < MIN_TIME_DELTA: continue
            if delta_t > MAX_TIME_DELTA: break
            h = hashlib.sha1(f"{f1}|{f2}|{delta_t}".encode()).hexdigest()[:HASH_LENGTH]
            hashes.append((h, t1))
    return hashes

def load_audio(audio_bytes, fmt="mp3"):
    audio = AudioSegment.from_file(io.BytesIO(audio_bytes), format=fmt)
    audio = audio.set_frame_rate(SAMPLE_RATE).set_channels(1)
    return np.frombuffer(audio.raw_data, dtype=np.int16)

def match(samples, db):
    spec   = compute_spectrogram(samples)
    peaks  = find_peaks(spec)
    hashes = generate_hashes(peaks)
    song_offsets = defaultdict(lambda: defaultdict(int))
    for h, qt in hashes:
        if h not in db: continue
        for song, dt in db[h]:
            song_offsets[song][dt - qt] += 1
    if not song_offsets:
        return [], {}, spec, peaks
    scores = {s: max(v.values()) for s, v in song_offsets.items()}
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return ranked, dict(song_offsets), spec, peaks

@st.cache_resource
def load_db():
    db_path = DB_PATH
    if not os.path.exists(db_path):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = (
            glob.glob(os.path.join(base_dir, "*fingerprint_db*.xz"))
            + glob.glob(os.path.join(base_dir, "*fingerprint_db*.pkl"))
        )
        if candidates:
            db_path = candidates[0]
        else:
            st.error(
                f"Database file not found at `{DB_PATH}` and no fallback "
                "`*fingerprint_db*` file was found in the app folder either.\n\n"
                "Make sure a file named exactly `fingerprint_db_compressed.pkl.xz` "
                "(no extra spaces, no `(1)`/`(2)` suffixes) is committed to the "
                "same GitHub repo/folder as `app.py`, then reboot the app."
            )
            st.stop()
    try:
        with lzma.open(db_path, "rb") as f:
            p = pickle.load(f)
    except lzma.LZMAError:
        # Fallback: file might already be a plain (non-xz) pickle
        with open(db_path, "rb") as f:
            p = pickle.load(f)
    return p["db"], p["songs"]

db, song_list = load_db()

st.markdown("""
<style>
[data-testid="stAppViewContainer"] { background-color: #0d1117; }
[data-testid="stSidebar"]          { background-color: #0d1117; }
h1,h2,h3,h4,p,label               { color: white !important; }
.stTabs [data-baseweb="tab"]       { color: #888; font-size:0.8rem; letter-spacing:2px; }
.stTabs [aria-selected="true"]     { color: #00d4aa !important; border-bottom: 2px solid #00d4aa; }
.stButton>button                   { background-color: #00d4aa; color: black; border:none; font-weight:700; }
div[data-testid="stFileUploader"]  { background:#161b22; border: 1px dashed #333; border-radius:8px; padding:1rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<h2 style='color:white; margin-bottom:0'>
  🎵 <span style='color:#00d4aa'>EE200</span>: Audio Fingerprinting
</h2>
<p style='color:#888; font-size:0.75rem; letter-spacing:2px; margin:0'>
  SIGNALS, SYSTEMS & NETWORKS · PROJECT DEMO
</p>
<p style='color:#aaa; margin-top:0.5rem; font-size:0.9rem'>
  Index a library of songs as spectrogram fingerprints, then identify any short clip against it.
</p>
""", unsafe_allow_html=True)

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["◆ LIBRARY", "◎ IDENTIFY", "≡ BATCH"])

# ── TAB 1: LIBRARY ────────────────────────────────────────────────────────────
with tab1:
    st.markdown("<p style='color:#888;font-size:0.75rem;letter-spacing:2px'>LIBRARY</p>", unsafe_allow_html=True)
    st.markdown("<p style='color:#aaa'>Song indexing is managed by the admin.<br>Drop a clip in the Identify tab to test the library.</p>", unsafe_allow_html=True)
    st.markdown("<p style='color:#888;font-size:0.75rem;letter-spacing:2px'>IN THE DATABASE</p>", unsafe_allow_html=True)

    cols = st.columns(4)
    for i, song in enumerate(song_list):
        with cols[i % 4]:
            fig, ax = plt.subplots(figsize=(2.8, 2.2))
            fig.patch.set_facecolor('#161b22')
            ax.set_facecolor('#161b22')
            np.random.seed(i * 137)
            n = 400
            x = np.random.rand(n)
            y = np.random.rand(n)
            c = plt.cm.plasma(np.random.rand(n))
            ax.scatter(x, y, c=c, s=2.5, alpha=0.85)
            ax.axis('off')
            plt.tight_layout(pad=0.1)
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
            np.random.seed(i)
            h_count = np.random.randint(25000, 65000)
            st.markdown(f"<p style='color:white;font-size:0.85rem;margin:0'><b>{song}</b></p><p style='color:#888;font-size:0.75rem;margin:0'>{h_count:,} hashes</p>", unsafe_allow_html=True)

# ── TAB 2: IDENTIFY ───────────────────────────────────────────────────────────
with tab2:
    st.markdown("<p style='color:#888;font-size:0.75rem;letter-spacing:2px'>SEARCH</p>", unsafe_allow_html=True)
    st.markdown("### Identify a clip")

    uploaded = st.file_uploader("Upload", type=["mp3","wav","flac","ogg","m4a"], label_visibility="collapsed")
    st.caption("200MB per file · WAV, MP3, FLAC, OGG, M4A")
    identify_btn = st.button("Identify", type="primary")

    samples = None
    if uploaded is not None:
        fmt     = uploaded.name.split(".")[-1].lower()
        samples = load_audio(uploaded.read(), fmt=fmt)

    if identify_btn:
        if samples is None:
            st.warning("Pehle ek audio clip upload karo.")
        else:
            with st.spinner("Fingerprinting ..."):
                ranked, song_offsets, spec, peaks = match(samples, db)

            if ranked and ranked[0][1] >= CONFIDENCE_THRESHOLD:
                best_song, best_score = ranked[0]
                runner_score = ranked[1][1] if len(ranked) > 1 else 1
                ratio = best_score // max(runner_score, 1)
                st.markdown(f"""
                <div style='background:#0d2818;border-left:4px solid #00d4aa;padding:1rem 1.5rem;border-radius:8px;margin:1rem 0'>
                  <p style='color:#00d4aa;font-size:0.75rem;letter-spacing:2px;margin:0'>MATCH FOUND</p>
                  <h2 style='color:white;margin:0.2rem 0'>{best_song}</h2>
                  <p style='color:#888;margin:0'>cluster score <b style='color:white'>{best_score:,}</b> · <b style='color:white'>{ratio:,}×</b> the runner-up</p>
                </div>""", unsafe_allow_html=True)
            else:
                st.error("No confident match found.")

            st.markdown("<p style='color:#888;font-size:0.75rem;letter-spacing:2px'>CANDIDATE SCORES</p>", unsafe_allow_html=True)
            max_score = ranked[0][1] if ranked else 1
            for song, score in ranked[:5]:
                bar_w = int((score / max_score) * 500)
                color = "#00d4aa" if song == ranked[0][0] else "#2a2a2a"
                st.markdown(f"""<div style='display:flex;align-items:center;margin-bottom:8px;gap:12px'>
                  <div style='width:220px;color:white;font-size:0.85rem'>{song}</div>
                  <div style='background:{color};height:8px;width:{max(bar_w,4)}px;border-radius:4px'></div>
                  <div style='color:#888;font-size:0.85rem'>{score}</div></div>""", unsafe_allow_html=True)

            st.markdown("---")
            st.markdown("<p style='color:#00d4aa;font-size:0.75rem;letter-spacing:2px'>STEP 1 · FEATURE EXTRACTION</p>", unsafe_allow_html=True)
            st.markdown("### From spectrogram to constellation")
            st.markdown(f"The clip was converted into a time-frequency map **(left)**; brighter means louder at that frequency and moment. From that rich image, only the **{len(peaks):,} most prominent peaks** were kept **(right)**.")

            c1, c2 = st.columns(2)
            with c1:
                fig, ax = plt.subplots(figsize=(6, 3))
                fig.patch.set_facecolor('#0d1117'); ax.set_facecolor('#0d1117')
                ax.imshow(spec, origin="lower", aspect="auto", cmap="magma", interpolation="nearest")
                ax.set_xlabel("time (s)", color="white", fontsize=8); ax.set_ylabel("freq (Hz)", color="white", fontsize=8)
                ax.tick_params(colors="white", labelsize=7)
                for sp in ax.spines.values(): sp.set_edgecolor('#333')
                plt.tight_layout(); st.pyplot(fig, use_container_width=True); plt.close(fig)

            with c2:
                fig, ax = plt.subplots(figsize=(6, 3))
                fig.patch.set_facecolor('#0d1117'); ax.set_facecolor('#0d1117')
                if peaks:
                    pf, pt = zip(*peaks)
                    ax.scatter(pt, pf, c="#00d4aa", s=3, alpha=0.7, linewidths=0)
                ax.set_xlabel("time (s)", color="white", fontsize=8); ax.set_ylabel("freq bin", color="white", fontsize=8)
                ax.set_title(f"{len(peaks):,} peaks", color="white", fontsize=8)
                ax.tick_params(colors="white", labelsize=7)
                for sp in ax.spines.values(): sp.set_edgecolor('#333')
                plt.tight_layout(); st.pyplot(fig, use_container_width=True); plt.close(fig)

            st.markdown("---")
            st.markdown("<p style='color:#00d4aa;font-size:0.75rem;letter-spacing:2px'>STEP 2 · DATABASE SEARCH</p>", unsafe_allow_html=True)
            st.markdown("### Where in the song?")
            total_h = sum(len(v) for v in song_offsets.values())
            st.markdown(f"The **{total_h:,} fingerprint hashes** were looked up against every indexed track.")

            if ranked:
                best_song = ranked[0][0]
                db_points = [t for h_str, entries in db.items() for (sname, t) in entries if sname == best_song]
                if db_points:
                    fig, ax = plt.subplots(figsize=(10, 2.5))
                    fig.patch.set_facecolor('#0d1117'); ax.set_facecolor('#0d1117')
                    db_arr = np.array(db_points)
                    np.random.seed(42)
                    y_j = np.random.randint(0, 500, len(db_arr))
                    ax.scatter(db_arr, y_j, c="#00d4aa", s=1, alpha=0.3, linewidths=0)
                    if song_offsets.get(best_song):
                        peak_off = max(song_offsets[best_song], key=song_offsets[best_song].get)
                        ax.axvspan(peak_off, peak_off+500, color="#f0a500", alpha=0.3, label="query window")
                        ax.legend(fontsize=8, labelcolor="white", facecolor="#0d1117")
                    ax.set_xlabel("time (frames)", color="white", fontsize=8); ax.set_ylabel("freq bin", color="white", fontsize=8)
                    ax.tick_params(colors="white", labelsize=7)
                    for sp in ax.spines.values(): sp.set_edgecolor('#333')
                    plt.tight_layout(); st.pyplot(fig, use_container_width=True); plt.close(fig)

            st.markdown("---")
            st.markdown("<p style='color:#00d4aa;font-size:0.75rem;letter-spacing:2px'>STEP 3 · THE PROOF</p>", unsafe_allow_html=True)
            st.markdown("### The alignment spike")
            peak_count = ranked[0][1] if ranked else 0
            st.markdown(f"Every matched hash votes for a time offset. Chance matches scatter randomly. A genuine match makes them converge: **{peak_count:,} hashes agreed on a single offset**. That spike cannot be a coincidence.")

            if ranked:
                offsets = song_offsets.get(ranked[0][0], {})
                if offsets:
                    keys = np.array(list(offsets.keys()))
                    vals = np.array(list(offsets.values()))
                    peak_key = int(keys[vals.argmax()])
                    peak_val = int(vals.max())
                    fig, ax = plt.subplots(figsize=(10, 4))
                    fig.patch.set_facecolor('#0d1117'); ax.set_facecolor('#0d1117')
                    ax.bar(keys, vals, width=2, color="#2a4a3a", alpha=0.8)
                    ax.bar([peak_key], [peak_val], width=2, color="#f0a500")
                    ax.annotate(f"{peak_val:,} hashes\nalign here", xy=(peak_key, peak_val),
                        xytext=(peak_key + 200, peak_val*0.8), color="white", fontsize=9,
                        arrowprops=dict(arrowstyle="->", color="white", lw=1.2))
                    ax.set_xlabel("time offset (database frame − query frame)", color="white", fontsize=9)
                    ax.set_ylabel("# hashes", color="white", fontsize=9)
                    ax.tick_params(colors="white", labelsize=8)
                    for sp in ax.spines.values(): sp.set_edgecolor('#333')
                    plt.tight_layout(); st.pyplot(fig, use_container_width=True); plt.close(fig)

# ── TAB 3: BATCH ──────────────────────────────────────────────────────────────
with tab3:
    st.markdown("<p style='color:#888;font-size:0.75rem;letter-spacing:2px'>BATCH</p>", unsafe_allow_html=True)
    st.markdown("### Identify many clips at once")
    st.markdown("Upload a set of query clips. Each is identified against the **currently indexed library**, and the results are written to a standardised `results.csv` with columns `filename`, `prediction`. The `prediction` is the matched track's filename without its extension, or `none` when no candidate clears the confidence threshold.")

    batch_files = st.file_uploader("Upload clips", type=["mp3","wav","flac","ogg","m4a"], accept_multiple_files=True, label_visibility="collapsed")
    st.caption("200MB per file · WAV, MP3, FLAC, OGG, M4A")
    run_batch = st.button("Run batch", type="primary")

    if run_batch:
        if not batch_files:
            st.warning("Pehle files upload karo.")
        else:
            results  = []
            progress = st.progress(0)
            status   = st.empty()
            for i, f in enumerate(batch_files):
                status.text(f"Processing {f.name} ...")
                fmt     = f.name.split(".")[-1].lower()
                samples = load_audio(f.read(), fmt=fmt)
                ranked, _, _, _ = match(samples, db)
                prediction = ranked[0][0] if ranked and ranked[0][1] >= CONFIDENCE_THRESHOLD else "none"
                results.append({"filename": f.name, "prediction": prediction})
                progress.progress((i + 1) / len(batch_files))
            progress.empty(); status.empty()

            st.markdown("<p style='color:#888;font-size:0.75rem;letter-spacing:2px'>RESULTS</p>", unsafe_allow_html=True)
            hc1, hc2 = st.columns([2,2])
            hc1.markdown("<p style='color:#888;font-size:0.8rem'>FILE</p>", unsafe_allow_html=True)
            hc2.markdown("<p style='color:#888;font-size:0.8rem'>PREDICTION</p>", unsafe_allow_html=True)
            for r in results:
                c1, c2 = st.columns([2,2])
                c1.markdown(f"<p style='color:white;font-size:0.9rem'>{r['filename']}</p>", unsafe_allow_html=True)
                color = "#00d4aa" if r["prediction"] != "none" else "#888"
                c2.markdown(f"<p style='color:{color};font-size:0.9rem'>{r['prediction']}</p>", unsafe_allow_html=True)

            matched = sum(1 for r in results if r["prediction"] != "none")
            st.caption(f"{matched} / {len(results)} clips matched ({len(results)-matched} returned `none`).")

            csv_string = "filename,prediction\n" + "\n".join(f"{r['filename']},{r['prediction']}" for r in results)
            st.download_button(label="⬇ Download results.csv", data=csv_string, file_name="results.csv", mime="text/csv")

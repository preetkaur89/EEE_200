<div align="center">

# 🎛️ Signals, Systems & Networks
### *Four Mysteries. One Toolbox: The Fourier Transform.*

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?style=for-the-badge&logo=scipy&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

[![🎧 Live Demo](https://img.shields.io/badge/🎧_Try_the_Live_Demo-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://your-app-name.streamlit.app)
[![Email](https://img.shields.io/badge/Email-preetkaur23%40iitk.ac.in-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:preetkaur23@iitk.ac.in)

</div>

<br>

> A satellite image corrupted beyond recognition. A heartbeat hiding an arrhythmia in plain sight. A song fingerprinted from a few noisy seconds in a crowded café. Four case studies, one idea underneath all of them — **everything looks clearer in the frequency domain.**

This repository walks through the complete solution to my EE200 (*Signals, Systems & Networks*) course project at **IIT Kanpur**, taught by **Dr. Tushar Sandhan** — turning classroom Fourier theory into working detective tools.

<br>

## 🧩 The Four Cases

<table>
<tr>
<td width="60">🛰️</td>
<td><b>Frequency Forensics — <i>The Ghost Signal</i></b><br>A grayscale image is sabotaged by periodic interference. The 2D DFT exposes the rogue frequencies as bright spikes in the spectrum — a notch filter silences them, and the inverse transform brings the hidden message back from the noise.</td>
</tr>
<tr>
<td>🔍</td>
<td><b>Digital Detective — <i>Missing Boundaries</i></b><br>Where intensity changes fast, structure hides. Sobel kernels and 2D convolution carve the edges out of a scene, with a careful look at how smoothing trades sharpness for noise immunity.</td>
</tr>
<tr>
<td>🫀</td>
<td><b>The Midnight Episode — <i>Catching the Arrhythmia</i></b><br>A 20-second, 250 Hz ECG recording is screened beat-by-beat. A single healthy heartbeat becomes a template; sliding normalized correlation flags exactly where the rhythm breaks — confirmed independently by a spectrogram.</td>
</tr>
<tr>
<td>🎵</td>
<td><b>Sonic Signatures — <i>Magical Mystery Tune</i></b><br>A miniature Shazam, built from scratch: spectrograms reduced to sparse "constellations" of peaks, paired into hashes, and matched against a song database by offset voting — then deployed as a live, interactive app.</td>
</tr>
</table>

<br>

## 🗂️ Repository Structure

```
.
├── Q1-Frequency-Forensics-and-Digital-Detective/
│   ├── Q1A_Frequency_Forensics.ipynb       2D-DFT periodic noise removal
│   ├── Q1A_Report.pdf
│   ├── Q1B_Digital_Detective.ipynb         Sobel edge detection
│   └── Q1B_Report.pdf
│
├── Q2-Midnight-Episode-ECG-Arrhythmia/
│   ├── Q2_ECG_Arrhythmia_Detection.ipynb   Template matching + spectrogram onset detection
│   └── Q2_Report.pdf
│
├── Q3-Sonic-Signatures-Audio-Fingerprinting/
│   ├── Q3A_Audio_Fingerprinting.ipynb      Constellation + hash-based fingerprinting
│   ├── Q3_Report_with_live_links.pdf       Live Streamlit app link + demo video
│   └── figures/                            Spectrogram & robustness experiment plots
│
├── LICENSE
└── README.md
```

> 🎬 The full walkthrough video and live deployment link for the audio-fingerprinting app are linked inside `Q3_Report_with_live_links.pdf` — the raw video was too large to host directly in this repo.

<br>

## 🛰️ Frequency Forensics — *The Ghost Signal*

A grayscale image arrives looking corrupted beyond repair. Taking the 2D DFT and shifting the spectrum so low frequencies sit at the center reveals the truth: only a handful of sharp, symmetric spikes are responsible for the entire mess. A targeted notch filter removes exactly those frequencies and nothing else, and the inverse DFT reconstructs the original — message intact.

**Concepts:** 2D DFT/IDFT · `fftshift` · linear vs. dB magnitude spectra · notch/band-reject filtering · over-filtering vs. information loss

<br>

## 🔍 Digital Detective — *Missing Boundaries*

Edges carry most of an image's structural information. By computing intensity gradients with the Sobel operator — implemented as a direct 2D convolution — the boundaries in a scene emerge cleanly, with a side-by-side look at how Gaussian smoothing helps suppress noise without erasing real edges.

**Concepts:** image gradients · Sobel operator · 2D convolution · Gaussian smoothing · noise–edge trade-off

<br>

## 🫀 The Midnight Episode — *Catching the Arrhythmia*

A discrete-time ECG signal, sampled at 250 Hz, is screened for an irregular heartbeat hiding somewhere in a long recording. A single clean beat is windowed out as a template, then matched against the entire signal using normalized cross-correlation — a steady, near-perfect match in the healthy region, and a sudden drop (or sign flip, for an inverted beat) the moment arrhythmia begins. A spectrogram cross-checks the finding from an entirely different angle.

**Concepts:** periodicity & fundamental frequency · windowing & the time/frequency resolution trade-off · normalized correlation · spectrograms · Nyquist sampling & aliasing

<br>

## 🎵 Sonic Signatures — *Magical Mystery Tune*

The core idea behind apps like Shazam, rebuilt from first principles: turn a song into a spectrogram, keep only the loudest local peaks (the "constellation"), pair nearby peaks into compact hashes of `(freq₁, freq₂, Δt)`, and store them in a lookup table. A query clip is fingerprinted the same way — the correct song lights up as hash matches clustering at one consistent time offset, while every wrong song just scatters. The system is then stress-tested with added noise and pitch shifts to see exactly where it breaks.

<p align="center">
  <img src="Q3-Sonic-Signatures-Audio-Fingerprinting/figures/fig2_constellation.png" width="46%">
  <img src="Q3-Sonic-Signatures-Audio-Fingerprinting/figures/fig3_hash_alignment.png" width="46%">
</p>

**Concepts:** STFT/spectrograms · time–frequency resolution trade-off · peak-picking · combinatorial hashing · offset-histogram voting · robustness to noise & pitch shift

<br>

## 🚀 From Signal to Software

The fingerprinting engine doesn't stay in a notebook — it's wrapped into a live, interactive **Streamlit** app with two modes: a single-clip mode that visualizes the spectrogram, the constellation, and the offset histogram in real time, and a batch mode that scores an entire folder of query clips at once.

<div align="center">

### 🔗 [**Launch the Live App**](https://your-app-name.streamlit.app)

</div>

<br>

## ⚙️ Getting Started

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install numpy scipy matplotlib jupyter streamlit
jupyter notebook
```

Each notebook is self-contained — open the one you want under its question folder and run it top to bottom. Place the original course-provided image/audio assets in the same folder as the relevant notebook before running, since the raw dataset isn't redistributed here.

<br>

## ⚠️ Academic Integrity

This repository documents original coursework submitted for *Signals, Systems & Networks* at IIT Kanpur. It's shared here for portfolio purposes. If you're currently taking this or a similar course, please check your institution's academic integrity policy before reusing any part of it.

<br>

---

<div align="center">

**Preet Kaur**
Department of Electrical Engineering, IIT Kanpur
📧 [preetkaur23@iitk.ac.in](mailto:preetkaur23@iitk.ac.in)

*Made with 🌊 Fourier Transforms, ☕ caffeine, and a healthy respect for the Nyquist limit.*

</div>

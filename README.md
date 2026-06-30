# 🎛️ EE200 — Signals, Systems & Networks | Course Project

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?style=for-the-badge&logo=scipy&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Instructor:** Dr. Tushar Sandhan · **Department:** Electrical Engineering, IIT Kanpur
**Weight:** 25% of course grade

*Three signal-processing mysteries. One toolbox: the Fourier Transform.*

</div>

---

## 📖 Overview

This repository contains the complete solution to the EE200 course project — a set of applied DSP case studies that turn classroom theory (Fourier analysis, convolution, windowing, spectrograms) into real detective work: decoding a corrupted satellite image, catching a cardiac arrhythmia hidden in an ECG trace, and building a Shazam-style audio fingerprinting engine from scratch.

| # | Title | Theme | Weight |
|---|-------|-------|--------|
| **Q1A** | 🛰️ Frequency Forensics — *The Ghost Signal* | 2D DFT, periodic noise removal, frequency-domain image restoration | 3% |
| **Q1B** | 🔍 Digital Detective — *Missing Boundaries* | Gradient-based edge detection, Sobel filtering, 2D convolution | 2% |
| **Q2** | 🫀 The Midnight Episode — *Catching the Arrhythmia* | Periodicity, windowing, normalized cross-correlation, spectrograms, Nyquist sampling | 7.5% |
| **Q3A** | 🎵 Sonic Signatures — *Magical Mystery Tune* | Spectrograms, constellation maps, combinatorial hashing, audio fingerprinting | 7.5% |
| **Q3B** | 🚀 Signals to Softwares — *Zapp-tain America* | Deployed interactive Streamlit app for live song recognition | 5% |

---

## 🗂️ Repository Structure

```
.
├── Q1-Frequency-Forensics-and-Digital-Detective/
│   ├── Q1A_Frequency_Forensics.ipynb     # 2D-DFT periodic noise removal
│   ├── Q1A_Report.pdf
│   ├── Q1B_Digital_Detective.ipynb       # Sobel edge detection
│   └── Q1B_Report.pdf
│
├── Q2-Midnight-Episode-ECG-Arrhythmia/
│   ├── Q2_ECG_Arrhythmia_Detection.ipynb # Template matching + spectrogram onset detection
│   └── Q2_Report.pdf
│
├── Q3-Sonic-Signatures-Audio-Fingerprinting/
│   ├── Q3A_Audio_Fingerprinting.ipynb    # Constellation + hash-based fingerprinting
│   ├── Q3_Report_with_live_links.pdf     # Includes live Streamlit app link & demo video
│   └── figures/                          # Spectrogram & robustness experiment plots
│
└── README.md
```

> 🎬 **Live demo app + walkthrough video** for Q3B are linked inside `Q3_Report_with_live_links.pdf` (the raw video file was too large for this repository).

---

## 🛰️ Q1A — Frequency Forensics: *The Ghost Signal*

A grayscale image is corrupted by deliberate periodic interference. By taking the 2D DFT, shifting the spectrum, and visualizing the magnitude in log scale, the rogue frequency spikes responsible for the corruption stand out clearly from the natural image content — enabling a notch filter to surgically remove them and recover the hidden message via the inverse DFT.

**Key ideas:** 2D DFT/IDFT, `fftshift`, linear vs. dB magnitude spectra, notch/band-reject filtering, trade-off between aggressive filtering and information loss.

## 🔍 Q1B — Digital Detective: *Missing Boundaries*

Edges — abrupt intensity transitions — are recovered from an image using gradient operators. The Sobel kernel is implemented as a 2D convolution to highlight horizontal and vertical intensity changes, with an analysis of how smoothing trades off noise suppression against edge sharpness.

**Key ideas:** Image gradients, Sobel operator, 2D convolution, Gaussian smoothing, noise–edge trade-off.

## 🫀 Q2 — The Midnight Episode: *Catching the Arrhythmia*

A 5000-sample, 250 Hz ECG recording is screened for arrhythmia using a template-matching pipeline: a clean heartbeat is windowed out, slid across the signal via normalized cross-correlation, and any drop or sign-flip in the correlation score flags an abnormal beat. A spectrogram offers an independent, time-frequency confirmation of the onset.

**Key ideas:** Periodicity & fundamental frequency, rectangular windowing & time/frequency resolution trade-off, normalized correlation, spectrograms, Nyquist sampling & aliasing.

## 🎵 Q3A — Sonic Signatures: *Magical Mystery Tune*

A miniature Shazam: spectrograms of reference songs are reduced to a sparse "constellation" of dominant time–frequency peaks, which are paired into combinatorial hashes (`freq1, freq2, Δt`) and stored in a lookup database. A query clip is fingerprinted the same way, and the song whose hashes align at a single consistent time offset wins. Robustness is stress-tested against noise and pitch-shifting.

<p align="center">
  <img src="Q3-Sonic-Signatures-Audio-Fingerprinting/figures/fig2_constellation.png" width="45%">
  <img src="Q3-Sonic-Signatures-Audio-Fingerprinting/figures/fig3_hash_alignment.png" width="45%">
</p>

**Key ideas:** STFT/spectrograms, time–frequency resolution trade-off, peak-picking, combinatorial hashing, offset-histogram voting, robustness to noise & pitch shift.

## 🚀 Q3B — Signals to Softwares: *Zapp-tain America*

The fingerprinting engine is wrapped in an interactive **Streamlit** app supporting both single-clip recognition (with live spectrogram, constellation, and offset-histogram visualization) and batch-mode CSV output. Live deployment link and source code are included in the Q3 report.

---

## ⚙️ Running the Notebooks

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install numpy scipy matplotlib jupyter streamlit
jupyter notebook
```

Each notebook is self-contained — open it under its corresponding question folder and run top to bottom. (Place the original input image/audio assets provided by the course in the same folder as the notebook before running, since the raw dataset is not redistributed here per the assignment's dataset-usage policy.)

---

## ⚠️ Academic Integrity Notice

This repository documents original coursework submitted for **EE200: Signals, Systems and Networks**, IIT Kanpur. It is shared for portfolio and reference purposes. If you are currently enrolled in this or an equivalent course, please consult your institution's academic integrity policy before reusing any part of this work.

---

<div align="center">

**Made with 🌊 Fourier Transforms, ☕ caffeine, and a healthy respect for the Nyquist limit.**

</div>

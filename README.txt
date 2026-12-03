# Diphone Concatenative Synthesizer

Concatenative text-to-speech (TTS) / diphone synthesizer built in **Python** integrated with **Praat** (tested with Praat `6.2.23`). Given an input sequence following defined phonetic/character rules, the system validates the sequence, generates diphone units (marking stressed vowels with `A` and appending `-`), concatenates their `.wav` segments, and optionally applies question prosody by modifying pitch contours (`PitchTier`) and resynthesizing the audio.

## How It Works

1. **Sequence Validation (`comprobarSecuencia`):** checks character set constraints (`aAbflmts?`), maximum length (`<= 30`), initial/final character rules, and disallowed combinations (`ms`).
2. **Diphone Generation (`generarDifonos`):** splits the validated sequence into diphones (including boundary diphones with `_`) and appends `-` when an accented vowel (`A`) is involved.
3. **Concatenation (`concatenarDifonos`):** loads the corresponding `.wav` diphone files from `difonos/` using `pydub` (`AudioSegment`) and concatenates them into the output `.wav` file.
4. **Question Prosody & Resynthesis (`modificarPregunta`):** if the sequence ends with `?`, it extracts a `PitchTier` (50–300 Hz) via `extraer-pitch-track.praat`, progressively scales pitch values over the final `2.0` seconds (`factor_final = 1.5`), saves `<output>-pregunta.PitchTier`, and resynthesizes `<output>-pregunta.wav` via `reemplazar-pitch-track.praat`.

> **Design Note:** Diphone concatenation was initially attempted in Praat scripting, but was moved to Python due to Praat script limitations while keeping Praat for pitch extraction and resynthesis.

## Requirements

* **Praat** (tested with version `6.2.23`, accessible on system `PATH` as `praat`)
* **Python 3** with dependencies:
  * `pydub`
  * `playsound`
  * `librosa`
  * `numpy`
  * `soundfile`
* **Praat scripts:** `extraer-pitch-track.praat` and `reemplazar-pitch-track.praat`
* **Diphone inventory:** `.wav` files inside `difonos/` matching generated diphone names

## Usage

Run the script from the command line passing the output base filename and the input sequence:

```bash
python [script_name].py <output_name> <sequence>
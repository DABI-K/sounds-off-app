"""Words the app shows: what each defect is, how to fix it, and the colours that stand for each class."""

ORDER = ["clean", "wind", "hum", "clipping", "noise"]
LABEL = {"clean": "Clean", "wind": "Wind rumble", "hum": "Mains hum", "clipping": "Clipping", "noise": "Background noise"}
# Checked for colour-blind readers; every chart also names the class in text, so colour is never the only cue.
COLOR = {"clean": "#2a78d6", "wind": "#1baf7a", "hum": "#eb6834", "clipping": "#e34948", "noise": "#6250d6"}

HEARD = {
    "clean": "No defect stands out. The speech sounds like it was recorded in a quiet room.",
    "wind": "Low, uneven rumble: wind hitting the microphone.",
    "hum": "A steady low tone at 50 or 60 Hz: usually a power or grounding problem.",
    "clipping": "The loud parts are cut flat: the recording level was too high.",
    "noise": "Steady background sound (fan, air conditioning, traffic) under the voice.",
}
FIX = {
    "clean": "Nothing to fix. Keep the recording as it is.",
    "wind": "Apply a high-pass filter around 80 to 120 Hz. Next time, use a foam windscreen or turn away from the wind.",
    "hum": "Apply a notch filter at 50 or 60 Hz and its harmonics (a 'de-hum' tool). Next time, try another outlet "
           "or unplug chargers near the microphone.",
    "clipping": "Run a de-clipper. Clipping cannot be fully undone, so re-record if you can, with the input gain lower.",
    "noise": "Use noise reduction (spectral denoise). Next time, switch off the fan or move away from the source.",
}

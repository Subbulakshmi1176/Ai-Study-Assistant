import librosa
import numpy as np

def extract_features(path, sr=22050):
    y, sr = librosa.load(path, sr=sr)

    # Energy (RMS)
    rms = librosa.feature.rms(y=y).mean()

    # Tempo (beats per minute)
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    tempo_values = librosa.beat.tempo(onset_envelope=onset_env, sr=sr)
    tempo = float(tempo_values[0]) if len(tempo_values) > 0 else 0.0

    # Pitch features using YIN
    try:
        f0 = librosa.yin(y, fmin=50, fmax=500, sr=sr)
        f0 = f0[~np.isnan(f0)]
        pitch_mean = float(np.mean(f0)) if len(f0) else 0.0
        pitch_std = float(np.std(f0)) if len(f0) else 0.0
    except Exception:
        pitch_mean = 0.0
        pitch_std = 0.0

    # Speaking rate approximation
    duration = librosa.get_duration(y=y, sr=sr)
    if duration > 0:
        onsets = librosa.onset.onset_detect(y=y, sr=sr)
        rate = len(onsets) / duration
    else:
        rate = 0.0

    return {
        "rms": float(rms),
        "tempo": float(tempo),
        "pitch_mean": float(pitch_mean),
        "pitch_std": float(pitch_std),
        "rate": float(rate),
        "duration": float(duration),
    }


def heuristics_to_emotion(feat):
    rms = feat["rms"]
    tempo = feat["tempo"]
    pitch_std = feat["pitch_std"]
    rate = feat["rate"]

    score_stressed = 0.0
    score_bored = 0.0
    score_confident = 0.0

    # Stressed
    score_stressed += np.clip((rms - 0.01) / 0.04, 0, 1) * 0.3
    score_stressed += np.clip((tempo - 120) / 120, 0, 1) * 0.3
    score_stressed += np.clip(pitch_std / 100, 0, 1) * 0.2
    score_stressed += np.clip(rate / 5, 0, 1) * 0.2

    # Bored
    score_bored += np.clip((0.008 - rms) / 0.008, 0, 1) * 0.4
    score_bored += np.clip((80 - tempo) / 80, 0, 1) * 0.3
    score_bored += np.clip((0.8 - rate) / 0.8, 0, 1) * 0.3

    # Confident
    score_confident += np.clip((rms - 0.008) / 0.04, 0, 1) * 0.35
    score_confident += np.clip((tempo - 90) / 80, 0, 1) * 0.25
    score_confident += np.clip(1 - (pitch_std / 80), 0, 1) * 0.2
    score_confident += np.clip((rate - 0.5) / 4.5, 0, 1) * 0.2

    scores = {
        "stressed": float(score_stressed),
        "bored": float(score_bored),
        "confident": float(score_confident),
    }

    total = sum(scores.values()) + 1e-9
    for k in scores:
        scores[k] = scores[k] / total

    emotion = max(scores, key=lambda k: scores[k])
    confidence = scores[emotion]

    return emotion, confidence, scores


def suggestion_for_emotion(emotion):
    suggestions = {
        "stressed": {
            "title": "Take a Short Break",
            "text": "You sound stressed. Try a 5-minute break, deep breathing, and a 25-min Pomodoro."
        },
        "bored": {
            "title": "Switch Your Study Method",
            "text": "You sound bored. Change topics, try active recall, or set a 10-minute challenge."
        },
        "confident": {
            "title": "Great Energy!",
            "text": "You sound confident. Keep going — revise notes or teach someone."
        },
    }
    return suggestions.get(emotion, suggestions["bored"])


def analyze_audio(path):
    feats = extract_features(path)
    emotion, confidence, scores = heuristics_to_emotion(feats)
    suggestion = suggestion_for_emotion(emotion)

    return {
        "emotion": emotion,
        "confidence": round(float(confidence), 3),
        "scores": {k: round(float(v), 3) for k, v in scores.items()},
        "features": feats,
        "suggestion": suggestion,
    }

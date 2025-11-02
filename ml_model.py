import os, json, random
MODEL_PATH = os.environ.get("ML_MODEL_PATH","model.pkl")

def predict_confidence(signal):
    rsi = signal.get('rsi',50)
    vol_ratio = (signal.get('vol',1) / (signal.get('vol_avg',1)+1e-9))
    ema_diff = abs(signal.get('ema5',0) - signal.get('ema20',0))
    score = 0.0
    if signal['side']=="BUY":
        score += max(0, (40 - rsi)/40)
    else:
        score += max(0, (rsi - 60)/40)
    score += min(0.5, (vol_ratio-1)/2)
    score += min(0.3, ema_diff/10)
    score = max(0.0, min(0.99, score / 1.2))
    return round(score, 3)

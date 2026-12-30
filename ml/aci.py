"""The safety margin on top of a prediction: adaptive conformal inference, ACI (Gibbs & Candès, 2021).

A score says how far the truth was above the prediction, in MiB. The scores come from predictions for setups the model wasn't trained on. The margin at each
second is their (1 - alpha_t) quantile, and ACI moves alpha_t:
    alpha_(t+1) = alpha_t + GAMMA x (TARGET - miss)      miss = 1 if the bound was too low, else 0
so a miss widens the margin and every quiet second narrows it a little. The truth for a second is known only 30 s later, so the update is 30 s late.
"""
import numpy as np

TARGET, AHEAD = 0.01, 30


def bounds(pred, known, scores, gamma, target=TARGET):
    """The bound for each second of one run, in time order. known: the label worked out from what is known 30 s later. gamma=0: a fixed margin."""
    scores, alpha, out = np.sort(scores), target, np.empty(len(pred))
    for i in range(len(pred)):
        if i >= AHEAD and gamma:
            alpha += gamma * (target - (known[i - AHEAD] > out[i - AHEAD]))
        level = 1 - alpha
        # below 0 or above 1 there is no quantile: take the largest or the smallest score seen
        out[i] = pred[i] + scores[int(np.clip(np.ceil(level * (len(scores) + 1)) - 1, 0, len(scores) - 1))]
    return out

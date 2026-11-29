"""
Inference module for the GPT-2 sentiment classifier trained by Renato.

Oscar imports this in his web app. It needs only the folder
`modelo_entrenado_renato/` (saved by Section 16 of the notebook) or a
Hugging Face Hub repo id to work.

Model:  GPT-2 (gpt2) fine-tuned for binary sentiment classification
        on Amazon product reviews (amazon_polarity).
Labels: {0: NEGATIVE, 1: POSITIVE}

Author:  Renato Bustamante (model training)
Branch:  renato-model-training
Assessment: ISY503 Assessment 3
"""

from typing import Dict, List, Union

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# ---------------------------------------------------------------------------
# 1. Model path
# ---------------------------------------------------------------------------
# Local folder (default): place modelo_entrenado_renato/ next to this file.
# Hugging Face Hub: replace with the repo id, e.g.
#   MODEL_PATH = "tu-usuario/gpt2-sentiment-amazon-v1"
MODEL_PATH = "natebraham744/gpt2-sentiment-amazon-v1"
#Point inference to HF Hub model

# Maximum token length. Matches the value used during training (Section 4 of
# the notebook), so inference stays in-distribution.
MAX_LENGTH = 512

# ---------------------------------------------------------------------------
# 2. Load the tokenizer and the trained model (run once, at import time)
# ---------------------------------------------------------------------------
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)

# GPT-2 has no pad token by default; if the saved tokenizer does not declare
# one, I add it (matches the training config in Section 8 of the notebook).
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token
tokenizer.padding_side = "right"   # GPT-2 is a decoder-only model

model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
model.config.pad_token_id = tokenizer.pad_token_id
model.eval()   # inference mode: disables dropout


# ---------------------------------------------------------------------------
# 3. Prediction function
# ---------------------------------------------------------------------------
def predict_sentiment(text: Union[str, List[str]]) -> Union[Dict, List[Dict]]:
    """
    Predict the sentiment of one review or a list of reviews in English.

    Args:
        text: a single review string, or a list of review strings.

    Returns:
        For a single string:
            {'label': 'POSITIVE'|'NEGATIVE', 'confidence': float, 'probabilities': dict}
        For a list: a list of results in the same format, in the same order.
    """
    single = isinstance(text, str)
    texts = [text] if single else text

    inputs = tokenizer(
        texts,
        return_tensors="pt",
        truncation=True,
        max_length=MAX_LENGTH,
        padding=True,
    )

    # Inference without gradients: faster and uses less memory.
    with torch.no_grad():
        logits = model(**inputs).logits
        probs = torch.softmax(logits, dim=-1)

    results = []
    for i in range(len(texts)):
        pred_id = torch.argmax(probs[i]).item()
        results.append(
            {
                "label": model.config.id2label[pred_id],
                "confidence": float(probs[i][pred_id]),
                "probabilities": {
                    model.config.id2label[j]: float(probs[i][j])
                    for j in range(probs.shape[1])
                },
            }
        )
    return results[0] if single else results


# ---------------------------------------------------------------------------
# 4. Self-test (run: python inference.py)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    pruebas = [
        "This product is amazing, I love it!",
        "Terrible quality, broke after one day.",
        "It works as expected, nothing special.",
    ]
    for t, r in zip(pruebas, predict_sentiment(pruebas)):
        print(f"'{t}'")
        print(f"  -> {r['label']} (confidence: {r['confidence']:.2%})")
        print(f"     probabilities: {r['probabilities']}")
        print()


# Renato — Model Training Deliverables (GPT-2)

**Branch:** `renato-model-training`
**Author:** Renato Bustamante
**Assessment:** ISY503 Assessment 3 — Intelligent Systems
**Base model:** `gpt2` (GPT-2 small, ~124M parameters)

---

## 1. What is in this delivery

| File | Description | For whom |
|---|---|---|
| `Renato_Model_Training.ipynb` | Training notebook (GPT-2 fine-tuning, loss curves, confusion matrix, metrics, error analysis) | Assessor + Oscar |
| `inference.py` | Standalone inference module. Oscar imports it in his web app | Oscar |
| `README_entrega.md` | This file — every artifact, the GitHub layout, and how to load the model | Oscar + assessor |
| `Ethics_Considerations_Renato.docx` | Ethical considerations for my section (GPT-2 / WebText bias, decoder-only limits, amazon_polarity, env cost) | Assessor |
| `Individual_Contribution_Report_Renato.docx` | 250-word individual contribution report + team percentages | Assessor |
| `Renato_Slides.pptx` | Presentation slides for my section | Group / assessor |
| `modelo_entrenado_renato/` | Trained model files (~500 MB) — see Section 5 | Oscar |

---

## 2. My role in the team pipeline

```
Carlos (EDA + split)  ->  Heidy (HF preprocessing)  ->  Renato (model + training)  ->  Oscar (web app)
```

- **My input:** the preprocessed dataset from Heidy (`DatasetDict` with `train` / `validation` / `test`). While Heidy finalizes her part, the notebook falls back to the public `amazon_polarity` dataset so the pipeline runs end to end today.
- **My output:** the fine-tuned GPT-2 model + the `inference.py` module that Oscar plugs into his app.

---

## 3. Where to upload everything

There are three places, each with a different purpose:

| Place | What goes there | Why |
|---|---|---|
| **GitHub** (team repo) | Notebooks, `inference.py`, README, ethics docx, report docx, slides | Version control + collaboration evidence (the brief requires Git) |
| **Hugging Face Hub** | The model weights (`model.safetensors`, ~500 MB) | GitHub blocks files > 100 MB; the Hub is the industry-standard place for model weights, free and versioned |
| **Google Drive** (optional) | Backup of `modelo_entrenado_renato/` + the notebook with executed outputs | Insurance against a Colab reset; not the primary home |

### Upload order (recommended)

1. **GitHub first.** Commit the notebook, `inference.py`, README, ethics, report and slides to your branch `renato-model-training`. This is the evidence of your work.
2. **Train in Colab.** Run the notebook end to end on a T4 GPU (`DEBUG_MODE = False`).
3. **Push the model to HF Hub.** Use Section 17.1 of the notebook (`push_to_hub`). The weights now live at `https://huggingface.co/tu-usuario/gpt2-sentiment-amazon-v1`.
4. **Update `inference.py`** with the HF Hub repo id (one line) and copy it to Oscar's branch.
5. **Open a Pull Request** from `renato-model-training` to `main`, get it reviewed, and merge.
6. **Slides + reports** go to `main` at the end (the `presentations/` and `reports/` folders).

---

## 4. GitHub folder structure

```
ISY503-A3-team-repo/                      main = integrated, working app
├── README.md                             project overview + links to each section
├── .gitignore                            ignores modelo_entrenado_*/, __pycache__, data/, .ipynb_checkpoints
│
├── data-eda/                  <- Carlos     branch: carlos-data-eda
│   ├── Carlos_Data_EDA.ipynb
│   └── eda_findings.md
│
├── data-preprocessing/        <- Heidy      branch: heidy-hf-preprocessing
│   ├── Heidy_Data_Preprocessing.ipynb
│   └── heidy_data/            (tokenized DatasetDict, or pushed to HF Hub)
│
├── model-training/            <- Renato     branch: renato-model-training   *** THIS IS ME ***
│   ├── Renato_Model_Training.ipynb
│   ├── inference.py
│   ├── README_entrega.md
│   └── Ethics_Considerations_Renato.docx
│
├── evaluation-app/            <- Oscar      branch: oscar-evaluation-app
│   ├── app.py
│   ├── inference.py           (copied from Renato's branch)
│   └── templates/
│
├── presentations/             merged to main at the end
│   └── Renato_Slides.pptx
│
└── reports/                   individual 250-word reports
    └── Individual_Contribution_Report_Renato.docx
```

**Branches** (one per person, from the team agreement):
`carlos-data-eda` · `heidy-hf-preprocessing` · `renato-model-training` · `oscar-evaluation-app`

**Workflow:** branch → descriptive commits → pull request → review → merge to `main`.
Each person commits their own work (the brief penalizes one person uploading everyone's code).

---

## 5. Trained model files (`modelo_entrenado_renato/`)

| File | Purpose |
|---|---|
| `config.json` | Model architecture and label mapping (`{0: NEGATIVE, 1: POSITIVE}`) |
| `model.safetensors` | Trained weights (~500 MB) |
| `vocab.json` + `merges.txt` | GPT-2 BPE tokenizer vocabulary (50,257 sub-tokens) |
| `tokenizer_config.json` | Tokenizer settings (pad token = eos) |
| `special_tokens_map.json` | Special token mapping |
| `training_args.bin` | Hyperparameters used for training |
| `test_metrics.json` | Final test metrics (single evaluation) |

> GitHub blocks files over 100 MB, so `model.safetensors` does **not** go in the repo. See Section 7.

---

## 6. How Oscar loads the model in his web app

### Option A — from the local folder (simplest)
Place the `modelo_entrenado_renato/` folder next to `inference.py`:
```python
from inference import predict_sentiment
print(predict_sentiment("This product is amazing!"))   # -> POSITIVE
print(predict_sentiment("Terrible quality, broke after one day."))  # -> NEGATIVE
```

### Option B — from the Hugging Face Hub (recommended for production)
After Section 17.1 of the notebook pushes the model, change one line in `inference.py`:
```python
MODEL_PATH = "tu-usuario/gpt2-sentiment-amazon-v1"
```
Then Oscar does not need to download any folder; `from_pretrained` fetches it the first time and caches it.

---

## 7. How to host the ~500 MB model

GitHub does not accept files larger than 100 MB, so `model.safetensors` cannot be committed directly. Choose one:

1. **Hugging Face Hub (recommended):** in the notebook run `trainer.push_to_hub("gpt2-sentiment-amazon-v1")` (Section 17.1). The weights live on HF and Oscar loads them with one line. Free, versioned, industry standard.
2. **Git LFS:** `git lfs install && git lfs track "*.safetensors"`, then commit normally. The file appears in the repo but is managed by LFS (1 GB free quota).
3. **Google Drive:** upload the folder, make it public, paste the link in this README. Works but no versioning.

---

## 8. Final metrics on the TEST set (single evaluation — golden rule)

> The test set was used **exactly once**, after all hyperparameter decisions were locked.

| Metric | Value |
|---|---|
| Accuracy  | [fill from notebook Section 15] |
| Precision | [fill from notebook Section 15] |
| Recall    | [fill from notebook Section 15] |
| F1        | [fill from notebook Section 15] |

Replace the placeholders with the printed numbers before the final commit.

---

## 9. How to reproduce

1. Open `Renato_Model_Training.ipynb` in Google Colab with a **GPU T4** runtime.
2. In Section 4, confirm `DEBUG_MODE = False` for the official run.
3. Run all cells end to end (~15-20 minutes on a T4 GPU for GPT-2 + max_len=512).
4. The trained model is saved in `./modelo_entrenado_renato/`.
5. (Optional) Push to the HF Hub with Section 17.1.

---

## 10. Key configuration (for the report and the presentation)

| Hyperparameter | Value | Justification |
|---|---|---|
| Base model | `gpt2` (small) | 124M params, decoder-only Transformer; justified model choice for the rubric |
| Learning rate | `2e-5` | Standard range for GPT-2 fine-tuning (Devlin et al., 2019; HF practice) |
| Epochs | 3 | Standard for Transformer fine-tuning; more tends to overfit (Sun et al., 2019) |
| Batch size (train) | 8 | Largest that fits in T4 memory with max_len=512 |
| Max sequence length | 512 | Covers long Amazon reviews without truncating mid-sentence |
| Weight decay | 0.01 | L2 regularization |
| Primary metric | F1 | Robust to class imbalance |
| Early stopping | patience = 2 | Stops if validation F1 does not improve for 2 epochs |
| Mixed precision | FP16 | Faster training, lower memory/energy on GPU |
| Tokenizer | BPE (GPT-2) | 50,257 sub-tokens; pad token set to `eos_token` |

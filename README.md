# ISY503 Assessment 3 – Amazon Review Sentiment Analysis

## Project Overview

This project was developed for **ISY503 – Intelligent Systems** at Torrens University Australia.

The objective is to build an end-to-end **Natural Language Processing (NLP)** system that classifies English Amazon product reviews as either **Positive** or **Negative**.

The final system combines:

- exploratory data analysis and data cleaning;
- train, validation and test preparation;
- Hugging Face tokenisation;
- GPT-2 fine-tuning for sequence classification;
- independent model evaluation and error analysis;
- robustness and ethical stress testing;
- a reusable inference module; and
- an interactive Streamlit web application.

The project follows a collaborative Git/GitHub workflow, with separate branches and contributions from each team member.

---

## Team Members

- Carlos Vargas
- Heidy Sanchez
- Renato Bustamante
- Oscar Palacios

---

## System Pipeline

The final workflow is:

```text
Amazon Reviews
      ↓
Data Loading and EDA
      ↓
Cleaning and Duplicate Removal
      ↓
Train / Validation / Test Split
      ↓
GPT-2 Tokenisation
      ↓
Fine-tuned GPT-2 Classifier
      ↓
Independent Evaluation
      ↓
Error and Robustness Analysis
      ↓
Inference Module
      ↓
Streamlit Web Application
```

---

## Dataset

The original labelled dataset contains **8,000 Amazon product reviews** distributed evenly across four product domains.

| Domain | Positive | Negative | Total |
|---|---:|---:|---:|
| Books | 1,000 | 1,000 | 2,000 |
| DVD | 1,000 | 1,000 | 2,000 |
| Electronics | 1,000 | 1,000 | 2,000 |
| Kitchen & Housewares | 1,000 | 1,000 | 2,000 |
| **Total** | **4,000** | **4,000** | **8,000** |

After duplicate removal, **7,852 unique reviews** remained.

The processed data was split using stratification by product domain and sentiment label:

- **Training:** 5,496 reviews
- **Validation:** 1,178 reviews
- **Test:** 1,178 reviews

The test set remained separate from model training and hyperparameter selection.

---

## Model

The final classifier uses **GPT-2** fine-tuned for binary sequence classification.

### Model configuration

- Base architecture: GPT-2
- Task: Binary sentiment classification
- Labels:
  - `0 = NEGATIVE`
  - `1 = POSITIVE`
- Maximum sequence length: 512 GPT-2 tokens
- Training epochs: 3
- Training batch size: 8
- Evaluation batch size: 16
- Learning rate: `2e-5`
- Weight decay: `0.01`
- Best model selection metric: Validation F1

The final trained model is hosted on Hugging Face:

**Hugging Face model:**  
https://huggingface.co/natebraham744/gpt2-sentiment-amazon-v1

The reusable inference implementation is available in:

```text
src/inference.py
```

---

## Evaluation Results

The final model was independently evaluated on the held-out test set of **1,178 reviews**.

| Metric | Result |
|---|---:|
| Accuracy | **94.48%** |
| Precision – Positive | **96.17%** |
| Recall – Positive | **92.77%** |
| F1 – Positive | **94.44%** |
| Misclassified reviews | **65** |

### Confusion Matrix Summary

- True Negatives: 561
- False Positives: 22
- False Negatives: 43
- True Positives: 552

The model produced more false negatives than false positives.

---

## Performance by Product Domain

Performance was not identical across the four product domains.

| Domain | Accuracy |
|---|---:|
| Electronics | **96.61%** |
| Kitchen & Housewares | **95.61%** |
| Books | **93.20%** |
| DVD | **92.49%** |

The difference between the best-performing and lowest-performing domains was approximately **4.12 percentage points**.

This variation indicates uneven performance across domains, but it should not automatically be interpreted as evidence of systematic bias.

---

## Review Length Analysis

The evaluation also examined model performance according to GPT-2 token length.

| Review Length | Accuracy |
|---|---:|
| ≤128 tokens | 95.10% |
| 129–256 tokens | 96.12% |
| 257–512 tokens | 92.72% |
| >512 tokens | 84.62% |

Performance decreased substantially for reviews above 512 tokens.

This does not prove that truncation alone caused the reduction. Longer reviews may also contain more complex or mixed information, and the number of reviews above 512 tokens was relatively small.

Because the inference module uses a maximum sequence length of 512 tokens, the Streamlit application prevents reviews longer than this limit from being analysed rather than silently truncating them.

---

## Confidence Analysis

The model can produce highly confident predictions even when those predictions are incorrect.

Of the **65 misclassified test reviews**, **52 errors had a model confidence score of at least 95%**.

Therefore:

> **Model confidence should not be interpreted as certainty or as the probability that a prediction is objectively correct.**

The Streamlit interface intentionally labels this value as a **Model confidence score**.

---

## Error Analysis

A manual review of selected high-confidence errors identified recurring patterns including:

- mixed or ambiguous sentiment;
- possible label or data-quality issues;
- product-versus-seller sentiment mismatch;
- sarcasm and complex language;
- long reviews affected by the sequence-length constraint; and
- some model errors without an obvious explanation.

An important distinction is that a disagreement between the model and the dataset label is not always necessarily a semantic model failure. Some reviews may contain noisy labels, multiple sentiment targets or ambiguous language.

Detailed evaluation outputs are stored in:

```text
outputs/evaluation/
```

---

## Robustness and Ethical Stress Testing

An exploratory handcrafted stress test was used to examine difficult language patterns.

Examples included:

- negation;
- reversal and contrast;
- sarcasm;
- idiomatic expressions;
- slang;
- mixed or neutral sentiment;
- domain shift; and
- double negation.

The model handled some contrast/reversal examples successfully but showed weaker behaviour for several examples involving:

- sarcasm;
- slang;
- idiomatic expressions; and
- complex double negation.

These handcrafted examples are **exploratory** and should not be interpreted as a representative benchmark of overall model accuracy.

They are intended to identify possible robustness limitations requiring further testing before real-world deployment.

---

## Streamlit Web Application

The project includes an interactive Streamlit application:

```text
app.py
```

The application allows users to enter an English product review and receive:

- predicted sentiment;
- model confidence score;
- Positive class score;
- Negative class score;
- GPT-2 token count; and
- explanations of model limitations and evaluation findings.

### Application safeguards

The interface includes several safeguards derived from the independent evaluation.

#### 512-token input protection

Reviews above 512 GPT-2 tokens are blocked rather than silently truncated.

#### Token-limit warning

Reviews approaching the 512-token limit display a warning.

#### Empty-input validation

The analysis button remains disabled when no valid review has been entered.

#### Binary-class limitation

The interface explains that the model only supports:

- Positive
- Negative

Neutral or mixed reviews must therefore be forced into one of these categories.

#### Responsible confidence interpretation

The interface explains that a high confidence score does not guarantee correctness.

---

## Application Testing

The Streamlit application was functionally tested with several scenarios.

| Test | Expected Behaviour | Result |
|---|---|---|
| Positive review | Positive prediction | ✅ Passed |
| Negative review | Negative prediction | ✅ Passed |
| Mixed review | Binary prediction with limitation communicated | ✅ Passed |
| Empty review | Analysis disabled | ✅ Passed |
| Review near 512 tokens | Warning displayed, analysis allowed | ✅ Passed |
| Review above 512 tokens | Error displayed, analysis blocked | ✅ Passed |

The tests confirm that the interface, inference module and Hugging Face model operate together successfully.

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/elfrontman/assesment3_is.git
cd assesment3_is
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The main dependencies include:

- PyTorch
- Transformers
- Hugging Face Datasets
- Evaluate
- Accelerate
- pandas
- NumPy
- scikit-learn
- Streamlit

---

## Running the Inference Module

The model inference module can be tested independently with:

```bash
python src/inference.py
```

The first execution may download the trained model from Hugging Face.

---

## Running the Web Application

Start the Streamlit application with:

```bash
streamlit run app.py
```

Streamlit will normally make the application available locally at:

```text
http://localhost:8501
```

---

## Public Deployment

The final application is intended to be deployed using **Streamlit Community Cloud** after the completed project is merged into the `main` branch.

**Public application URL:**  
_To be added after deployment._

---

## Repository Structure

```text
assesment3_is/
│
├── app.py
│
├── requirements.txt
├── README.md
├── README_entrega.md
│
├── data/
│   └── processed/
│
├── docs/
│
├── notebooks/
│   ├── 01_data_loading_and_eda.ipynb
│   ├── 02_preprocessing_huggingface.ipynb
│   ├── 03-Renato_Model_Training.ipynb
│   └── 04_evaluation_error_analysis.ipynb
│
├── outputs/
│   ├── eda_figures/
│   ├── preprocessing/
│   └── evaluation/
│
└── src/
    └── inference.py
```

---

## Team Contributions

### Carlos – Data and Exploratory Data Analysis

Primary responsibilities included:

- data loading and organisation;
- exploratory data analysis;
- domain and class-distribution analysis;
- duplicate analysis;
- review-length analysis;
- initial cleaning and data-quality investigation.

### Heidy – Preprocessing and Hugging Face Preparation

Primary responsibilities included:

- train, validation and test splitting;
- stratified dataset preparation;
- GPT-2 tokenisation;
- attention masks;
- padding and truncation;
- preparation of datasets for model training.

### Renato – Model Training and Inference

Primary responsibilities included:

- model selection;
- GPT-2 configuration;
- fine-tuning;
- validation;
- training hyperparameters;
- final model upload to Hugging Face;
- reusable `src/inference.py` implementation.

### Oscar – Independent Evaluation and Web Application

Primary responsibilities included:

- independent test-set evaluation;
- accuracy, precision, recall and F1 analysis;
- confusion matrix analysis;
- product-domain analysis;
- review-length analysis;
- high-confidence error analysis;
- manual error analysis;
- exploratory ethical and robustness stress testing;
- evaluation output generation;
- Streamlit interface design and implementation;
- input safeguards and responsible prediction communication;
- application integration and functional testing.

---

## Responsible Use and Limitations

This system is an academic prototype and should not be treated as a production-ready sentiment-analysis service.

Important limitations include:

- only Positive and Negative classes are supported;
- mixed and neutral sentiment are not represented directly;
- performance varies across product domains;
- reviews above 512 GPT-2 tokens are outside the application's supported input length;
- model confidence does not guarantee correctness;
- sarcasm, slang, idioms and complex negation may reduce reliability;
- performance on substantially different domains has not been established;
- dataset labels may contain ambiguity or noise.

The model should therefore be used as a decision-support or educational tool rather than as an unquestionable source of truth.

---

## Version Control

The project uses Git and GitHub for collaborative development.

Main working branches included:

```text
carlos-data-eda
heidy-hf-preprocessing
renato-model-training
oscar-evaluation-app
```

The workflow follows:

```text
Branch
   ↓
Individual commits
   ↓
Pull request
   ↓
Review and integration
   ↓
main
```

This structure provides evidence of individual contributions while maintaining an integrated group project.

---

## Course

**ISY503 – Intelligent Systems**  
Torrens University Australia  
Assessment 3 – Group Project

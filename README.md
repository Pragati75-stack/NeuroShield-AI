# 🧠 NeuroShield AI

### Explainable Stroke-Likelihood Estimation with Machine Learning, Deep Learning & SHAP

*Predict • Explain • Understand*

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-F7931E?style=flat-square&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![TabNet](https://img.shields.io/badge/TabNet-Deep_Learning-0A7E8C?style=flat-square)](https://github.com/dreamquark-ai/tabnet)
[![SHAP](https://img.shields.io/badge/SHAP-Explainable_AI-8B5CF6?style=flat-square)](https://github.com/shap/shap)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
![Status](https://img.shields.io/badge/Status-In_Development-orange?style=flat-square)
[![Live Demo](https://img.shields.io/badge/Live_Demo-Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://neuroshield.streamlit.app/)

### 🚀 [Try the live demo →](https://neuroshield.streamlit.app/)

> ⚠️ **Disclaimer:** NeuroShield AI is an academic research project for risk assessment and awareness. It is **not a medical diagnostic system** and does not replace professional medical advice.

**An academic research project exploring stroke-likelihood estimation from health and lifestyle survey data using Machine Learning, Deep Learning, and Explainable AI.**

---

## Table of Contents

- [About the Project](#about-the-project)
- [Live Demo](#live-demo)
- [What We're Building](#what-were-building)
- [Project Pipeline](#project-pipeline)
- [Dataset](#dataset)
- [Exploratory Data Analysis](#exploratory-data-analysis)
- [Machine Learning](#machine-learning)
- [Deep Learning](#deep-learning)
- [Results](#results)
- [Explainable AI](#explainable-ai)
- [Limitations](#limitations)
- [Planned Application](#planned-application)
- [Getting Started](#getting-started)
- [Development Progress](#development-progress)
- [Project Structure](#project-structure)
- [Research](#research)
- [Team](#team)
- [License](#license)

---

## About the Project

**NeuroShield AI** is an academic research project that estimates the likelihood of stroke from patient health and lifestyle data.

Rather than treating machine learning as a black box, the project pairs **prediction with explainability**. It uses SHAP to show which factors drive each model's output, so results are not just accurate but interpretable.

The project is being developed as both:

> **a predictive ML/DL system** and **an explainable, healthcare-oriented application**

---

## Live Demo

A model demo is **live now**: **[neuroshield.streamlit.app](https://neuroshield.streamlit.app/)**

- Built with **Streamlit** and deployed on Streamlit Community Cloud
- Showcases the trained stroke-likelihood model
- Standalone: it does **not** use the backend or frontend in this repository, which are still being built (see [Planned Application](#planned-application))

---

## What We're Building

### 🤖 Prediction
- Classical ML models (Logistic Regression, HistGradientBoosting, Random Forest)
- Deep learning model (TabNet)
- ML vs. DL model comparison
- Stroke-likelihood probability scoring
- Threshold tuning for imbalanced data
- Performance evaluation with class-sensitive metrics

### 💡 Explainability
- SHAP-based explanations
- Global feature importance
- Individual (local) prediction explanations
- Transparent, auditable predictions

### 🌐 Application
- ✅ **Streamlit model demo (live)**
- 🔄 **Full-stack application (in development):**
  - React frontend
  - Spring Boot backend
  - FastAPI model-serving layer
  - PostgreSQL database

### 📄 Research
- Literature review
- ML vs. DL comparison
- Explainable AI analysis
- Practical healthcare application

---

## Project Pipeline

| Stage | Step                      |
| ----- | ------------------------- |
| 01    | Data Preprocessing        |
| 02    | Exploratory Data Analysis |
| 03    | ML Model Training         |
| 04    | Model Evaluation          |
| 05    | Deep Learning             |
| 06    | ML vs. DL Comparison      |
| 07    | Final Model Selection     |
| 08    | SHAP Explainability       |
| 09    | Model Deployment (Streamlit demo live; full deployment in progress) |
| 10    | Web Application (in development) |

---

## Dataset

The project uses the **[CDC Behavioral Risk Factor Surveillance System (BRFSS)](https://www.cdc.gov/brfss/)** 2023 survey data, a large annual U.S. health survey covering demographics, health conditions and lifestyle behaviours.

| Item | Details |
| ---- | ------- |
| Source | CDC BRFSS 2023 |
| Target | Self-reported stroke history |
| Test set | 86,311 records (3,668 stroke cases, ≈4.25%) |
| Class balance | Highly imbalanced, so accuracy alone is misleading |

### Target

| Value | Meaning   |
| ----- | --------- |
| `0`   | No Stroke |
| `1`   | Stroke    |

### Main Features

`<List the BRFSS variables used, e.g. Age · Sex · Hypertension · Heart Disease · Diabetes · BMI · Smoking Status · Physical Activity · General Health · Sleep Duration · High Cholesterol>`

Preprocessing details are documented in [`Documentation/Data_cleaning.md`](Documentation/Data_cleaning.md) and [`Documentation/data_collection.md`](Documentation/data_collection.md).

> **Note:** BRFSS is a cross-sectional, self-reported survey. The models therefore estimate the likelihood of *reported stroke history* from current health and lifestyle factors, not future stroke incidence. See [Limitations](#limitations).

---

## Exploratory Data Analysis

The EDA stage focuses on understanding the dataset and identifying patterns associated with stroke, including:

- Dataset overview and missing-value analysis
- Stroke class distribution
- Age, BMI, and other key variable distributions
- Stroke rate by hypertension, heart disease, diabetes, and smoking status
- Correlation analysis and pair plots

These findings feed directly into the accompanying research paper. See [`Documentation/Exploratory_Data_Analysis_Documentation.md`](Documentation/Exploratory_Data_Analysis_Documentation.md) for details.

---

## Machine Learning

The classical machine learning pipeline evaluates multiple classification models:

| Model                | Role                            |
| -------------------- | ------------------------------- |
| Logistic Regression  | Baseline classification         |
| HistGradientBoosting | Gradient-boosted classification |
| Random Forest        | Ensemble classification         |

Models are evaluated using **Accuracy, Precision, Recall, F1-score, ROC-AUC, PR-AUC, and Confusion Matrix**.

> Because stroke data is highly imbalanced, **accuracy alone is not used to judge model performance**. A model that never predicts a stroke already scores about 95.7% accuracy on this test set. Greater emphasis is placed on Recall, F1-score, ROC-AUC and PR-AUC, and the decision threshold is **tuned on validation data** instead of using the default 0.50.

See [`Documentation/Model_Training_Documentation.md`](Documentation/Model_Training_Documentation.md) for the full methodology.

---

## Deep Learning

The project extends the classical pipeline with **TabNet**, a deep learning architecture designed for tabular data. The deep learning experiments investigate whether a neural approach can improve stroke prediction on imbalanced data.

TabNet is evaluated with the same core classification metrics as the classical models, enabling a consistent comparison. See [`Documentation/DeepLearning_Documentation.md`](Documentation/DeepLearning_Documentation.md) for details.

---

## Results

All results below are on the held-out test set (86,311 records, 3,668 stroke cases). Decision thresholds were chosen on validation data, not on the test set.

| Model | Threshold | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
| ----- | --------- | -------- | --------- | ------ | -- | ------- | ------ |
| ML model (default threshold) | 0.5000 | 0.9574 | 0.0000 | 0.0000 | 0.000 | 0.827 | 0.188 |
| ML model (validation-tuned) | 0.0605 | 0.7889 | 0.1288 | 0.6884 | 0.217 | 0.827 | 0.188 |
| TabNet | 0.73 | 0.8951 | 0.1817 | 0.4190 | 0.2534 | 0.8197 | 0.1756 |

> Replace *ML model* with the name of the final classical model (Logistic Regression, HistGradientBoosting or Random Forest).

### Classification report: ML model (validation-tuned threshold)

```
              precision    recall  f1-score   support

           0     0.9829    0.7933    0.8780     82643
           1     0.1288    0.6884    0.2170      3668

    accuracy                         0.7889     86311
   macro avg     0.5558    0.7409    0.5475     86311
weighted avg     0.9466    0.7889    0.8499     86311
```

### Classification report: TabNet

```
              precision    recall  f1-score   support

           0       0.97      0.92      0.94     82643
           1       0.18      0.42      0.25      3668

    accuracy                           0.90     86311
   macro avg       0.58      0.67      0.60     86311
weighted avg       0.94      0.90      0.91     86311
```

### Key takeaways

- **Accuracy is misleading.** At the default 0.50 threshold, the ML model predicts no strokes at all (recall 0), yet reaches 95.7% accuracy, the same as always predicting "no stroke".
- **Threshold tuning matters.** Tuning the threshold raises recall from 0 to about 0.69, at the cost of precision. This suits a screening-style use case where missing a case is costlier than a false alarm.
- **ML vs. DL is not a clear win for either.** TabNet shows higher precision and F1 at its chosen threshold, but the two models are evaluated at different operating points (the ML model is tuned for recall, TabNet for a more balanced trade-off). On threshold-free metrics, the classical ML model is slightly ahead (ROC-AUC 0.827 vs. 0.820, PR-AUC 0.188 vs. 0.176).
- **PR-AUC is about 4x the baseline.** With a stroke prevalence of about 4.25%, a PR-AUC near 0.18 is roughly four times better than random, a useful but modest signal.
- **Precision is low.** At the tuned thresholds, roughly 13% (ML) and 18% (TabNet) of flagged cases are true positives. The models are suited to risk awareness and screening support, not diagnosis.

### Figures

<!-- Add figures from research_figures/, for example:
![ROC curves](research_figures/roc_curves.png)
![Confusion matrix](research_figures/confusion_matrix.png)
![SHAP summary](research_figures/shap_summary.png)
-->

---

## Explainable AI

NeuroShield AI uses **SHAP (SHapley Additive exPlanations)** to interpret model predictions and identify the factors influencing stroke-likelihood estimates.

| Analysis               | Purpose                                                                           |
| ---------------------- | --------------------------------------------------------------------------------- |
| **Global Explanation** | Identifies the features with the greatest overall influence on model predictions |
| **Local Explanation**  | Explains why a specific prediction was made for an individual case                |

SHAP analysis is applied to both the classical ML model and TabNet, providing overall feature importance and individual prediction explanations. Outputs are stored in [`models/shap/`](models/shap/).

The goal is to move from:

`Prediction → Explanation → Understanding`

---

## Limitations

- **Cross-sectional, self-reported data.** BRFSS records current health status and reported stroke history. The models estimate the likelihood of *having had* a stroke, not future risk, and some predictors (e.g. heart disease, general health) may be consequences of a stroke rather than causes.
- **Class imbalance.** Strokes make up about 4% of records. Even with threshold tuning, precision remains low and many flagged cases are false positives.
- **No clinical validation.** The models have not been validated on clinical data or in a clinical setting.
- **Survey bias.** Survey data can contain recall bias, non-response bias and a population mix that does not generalise to every region or group.
- **Not a diagnostic tool.** Outputs must not be used to make medical decisions.

---

## Planned Application

The [live Streamlit demo](https://neuroshield.streamlit.app/) shows the model today. In parallel, the main full-stack application is **currently in development**. It will add user input forms, stored prediction history and SHAP explanations on top of the model. The final system is designed as follows:

| Layer          | Technology  |
| -------------- | ----------- |
| Frontend       | React       |
| Backend        | Spring Boot |
| Model API      | FastAPI     |
| ML / DL        | Python      |
| Database       | PostgreSQL  |
| Explainability | SHAP        |

### Planned User Flow

**Health Information** → **Risk Prediction** → **Risk Probability / Category** → **SHAP Explanation** → **Prediction History**

---

## Getting Started

> Just want to try the model? Use the **[live demo](https://neuroshield.streamlit.app/)**, with no installation needed. The steps below are for running the notebooks locally.

### Prerequisites

- Python 3.9+ (use the version your notebooks were developed with)
- [Git LFS](https://git-lfs.com/), since large data and model files may be stored with Git LFS
- Jupyter Notebook or JupyterLab

### Installation

```bash
# Clone the repository
git clone https://github.com/Pragati75-stack/NeuroShield-AI.git
cd NeuroShield-AI

# Fetch large files (datasets / models)
git lfs install
git lfs pull

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run the notebooks

```bash
jupyter notebook notebooks/
```

| Notebook | Purpose |
| -------- | ------- |
| `01_preprocessing.ipynb` | Data preprocessing |
| `02_eda.ipynb` | Exploratory data analysis |
| `03_model_training.ipynb` | Classical ML training and evaluation |
| `04_deep_learning_preprocessing.ipynb` | Preprocessing for the deep learning pipeline |
| `DeepLearning.ipynb` | TabNet experiments |
| `04_shap_explainability.ipynb` / `SHAP_Model_Training.ipynb` | SHAP analysis for the ML model |
| `SHAP_DeepLearning_TabNet.ipynb` | SHAP analysis for TabNet |

> **Note:** Saved models (`.pkl`) can fail to load across different scikit-learn versions. Use the versions pinned in `requirements.txt`.

> 🚧 Instructions for running the API and frontend will be added once the backend and model-serving layers are finalized.

---

## Development Progress

| Stage                     | Status |
| ------------------------- | ------ |
| Data Preprocessing        | ✅      |
| Exploratory Data Analysis | ✅      |
| ML Model Training         | ✅      |
| ML Model Evaluation       | ✅      |
| Deep Learning             | ✅      |
| ML vs. DL Comparison      | ✅      |
| Final Model Selection     | ⏳      |
| SHAP Explainability       | ✅      |
| Model Demo Deployment (Streamlit) | ✅ [Live](https://neuroshield.streamlit.app/) |
| Backend (Spring Boot + FastAPI)   | 🔄      |
| Frontend (React)                  | 🔄      |
| Database (PostgreSQL)             | ⏳      |
| Full-Stack Deployment             | ⏳      |
| Research Paper            | 🔄      |

**Legend:** ✅ Completed · 🔄 In Progress · ⏳ Upcoming

---

## Project Structure

```
NeuroShield-AI/
│
├── 📂 dataset/
│   ├── 📂 Document/                  # Dataset documentation & codebook
│   ├── 📂 raw/                       # Original datasets
│   └── 📂 processed/                 # Cleaned & transformed datasets
│
├── 📂 DeepLearning dataset/
│   ├── 📂 Original Dataset/          # Original deep learning dataset
│   └── 📂 Pre-processed Dataset/     # Preprocessed deep learning data
│
├── 📂 notebooks/
│   ├── 01_preprocessing.ipynb        # Data preprocessing
│   ├── 02_eda.ipynb                  # Exploratory data analysis
│   ├── 03_model_training.ipynb       # Machine learning models
│   ├── 04_deep_learning_preprocessing.ipynb
│   ├── 04_shap_explainability.ipynb  # Model explainability
│   ├── DeepLearning.ipynb            # Deep learning experiments
│   ├── SHAP_Model_Training.ipynb     # SHAP analysis (ML)
│   └── SHAP_DeepLearning_TabNet.ipynb
│
├── 📂 src/
│   ├── Preprocess.py                 # Data preprocessing pipeline
│   ├── Decode_xpt.py                 # XPT/SAS data processing
│   ├── html_to_json.py               # Codebook conversion
│   └── EDA.md                        # EDA documentation
│
├── 📂 models/
│   ├── stroke_model.pkl              # Trained ML model
│   ├── stroke_model_final.pkl        # Final model
│   ├── stroke_model_metadata.pkl     # Model metadata
│   ├── tabnet_stroke_model.zip       # TabNet model
│   ├── tabnet_metadata.pkl           # TabNet metadata
│   └── 📂 shap/                      # SHAP explainability outputs
│
├── 📂 research_figures/              # Research & visualization outputs
│
├── 📂 Documentation/
│   ├── Data_cleaning.md              # Data cleaning methodology
│   ├── data_collection.md            # Data collection methodology
│   ├── DeepLearning_Documentation.md # Deep learning methodology
│   ├── Exploratory_Data_Analysis_Documentation.md
│   └── Model_Training_Documentation.md
│
├── 📄 requirements.txt               # Python dependencies
├── 📄 .gitignore                     # Git exclusions
├── 📄 .gitattributes                 # Git LFS configuration
├── 📄 LICENSE                        # MIT License
└── 📄 README.md                      # Project documentation
```

---

## Research

NeuroShield AI is being developed alongside a research paper exploring:

**Machine Learning → Deep Learning → Explainable AI → Practical Application**

**Research focus:** stroke-likelihood estimation, ML model comparison, deep learning for tabular data, explainable AI, model evaluation on imbalanced data, and healthcare-oriented application design.

**Paper status:** In progress. A link and citation will be added here once available.

<!--
### Citation
```bibtex
@misc{neuroshield2026,
  title  = {NeuroShield AI: Explainable Stroke-Likelihood Estimation with Machine Learning and Deep Learning},
  author = {<authors>},
  year   = {2026},
  url    = {https://github.com/Pragati75-stack/NeuroShield-AI}
}
```
-->

---

## Team

| Name | Role | Links |
| ---- | ---- | ----- |
| `<Name>` | `<e.g. Data preprocessing, EDA, ML>` | [GitHub](https://github.com/Pragati75-stack) |
| `<Name>` | `<Role>` | `<Link>` |

---

## License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---

### 🧠 NeuroShield AI

**Predict. Explain. Understand.**

*An academic collaborative research project.*
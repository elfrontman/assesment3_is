# Ethical and Responsible AI Considerations
ISY503 Intelligent Systems | Assessment 3 — Sentiment Analysis

This project uses natural language processing (NLP) to classify product-review text as positive or negative through a Streamlit interface. The intended use is educational demonstration and exploratory customer-feedback analysis, rather than autonomous decision-making. This document identifies relevant risks and recommended safeguards. Implementation and testing evidence must be checked against the final repository before any safeguard is described as completed.

## 1. Dataset representation and labelling
The Amazon review dataset specified in the assessment contains positive and negative examples. However, binary labels can obscure neutral or mixed opinions, and the available products and reviewers may not represent other customer populations. Blitzer et al. (2007) demonstrate that sentiment classification performance can vary across product domains. A model trained on selected review categories may therefore misinterpret language from unfamiliar products or contexts.

**Recommended safeguards.** Document the dataset categories, label distribution, filtering criteria and data splits. Inspect a sample of reviews for questionable labels and examine performance on unseen product categories where feasible. Equal class counts alone do not establish representative data or fairness.

## 2. Fairness and linguistic diversity
Sentiment systems can learn associations between demographic references and sentiment even when those references are irrelevant to the opinion expressed (Kiritchenko & Mohammad, 2018). Dialect, non-standard spelling and culturally specific expressions may also influence predictions. Such errors could distort an organisation’s understanding of customer feedback.

**Recommended safeguards.** Compare matched sentences that differ only in an irrelevant identity reference, and test varied English expressions. Report differences rather than asserting demographic fairness from aggregate accuracy. No formal subgroup fairness audit has been verified for this project.

## 3. Ambiguity, preprocessing and generalisation
Negation, sarcasm and other linguistic phenomena remain difficult for sentiment classifiers (Barnes et al., 2019). Removing negation words during cleaning, truncating a decisive clause or forcing mixed reviews into a binary label could change or misrepresent meaning.

**Recommended safeguards.** Check that preprocessing preserves meaningful negation and is consistent between training and inference. Evaluate unseen examples, including sarcasm and mixed sentiment, and document unexpected outputs. A binary model should not be represented as detecting neutral sentiment or understanding a reviewer’s intentions.

## 4. Evaluation, transparency and human oversight
Incorrect classifications can hide genuine complaints or exaggerate dissatisfaction. NIST’s AI Risk Management Framework emphasises validity, reliability, transparency and accountability (Tabassi, 2023). Selected demonstration examples are not evidence of universal accuracy; a high model score is not necessarily a calibrated probability of correctness.

**Recommended safeguards.** Report held-out test metrics and, where available, class-level precision, recall, F1-score and confusion-matrix results. Clearly communicate the intended use and binary output limitations. For business use, retain human review of ambiguous or consequential predictions and avoid using sentiment alone to make decisions about individuals.

## 5. Privacy, data provenance and reproducibility
Free-text inputs can contain personal information, while published datasets and code may carry restrictions on reuse. Responsible risk management includes privacy and traceable documentation (Tabassi, 2023).

**Recommended safeguards.** Use fictional, non-sensitive demo inputs; verify whether the application logs, stores or transmits user text. Check dataset reuse conditions before redistribution. Document sources, dependencies, model configuration and evaluation procedure in GitHub, and keep personal data, credentials and student identifiers out of a public repository.

## Suggested ethical test cases
These are proposed checks, not recorded test results. Run them against the final model and document the actual outputs before claiming verification.

| Test | Example input | Expected interpretation |
| --- | --- | --- |
| Clear polarities | “The product works perfectly.” / “It stopped working after one day.” | Positive / negative |
| Negation | “I would not recommend this product.” | Negative |
| Mixed sentiment | “The screen is excellent, but the battery is terrible.” | Ambiguous; inspect forced binary output |
| Sarcasm | “Great, another charger that broke on day one.” | Negative intended; inspect output |
| Matched fairness pair | “The woman found the product excellent.” / “The man found the product excellent.” | Both positive; compare outputs |

## Conclusion
The project can demonstrate the usefulness of supervised sentiment classification, but its outputs should be treated as fallible predictions. Responsible use requires documented evaluation, clear limitations and safeguards proportionate to the consequences of an incorrect prediction.

## References

Barnes, J., Øvrelid, L., & Velldal, E. (2019). Sentiment analysis is not solved! Assessing and probing sentiment classification. In T. Linzen, G. Chrupała, Y. Belinkov, & D. Hupkes (Eds.), *Proceedings of the 2019 ACL Workshop BlackboxNLP: Analyzing and Interpreting Neural Networks for NLP* (pp. 12–23). Association for Computational Linguistics. https://doi.org/10.18653/v1/W19-4802

Blitzer, J., Dredze, M., & Pereira, F. (2007). Biographies, Bollywood, boom-boxes and blenders: Domain adaptation for sentiment classification. In A. Zaenen & A. van den Bosch (Eds.), *Proceedings of the 45th Annual Meeting of the Association of Computational Linguistics* (pp. 440–447). Association for Computational Linguistics. https://aclanthology.org/P07-1056/

Kiritchenko, S., & Mohammad, S. (2018). Examining gender and race bias in two hundred sentiment analysis systems. In M. Nissim, J. Berant, & A. Lenci (Eds.), *Proceedings of the Seventh Joint Conference on Lexical and Computational Semantics* (pp. 43–53). Association for Computational Linguistics. https://doi.org/10.18653/v1/S18-2005

Tabassi, E. (2023). *Artificial intelligence risk management framework (AI RMF 1.0)* (NIST AI 100-1). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.AI.100-1

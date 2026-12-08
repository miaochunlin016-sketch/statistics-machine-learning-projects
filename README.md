# Statistics & Machine Learning Projects

Two end-to-end data analysis projects in Python. Each folder is self-contained and documents its method, results, and known limitations, so the analysis can be checked and re-run from a clean environment.

## Projects

### 01 - Loan Default Prediction

Supervised binary classification on the Tianchi loan default dataset: 800,000 training rows with 47 features and 200,000 test rows. The notebook covers exploratory analysis, median/mode imputation, date and credit-history feature engineering, categorical encoding, and a head-to-head comparison of Decision Tree, Gradient Boosting and XGBoost on an 8:2 train/validation split.

Result: Gradient Boosting and XGBoost both reach a validation AUC of 0.72, while a single decision tree overfits and falls to 0.55. A known bug in the one-hot encoding step, which silently leaves four categorical columns as integers, is documented openly in the project README.

Folder: 01_loan_default - notebook: loan_default_analysis.ipynb

### 02 - Music Comment Analysis across Languages

Analysis of how comment activity on a music platform differs across Chinese, Cantonese, English, Japanese and Korean tracks. The pipeline goes from collection and cleaning through descriptive statistics, hypothesis testing, clustering and regression to visualisation, with an optional PySpark path for large-scale aggregation.

Result: a one-way ANOVA rejects equal comment volume across languages (F = 7.20, p = 0.00001), and a chi-square test shows language and comment level are not independent (p < 0.01). These figures come from the bundled 100-record sample used for the demo, not from a full crawl; comment counts in the millions are an artefact of the synthetic sample and are labelled as such in the project README.

Folder: 02_music_comments - entry point: main.py

## Tech stack

Python 3, pandas, NumPy, SciPy, scikit-learn, XGBoost, matplotlib, seaborn, PySpark for the optional distributed path.

## Reproducing

Each project folder has its own README with method notes, results and known limitations, plus a requirements.txt for dependencies. Raw datasets are not committed: the loan default data comes from the Tianchi competition page, and the music project ships a 100-record sample under 02_music_comments/data/sample_data.csv so that main.py runs out of the box.

## Author

miaochunlin016-sketch - MSc Biostatistics.

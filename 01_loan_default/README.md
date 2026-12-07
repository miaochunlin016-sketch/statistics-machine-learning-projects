# Loan Default Prediction

A binary classification project in Python that predicts loan default, covering exploratory data analysis, missing-value imputation, feature engineering, and comparison of multiple models.

## Data

- Source: Tianchi "Intro to Financial Risk Control — Loan Default Prediction" dataset (train.csv / testA.csv / sample_submit.csv)
- Training set: 800,000 rows × 47 features (label included); test set: 200,000 rows × 46 features
- Target variable isDefault; positive (default) rate is 19.95%, roughly 1:4 — mildly imbalanced
- Missing values concentrate in employmentLength (46,799), n0 to n14 (roughly 40,270 each, n11 up to 69,752), revolUtil (531), and pubRecBankruptcies (405)

## Method

- Preprocessing: numeric columns imputed with the training-set median, categorical columns with the mode; issueDate converted to days since 2007-06-01; employmentLength encoded as an integer from 0 to 10; earliesCreditLine reduced to the earliest credit-line year
- Encoding: grade mapped from A to G into 1 to 7, subGrade encoded with LabelEncoder, and homeOwnership, verificationStatus, purpose, regionCode attempted with one-hot encoding
- Models: Decision Tree, Gradient Boosting (sklearn GradientBoosting), XGBoost
- Evaluation: an 8:2 train/validation split with random_state 42, comparing accuracy and validation AUC

## Results (validation set)

| Model | Train ACC | Val ACC | Val AUC |
| --- | --- | --- | --- |
| Decision Tree | 1.000 | 0.706 | 0.55 |
| Gradient Boosting | 0.805 | 0.807 | 0.72 |
| XGBoost | 0.867 | 0.805 | 0.72 |

XGBoost hyperparameters: max_depth 6, learning_rate 0.05, n_estimators 10000, subsample 0.8, reg_alpha 10, reg_lambda 12.

Takeaway: XGBoost generalizes best but offers only a marginal gain over Gradient Boosting; the single decision tree overfits completely (training ACC 1.0) and reaches a validation AUC of merely 0.55, close to the random baseline.

## Known Issues and Next Steps

- The one-hot step is written as data = pd.get_dummies(...), which only rebinds the loop variable and never writes back to the dataset, so these four categorical columns still enter the model as integers
- Only ACC and AUC are reported; under a 1:4 imbalance ACC favors the majority class, so F1, Recall, and PR-AUC should be added, or performance judged by top-K default capture rate
- Further work: LightGBM, scale_pos_weight, feature binning, and target encoding

## Run

    pip install -r requirements.txt

Place train.csv, testA.csv, and sample_submit.csv in the same directory as the notebook, run loan_default_analysis.ipynb from top to bottom, and it writes finally.csv (predicted default probabilities for the test set).

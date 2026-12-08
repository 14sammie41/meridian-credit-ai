# CreditSense at Meridian Credit

## Overview:

- The aim of this project is to create an AI which is designed to improve the current rules-based system which was written in 2011 and is still being used to make lending decisions for Meridian Credit's customers. 
- I must attempt to show whether or not machine-learning can do a better job of explaining declines to its applicants in order to satisfy its obligation to the FCA.
- This will be a working prototype to predict default risk, explain each individual decision and produce both a plain-English notice for the applicant and a technical notice for the Meridian Credit team.

## Repository Structure:

- Within the `notebooks` folder we have six individual notebooks, in order they fulfil the following:
    - `01_exploration.ipynb` is an initial data analysis and basic model set up.
    - `02_logistic_regression.ipynb` is my first full run of creating the Logistic Regression model which was my baseline. **Disclosure** I got ahead of myself and accidentally ran the test set too early in this notebook. Please see decision journal entry 006 for further details.
    - `03_model_comparison.ipynb` is where I ran Logistic Regression and I ran a Random Forest model in order to compare them.
    - `04_explainability.ipynb` is a notebook dedicated to ensuring the reference points used and decisions the model makes are as explainable as possible for the business and for the applicant, further details are covered in decisions.md.
    - `05_fairness_evaluation.ipynb` this is a specific notebook for fairness, breaking down the decisions the model makes and explaining the positives and negatives with a short conclusion at the bottom.
    - `06_final_model_evaluation.ipynb` this is the notebook used to run the test set properly and then compare results post tuning, it includes my final evaluation and finally the export requirements for deployment.
- The `data` folder hold the raw data from Meridian Credit and as such has been added to the `.gitignore` file in order to avoid any customer information being released. (This data is synthetic, but the protocol has been treated as if it's real.)
- The `models` folder holds the `final_model.joblib` which is where the final application is pulling the model from, post export from the notebook.
- `app.py` is the code to get the application running. Further details on deployment are further down this README document.
- `config.json` is where the configuration requirements for app.py to run live.
- `decisions.md` is a dedicated file to my decision process from the first data decision I made through to the testing decsisions at the end.
- `requirements.txt` is the required packages and their version numbers ready for the repository to be redeployed by others.

### File structure notes:
- After noticing my mistake with the test data in my logistic regression model I have since renamed my model files to clearly reflect what each notebook is doing.

## Installation and Setup:

1. Ensure you have the prerequisites for the application to run as follows:
    - Python version 3.14.6 (tested version)
    - Git
    - pip as a python package manager
2. Clone the repository using the following commands in the terminal:
    - `git clone https://github.com/14sammie41/meridian-credit-ai.git`
    - `cd meridian-credit-ai`
3. Create an isolated virtual environment to work in using these commands in the terminal (For Windows Command Prompt):
    - `python -m venv .venv`
    - `.venv\Scripts\activate`
4. Install the dependencies from `requirements.txt` using the following command in the terminal:
    - `python -m pip install -r requirements.txt`
5. If you want to run the application as is then the above will be sufficient, should you wish to reproduce the training you will need to place the dataset in the `data` directory described in the section above. `C:/Users/user1/OneDrive/Documents/Level 6 (BsC)/AI assignment/meridian-credit-ai/data/creditsense_applications.csv`

## Running the Application:

1. Run `python app.py` in the terminal.
2. Simply copy and paste the provided URL into your browser of choice.
3. When ready to stop the application, come back to your terminal and use ctrl + C to stop the application.

## Reproducing the Model:

1. Ensure all above steps from installation and setup and running the application have been completed successfully.
2. Open `06_final_model_evaluation` using Jupyter Notebook or VS Code with Jupyter support.
3. Select the appropriate Python environment and run all cells in the notebook in order.
4. This notebook will train, evaluate and export the model to `models/final_model.joblib`
- Notebooks 01 - 05 document the development and investigation process but are not required in order to reproduce the final model.

## Model Card

### Model Details

| Field | Input |
| --- | --- |
| Model Name | CreditSense |
| Model Version | 1.0 |
| Developer | Samantha Spencer |
| Model Type | Logistic Regression |
| Prediction Target | default_within_24m |
| Design Constraint | Intrinsic Explainability, 16 predictive features used. |
| Development Framework | scikit-learn (1.9.0) |
| Model Status | Prototype |
| Decision Threshold | 0.48 |

### Intended Use

This model will predict the probability of an applicant defaulting in the following 24 months after application. This prototype is designed to eventually be used by both Meridian Credit staff. At this time the prototype is not ready for use in real-life scenarios. Looking back to my fairness findings and final evaluation I would advise further investigation into the models with special consideration to the disparities in region and age. 

| Field | Input |
| --- | --- |
| Dataset | `data\creditsense_applications.csv` is a database of synthetic data for applicants of CreditSense |
| Original dataset size | (6000, 27) |
| Predictive Features | 16 |
| Excluded features | application_id, default_within_24m, age_years, sex, marital_status, residency_status, num_dependents, region, loan_purpose, application_channel, previous_application_declined |
| Missing Data | I chose to exclude all missing data |
| Categorical Encoding | 

### Research notes:

- We will need to explain the need for human intervention when considering the impact of declines on applicants who are on the cusp. this will also need to be a consideration with fairness taken into account.
- When looking at `credit_history` we should consider using one-hot encoding due to the lack of evidence to back a clear order.
- The FCA has researched AI explanations in credit decisions
In February 2025, the FCA published research titled:
Credit where credit is due: How can we explain AI's role in credit decisions for consumers? The researchers investigated whether different explanations helped consumers identify errors in AI-assisted credit decisions. They found that the way an explanation was presented affected consumers' ability to identify and challenge errors. Different approaches helped with different types of errors. 
- Found the following paper fascinating from a statistical point of view: https://www.jstor.org/stable/7431d683-ccf1-3ecd-97b9-3baa4261b105?googleloggedin=true&seq=8

### Explainability notes:

- The more I look at the implications of explaining my decisions, the more I realise that it is important to explain both sides to the applicant. An applicant should know the good and the bad.
- It is vital that I incorporate a fallback mechanism for situations where the applicant doesn't fall into the thresholds I will implement for explanations. In a situation where all options come below the designed threshold I will need a response which makes sense to the applicant with a human oversight note to ensure that the applicant gets the explanation they deserve.
- When choosing an explanatin technique I spent some time considering using both intrinsic feature contributions and SHAP for this project. The theory was that I could use Intrinsic feature contributions for the technical explanation and then SHAP for the plain English explanation to the applicant. The biggest push back with this idea was that in the end the results could differ which would mean that the applicant would not have received a transparent explanation for their rejection or acceptance.
- So i know from a real life perspective that a zero hours contract is high risk unfavourable coefficient makes sense but I would have thought the influence of a permanent position would be greater than unemployed for what I consider to be obvious reasons. Then again with critical account status in credit history, i know that means they have reasonably bad credit and so why does that sway the model less than the amount they are requesting does?
- Unemployment has a more favourable coefficient than permanent employment does. This is counterintuitive when considering the security that permanent employment should bring. There could be a link with other financial variables that could account for some of this. This needs to be verified.
- Treating One-Hot encoded values the same way that binary values are treated is not the correct way due to the fact that any one-hot encoded feature having a zero tranformed value does not represent a genuine absense of that category. We must treat them inherently differently. See decision journal entry 013 for more information.
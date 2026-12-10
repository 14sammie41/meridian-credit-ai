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
5. If you want to run the application as is then the above will be sufficient, should you wish to reproduce the training you will need to place the dataset in the `data` directory described in the section above. `data/creditsense_applications.csv`

## Running the Application:

1. Run `python app.py` in the terminal.
2. Simply copy and paste the provided URL into your browser of choice.
3. When ready to stop the application, come back to your terminal and use ctrl + C to stop the application.

## Reproducing the Model:

1. Ensure you have completed the Installation and Setup instructions from above.
2. Install `ipykernel` to enable notebook execution in VS Code using `python -m pip install ipykernel` in your terminal.
3. Open `06_final_model_evaluation` using Jupyter Notebook or VS Code with Jupyter support.
4. Select the appropriate Python environment and run all cells in the notebook in order.
5. This notebook will train, evaluate and export the model to `models/final_model.joblib`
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
| Design Constraint | Intrinsic Explainability, 16 predictive features used. measurable reconstruction constraint used incuding tolerance and required pass rate |
| Development Framework | scikit-learn (1.9.0) |
| Model Status | Prototype |
| Decision Threshold | 0.48 |

### Intended Use

This model will predict the probability of an applicant defaulting in the following 24 months after application. This prototype is designed to eventually be used by both Meridian Credit staff. At this time the prototype is not ready for use in real-life scenarios. Looking back to my fairness findings and final evaluation I would advise further investigation into the models with special consideration to the disparities in region and age. 

### Training Data and Preprocessing:

| Field | Input |
| --- | --- |
| Dataset | `data\creditsense_applications.csv` is a database of synthetic data for applicants of CreditSense |
| Original dataset size | (6000, 27) before processing and then (5582, 27) post processing. |
| Predictive Features | 16 |
| Excluded features | application_id, age_years, sex, marital_status, residency_status, num_dependents, region, loan_purpose, application_channel, previous_application_declined |
| Missing Data | I chose to exclude all rows containing missing values in the `savings_balance_gbp` and `years_at_current_address` features. |
| Categorical Encoding | One-hot encoding used for nominal features and ordinal encoding for binary Yes/No features. See decision journal entry 003 for further information |
| Numerical Preprocessing | Used StandardScaler on the training data so the the numerical features could be handled appropriately. |
| Data Split | I chose to use a 80/20 split on the data retaining 20% of the processed data for testing. Used `random_state=42` for reproducibility. The split was stratified on the target variable. |
| Class Imbalance | I retained the original class distribution of 26% default, no resampling of class weighting used. Stratified splitting and decision threshold analysis was used. |

### Model Performance:

| Metric | Result |
| --- | --- |
| Mean cross-validation ROC-AUC | 0.8212 |
| Cross-validation Standard Deviation | 0.0173 |
| Final Test ROC-AUC | 0.8129 |
| Final Test Accuracy | 79.14% |
| Accept-all Baseline Accuracy | 74.31% |
| Precision (default class) | 63.37% |
| Recall (default class) | 44.60% |
| F1-Score (default class) | 0.5235 |
| False Positive Rate | 8.92% |
| False Negative Rate | 55.40% |

As is explained in more detail in `06_final_model_evaluation` there is a 4.83 percentage point improvement over just accepting everyone. Unfortunately this does not ensure reliability and with concerns surrounding the disparities found in the region and age features alongside my accidental exposure of the test set very early on it would be in Meridian Credit's interest to do more evaluation of the model before deploying it for use with the general public. Also the 55.40% False Negative Rate raises a red flag as the model is missing more than half of all actual defaulters, making me question the model's overall suitability for real lending decsions.

### Explainability:

As the target for Meridian Credit was to be able to clearly explain to their applicants and their staff the reasoning for the model making the decision that it did I needed an explainability technique which reflected that need. I chose Intrinsic Explainability due to the importance of transparency in the financial lending scenario. See decision log entry 012 for further analysis. 

In order to choose individual feature contributions for the final decision it was important that I used some reference points for the explanation layer. Having seen the raw contributions in `04_explainability.ipynb` I determined that numerical and binary features were easily explainable as they were but nominal features which had been one-hot encoded required a point to reference from and the choice I made was to use the most commonly occurring category in each as the reference value. Further details on this are covered in decision journal entry 013.

As the final result of this work also needed a technical explanation for Meridian Credit staff, I used the log-odds relative to the reference values to show that detail in a table. Reference values are zero in the transformed feature space.

I validated all 4,465 training applicants using a measurable reconstruction constraint which had a 100% pass rate within 1e-4. The final results of this showed a maximum absolute difference of 3.33e-16, significantly below my chosen tolerance. Each of the explanations contained 16 grouped features. The fact that I was able to prove mathematical faithfulness does not guarantee human understanding. See decision journal entry 017 and `04_explainability.ipynb` for further information.

Although as you will read in my research notes I had thought about showing both positive and negative contributing factors to the final decision, looking at how many factors can influence a decision and knowing human nature means an applicant is highly unlikely to read the whole explanation, I felt the priority should go to the unfavourable contributions. See decision journal entry 016 for a detailed analysis of this decsion and its testing.

Further to the decision made to show multiple unfavourable contributions in the plain-English notice, it was important to me that any and all declined applicants who did not meet the initial criteria for an applicant notice got some kind of feedback, which meant implementing a fallback mechanism. A minimum threshold of +0.2 is used to decide the unfavourable features in the notice, the fallback then selects up to three of the strongest positive contributors and then when this is not doable a message will request the applicant to contact the team for further details. Please see a combination of decision journal entry 016 for further analysis and subsequent testing.

### Fairness Evaluation Findings:

Please see `05_fairness_evaluation.ipynb` for in depth breakdown of the fairness evaluation. The key take home is that the prototype functions, in the area's I researched, `sex`, `age_years` and `region`, all have disparities which need further review and analysis in order to determine the overall fairness of the model.

I found in just researching the `sex` feature that Women are 3.44 percentage points more exposed to incorrect declined than men and than men are 2.37 percentage points more exposed to incorrect approvals, when comparing false positive rates and false negative rates, this is an equalised odds evaluation. I continued to use the equalised odds approach through the `region` and `age_years` attributes too because the priority in the interest of both Meridian Credit and the applicant was incorrect decisions as the impact of incorrectly declining an applicant could restrict their access to credit in a time of need and incorrectly approving them could put them at risk of financial harm.

Then for `region` the major concerns are regarding False Negative Rates in regional comparison as they are all high for all regions. This disparity showed a 13.64 percentage point difference between the highest observed and lowest observed False Negative Rate. The sample size for Northern Ireland also causes concern as it could cause the error rates to be very sensitive.

Finally the `age_years` findings showed that the applicants vary widely but they heavily cluster between the ages of 34 to 55 meaning choosing group sizes which could be close was difficult, and even when I did choose it was always in the back of my mind that it would be challenging to determine the disparity in age bands for those at the far ends of the spectrum. There was a 14.62 percentage point difference in observed default rate between the 35 and under age band and the 56 and over age band. I observed a consistent reduction in default rate as age increased, although through demographic parity, there was a consistent reduction in predicted decline rates too, the incorrect approvals showed no such consistency, resulting in 56 and over being most exposed and 36 - 45 being least exposed. This was a useful comparison as it showed that the initially observed consistency wasn't true in all cases. So although there is a clear association between different age groups and relative default rates a significant limitation is that the size of the representative groups means that the 56 and over group only has 81 actual defaults meaning one extra False Negative report could create a 1.23 percentage point difference in this dataset. 

### Out-of-scope uses:

This prototype should not yet be used for real lending scenarios due to its observed risks in fairness and its false negative rate of 55.40% in final testing. At this time I would not use it for other purposes outside of theoretically predicting `default_within_24m` at this stage as it needs further investigation. I would not advise using this with real-world applicant data for a demonstration for the reasons previously outlined and due to the data protection and privacy risks.

### Human Oversight:

Given the high risk of the lending environment, human oversight is a must regardless of the final performance of the model. Should an applicant have any further questions on how Meridian Credit made the decision to accept or decline them, that information should be made available to them through as little effort as possible. An applicant could request further information at any point so we should start from the point of being able to explain the decision our model has made as opposed to having to back track. The decision for a member of staff to challenge or override the decision a model has made should always be there as an AI model is not invulnerable, however this should be undertaken by someone with the correct training and knowledge to make that decision. An applicant should have access to contact a member of the team at Meridian Credit for further assistance and support.

### Monitoring Recommendations:

In consideration of future changes to both the financial ecosystem and the lending model itself, the following points should be investigated to ensure the model's performance is still in the interests of the applicant and the business:

- Changes in the economic environment can mean that the training population is no longer representative of the new applicant population, at which point applicant income, debt and employment status should be monitored in order to determine if the model is still appropriate.
- Whilst monitoring the model, should the error-rates and decline rates change noticeably then disparities, demographic fairness and overall model performance should be investigated to reduce the risk of fairness issues becoming a problem.
- Missing data has been handled and validation should avoid further missing information but that does not mean it is immune to that problem or application failures etc, keeping on top of these issues will maintain reliable system performance.
- The risk of using `default_within_24m` is quite simply the length of time - 24 months - to confirm non-default causes results to be delayed, and a lack of outcomes for those applicants who are declined means there is a significant gap in knowledge.

### Ethical and Regulatory Considerations:

1. **EU AI Act - Regulation (EU) 2024/1689**
    - As Meridian Credit is a UK lender the EU AI act does not automatically apply however it is good practice to follow it. The classification of consumer creditworthiness is high risk AI relating to Annex III, point 5(b).
    - Given article 10 relating to data and data governance I have undertaken thorough preprocessing, and identified limitations in my dataset and a fairness evaluation.
    - Article 11 requires the documentation to go with the model - please find this README document, the model card this is in and `decisions.md`.
    - See Human Oversight in this model card for items relating to article 14.
    - The above Monitoring Recommendations in this model card are related to article 72.
2. **FCA - CONC 5.2A.10**
    - The credit risk outlined in this article is supported by the understanding of the consequences of false negatives on the applicant as explained in Fairness Evaluation Findings in this model card. Incorrectly accepting applicants who then default exposes Meridian Credit to financial risk.
    - The affordability risk highlighted in this article is is supported by my combination of accuracy and decline rate trends as explained in Fairness Evaluation Findings in this model card.
    - This model is not ready for real world deployment and does not make for an affordability assessment, that is something which would need to be considered by the wider Meridian Credit team.
3. **FCA - PRIN 2A**
    - The UK consumer duty requires Meridian Credit to avoid foreseeable harm to retail customers, this relates to my `05_fairness_evaluation.ipynb` and decision threshold investigation within decision journal entry 010.
    - This also states that when harm is identified appropriate action must be taken which relates to Monitoring Recommendations within this model card.
4. **UK GDPR - The Data (Use and Access) Act 2025**
    - Article 22C safeguards for significant, solely automated decisions involving personal data, enabling individuals to receive information about their decision, make representations about their decisions, get human intervention and contest the decision. To support this human oversight thoughts are outlined above in the model card.
5. **Equality Act 2010**
    - Schedule 3, Part 5, paragraph 20A states that explicitly including consumer credit in financial services can consider age when assesing risk so long as it is relevent to the assessment and comes from a reasonably reliable source. The dataset used for Meridian Credit is synthetic. There was an observed difference in observed default rates between age groups as evidenced in `05_fairness_evaluation.ipynb`. This does not establish relaiable evidence of real-world age-related lending risk. I chose to exclude age from my prediction but retained it for fairness evaluation. 
    - Section 4 defines protected characteristics which have been managed through my exclusion list as evidenced in my decision journal entry 003 and `05_fairness_evaluation.ipynb`.
    - Section 13 defines direct dicrimination as less favourable treatment because of a protected characteristic. I excluded protected attributes to try to mitigate this.
    - Section 19 is for practives that disadvantage protected groups and cannot be objectively justified as proportionate to a legitimate aim. I observed disparities despite excluding protected attributes including women experiencing a 3.44 percentage point higher false positive rate. These disparities warrant further investigation but do not establish unlawful discrimination.
    - Section 29 prohibits unlawful discrimination in the provision of services. This is a prototype model so not using real data or in real-world use yet.

See references below for full link list of the regulations and their details. As this is still only a prototype model using synthetic data regulatory compliance has not been demonstrated however Meridian Credit are working towards this.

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

### AI tools declaration:

- Tools used: OpenAI ChatGPT
- Purpose: Technical guidance, conceptual understanding, debugging assistance, reviewing decisions, report feedback and project organisation
- Authorship: I implemented the prototype, made the methodological decisions and authored the technical report.
- Verification: I reviewed all guidance provided and tested all implementation myself.

### References:

- https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng
- https://www.gov.uk/government/publications/data-use-and-access-act-2025-factsheets/data-use-and-access-act-factsheet-uk-gdpr-and-dpa
- https://ico.org.uk/about-the-ico/media-centre/news-and-blogs/
- https://handbook.fca.org.uk/handbook/prin2a
- https://handbook.fca.org.uk/handbook/conc5
- https://www.legislation.gov.uk/ukpga/2010/15/contents
# This is the main entry point for the application. It will run the application as maintained in 06_final_model_evaluation.ipynb.

from pathlib import Path
import json

import joblib
import pandas as pd
import gradio as gr

repository_root = Path(__file__).resolve().parent

with open(repository_root / "config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

decision_threshold = config["decision_threshold"]
reference_categories = config["reference_categories"]

# Print statement below used to test the reciept from config.json.
# print(reference_categories)

model_path = repository_root / config["model_path"]

model = joblib.load(model_path)

# Print statement below used temporarily to test the app.
# print(f"Model loaded from {model_path}. Decision threshold: {decision_threshold}")

# Confirming the correct predictive features have transferred in this model.
# print(model.feature_names_in_)

def calculate_feature_contributions(applicant_df):
    transformed_applicant = model.named_steps['preprocessor'].transform(applicant_df)
    coefficients = model.named_steps["classifier"].coef_
    feature_names = model.named_steps['preprocessor'].get_feature_names_out()
    applicant_values_df = pd.DataFrame({
        "Feature": feature_names,
        "Transformed Value": transformed_applicant.flatten(),
        "Coefficient": coefficients.flatten()
    })
    applicant_values_df["Contribution"] = (
        applicant_values_df["Transformed Value"] *
        applicant_values_df["Coefficient"]
    )
    applicant_values_df["Reference Value"] = 0.0
    for feature, category in reference_categories.items():
        reference_feature = f"nom__{feature}_{category}"

        applicant_values_df.loc[
            applicant_values_df["Feature"] == reference_feature,
            "Reference Value"
        ] = 1.0
    applicant_values_df["Adjusted Contribution"] = (
        (applicant_values_df["Transformed Value"] -
         applicant_values_df["Reference Value"]) *
         applicant_values_df["Coefficient"]
    )
    applicant_values_df["Original Feature"] = (
        applicant_values_df["Feature"].str.split("__", n=1).str[1]
    )
    for feature in reference_categories.keys():
        applicant_values_df.loc[
            applicant_values_df["Feature"].str.startswith(f"nom__{feature}_"),
            "Original Feature"
        ] = feature
    grouped_contributions = applicant_values_df.groupby(
        "Original Feature"
    )["Adjusted Contribution"].sum().reset_index()
    return grouped_contributions

def plain_english_notice(feature_contributions, decision, applicant_df):
    if decision == "Approved":
        return "Congratulations! Your loan application has been approved."

    positive_contributions = feature_contributions[
        feature_contributions["Adjusted Contribution"] > 0
    ]
    significant_contributions = positive_contributions[
        positive_contributions["Adjusted Contribution"] >= 0.2
    ]

    if len(significant_contributions) < 3:
        selected_contributions = positive_contributions.nlargest(3, "Adjusted Contribution")
    else:
        selected_contributions = significant_contributions.sort_values("Adjusted Contribution", ascending=False)

    if selected_contributions.empty:
        return "Your loan application has been declined. Unfortunately, we cannot provide specific reasons at this time, please contact a member of our team. You can request a review of the decision by a member of our team and challenge or correct any innaccurate information." 
    applicant_values = applicant_df.iloc[0].to_dict()
    feature_explanations = {
        "employment_status": f"Your employment status of {applicant_values['employment_status']} increased your assessed risk.",
        "months_in_current_job": f"Your declared {applicant_values['months_in_current_job']:.0f} months in your current job increased your assessed risk.",
        "annual_income_gbp": f"Your declared annual income of £{applicant_values['annual_income_gbp']:,.0f} increased your assessed risk.",
        "monthly_expenses_gbp": f"Your declared monthly expenses of £{applicant_values['monthly_expenses_gbp']:,.0f} increased your assessed risk.",
        "housing_status": f"Your housing status of {applicant_values['housing_status']} increased your assessed risk.",
        "years_at_current_address": f"Your declared {applicant_values['years_at_current_address']:.1f} years at your current address increased your assessed risk.",
        "existing_debt_gbp": f"Your declared existing debt of £{applicant_values['existing_debt_gbp']:,.2f} increased your assessed risk.",
        "num_existing_credit_lines": f"Your declared {applicant_values['num_existing_credit_lines']:.0f} existing credit lines increased your assessed risk.",
        "num_late_payments_24m": f"Your record of {applicant_values['num_late_payments_24m']:.0f} late payments in the last 24 months increased your assessed risk.",
        "credit_history": f"Your recorded credit history of {applicant_values['credit_history']} increased your assessed risk.",
        "has_savings_account": f"{'Having a savings account' if applicant_values['has_savings_account'] == 'Yes' else 'Not having a savings account'} increased your assessed risk.",
        "savings_balance_gbp": f"Your declared savings balance of £{applicant_values['savings_balance_gbp']:,.2f} increased your assessed risk.",
        "checking_account_status": f"Your checking account status of {applicant_values['checking_account_status']} increased your assessed risk.",
        "loan_amount_gbp": f"Your requested loan amount of £{applicant_values['loan_amount_gbp']:,.2f} increased your assessed risk.",
        "loan_term_months": f"Your requested loan term of {applicant_values['loan_term_months']:.0f} months increased your assessed risk.",
        "has_guarantor": f"{'Having a guarantor' if applicant_values['has_guarantor'] == 'Yes' else 'Not having a guarantor'} increased your assessed risk."
    }
    reasons = []
    for feature in selected_contributions["Original Feature"]:
        reasons.append(feature_explanations[feature])
    notice_reasons = "\n".join(reasons)
    return f"Your loan application has been declined on this occasion. Please see the factors that contributed to this decision below and should you have any questions please contact a member of our team:\n{notice_reasons}\nYou can request a review of the decision by a member of our team and challenge or correct any innaccurate information."

def predict_application(
    employment_status,
    months_in_current_job,
    annual_income_gbp,
    monthly_expenses_gbp,
    housing_status,
    years_at_current_address,
    existing_debt_gbp,
    num_existing_credit_lines,
    num_late_payments_24m,
    credit_history,
    has_savings_account,
    savings_balance_gbp,
    checking_account_status,
    loan_amount_gbp,
    loan_term_months,
    has_guarantor
):
    applicant = {
        "employment_status": employment_status,
        "months_in_current_job": months_in_current_job,
        "annual_income_gbp": annual_income_gbp,
        "monthly_expenses_gbp": monthly_expenses_gbp,
        "housing_status": housing_status,
        "years_at_current_address": years_at_current_address,
        "existing_debt_gbp": existing_debt_gbp,
        "num_existing_credit_lines": num_existing_credit_lines,
        "num_late_payments_24m": num_late_payments_24m,
        "credit_history": credit_history,
        "has_savings_account": has_savings_account,
        "savings_balance_gbp": savings_balance_gbp,
        "checking_account_status": checking_account_status,
        "loan_amount_gbp": loan_amount_gbp,
        "loan_term_months": loan_term_months,
        "has_guarantor": has_guarantor
    }

    if any(value is None for value in applicant.values()):
        raise gr.Error("Please ensure all fields have a valid input. All fields are required.")
    if loan_amount_gbp <= 0:
        raise gr.Error("Loan amount must be greater than 0.")
    if loan_term_months <= 0:
        raise gr.Error("Loan term must be greater than 0.")
    if any(value < 0 for value in applicant.values() if isinstance(value, (int, float))):
        raise gr.Error("Numeric fields must not be negative.")
    if has_savings_account == "No" and savings_balance_gbp != 0:
        raise gr.Error("If you do not have a savings account, your savings balance must be 0.")

    applicant_df = pd.DataFrame([applicant])

    applicant_probability = model.predict_proba(applicant_df)[0, 1]

    decision = "Declined" if applicant_probability >= decision_threshold else "Approved"

    feature_contributions = calculate_feature_contributions(applicant_df)

    applicant_notice = plain_english_notice(feature_contributions, decision, applicant_df)
    
    return (f"{applicant_probability:.2%}"), decision, feature_contributions, applicant_notice

# The below code was used to test the applications ability to function with unexpected inputs that either did not meet thresholds or didn/t meet enough thresholds for a detailed plain-English report.
# This was also used to test the updated plain-English notice referring to the Meridian Credit team for further assistance.
# Please see decision journal entry 016 for more details.

# test_contributions = pd.DataFrame({
#     "Original Feature": ["employment_status", "months_in_current_job", "annual_income_gbp", "monthly_expenses_gbp"],
#     "Adjusted Contribution": [0.05, 0.10, 0.0, 0.05]
# })

# test_applicant_df = pd.DataFrame([{
#     "employment_status": "Permanent",
#     "months_in_current_job": 16,
#     "annual_income_gbp": 22010,
#     "monthly_expenses_gbp": 2150,
#     "housing_status": "Renting",
#     "years_at_current_address": 1.2,
#     "existing_debt_gbp": 2840,
#     "num_existing_credit_lines": 3,
#     "num_late_payments_24m": 3,
#     "credit_history": "Past delays",
#     "has_savings_account": "No",
#     "savings_balance_gbp": 0.0,
#     "checking_account_status": "500 GBP or more",
#     "loan_amount_gbp": 11900,
#     "loan_term_months": 48,
#     "has_guarantor": "No"
# }])

# print(plain_english_notice(test_contributions, "Declined", test_applicant_df))

# Confirming the function works as expected with the test applicant from 04_explainability.ipynb.
# print(predict_application(
#     employment_status="Permanent",
#     months_in_current_job=16,
#     annual_income_gbp=22010,
#     monthly_expenses_gbp=2150,
#     housing_status="Renting",
#     years_at_current_address=1.2,
#     existing_debt_gbp=2840,
#     num_existing_credit_lines=3,
#     num_late_payments_24m=3,
#     credit_history="Past delays",
#     has_savings_account="No",
#     savings_balance_gbp=0.0,
#     checking_account_status="500 GBP or more",
#     loan_amount_gbp=11900,
#     loan_term_months=48,
#     has_guarantor="No"
# ))

# Confirming the function works with synthetic data also.
# print(predict_application(
#     employment_status="Permanent",
#     months_in_current_job=16,
#     annual_income_gbp=31000,
#     monthly_expenses_gbp=2150,
#     housing_status="Owner",
#     years_at_current_address=9,
#     existing_debt_gbp=2840,
#     num_existing_credit_lines=3,
#     num_late_payments_24m=3,
#     credit_history="Past delays",
#     has_savings_account="No",
#     savings_balance_gbp=0.0,
#     checking_account_status="500 GBP or more",
#     loan_amount_gbp=11900,
#     loan_term_months=48,
#     has_guarantor="No"
# ))

with gr.Blocks() as demo:
    gr.Markdown("# Meridian Credit")
    gr.Markdown("- This is a demo of a prototype credit application.")
    with gr.Row():
        with gr.Column():
            gr.Markdown("## Applicant Information")
            gr.Markdown("### Employment Status:")
            employment_status = gr.Dropdown(
                choices=["Permanent", "Fixed-term", "Self-employed", "Zero-hours", "Unemployed", "Retired"],
                label="Select your employment status",
                value=None,
            )
            gr.Markdown("### Months in Current Job:")
            months_in_current_job = gr.Number(
                label="Enter the number of months you have been working for your current employer",
                minimum=0,
                value=None,
                precision=0
            )
            gr.Markdown("### Gross Annual Income:")
            annual_income_gbp = gr.Number(
                label="Enter your gross annual income in GBP",
                info="Enter your total income before taxes and deductions including any benefits and or pensions recieved.",
                minimum=0,
                value=None
            )
            gr.Markdown("### Monthly Expenses:")
            monthly_expenses_gbp = gr.Number(
                label="Enter your monthly expenses in GBP",
                minimum=0,
                value=None
            )
            gr.Markdown("### Housing Status:")
            housing_status = gr.Dropdown(
                choices=["Owner", "Mortgage", "Renting", "Living with family"],
                label="Select your housing status",
                value=None
            )
            gr.Markdown("### Years at Current Address:")
            years_at_current_address = gr.Number(
                label="Enter the number of years you have been living at your current address",
                minimum=0,
                value=None,
                precision=1
            )
            gr.Markdown("### Existing Debt:")
            existing_debt_gbp = gr.Number(
                label="Enter the total amount of your existing debt in GBP",
                minimum=0,
                value=None
            )
            gr.Markdown("### Number of Existing Credit Lines:")
            num_existing_credit_lines = gr.Number(
                label="Enter the number of existing credit lines you have",
                minimum=0,
                value=None,
                precision=0
            )
            gr.Markdown("### Number of Late Payments:")
            num_late_payments_24m = gr.Number(
                label="Enter the number of late payments you have made in the last 24 months",
                minimum=0,
                value=None,
                precision=0
            )
            gr.Markdown("### Credit History:")
            credit_history = gr.Dropdown(
                choices=["No credits taken", "All paid on time", "Existing credits paid", "Past delays", "Critical account"],
                label="Select your credit history",
                value=None
            )
            gr.Markdown("### Savings Account:")
            has_savings_account = gr.Radio(
                choices=["Yes", "No"],
                label="Do you have a savings account?",
                value=None
            )
            gr.Markdown("### Savings Balance:")
            savings_balance_gbp = gr.Number(
                label="Enter your total savings balance in GBP (if you have answered 'No' to the previous question please enter '0')",
                minimum=0,
                value=None
            )
            gr.Markdown("### Checking Account Status:")
            checking_account_status = gr.Dropdown(
                choices=["No account", "Overdrawn", "0 to 500 GBP", "500 GBP or more"],
                label="Select your checking account status",
                value=None
            )
            gr.Markdown("### Loan Amount:")
            loan_amount_gbp = gr.Number(
                label="Enter the loan amount you are appling for in GBP",
                minimum=0,
                value=None
            )
            gr.Markdown("### Loan Term:")
            loan_term_months = gr.Number(
                label="Enter the loan term in months",
                minimum=0,
                value=None,
                precision=0
            )
            gr.Markdown("### Guarantor:")
            has_guarantor = gr.Radio(
                choices=["Yes", "No"],
                label="Do you have a guarantor?",
                value=None
            )
            assess_button = gr.Button("Assess Application")

        with gr.Column():
            gr.Markdown("## Lending Assessment")
            gr.Markdown("### Decision Output:")
            decision_output = gr.Textbox(
                label="Your lending decision:",
                interactive=False
            )
            gr.Markdown("### Default Probability Output:")
            default_probability_output = gr.Textbox(
                label="The predicted probability of default in the next 24 months is:",
                interactive=False
            )
            gr.Markdown("### Applicant Notice:")
            applicant_notice_output = gr.Textbox(
                label="A plain English explanation of the lending decision is provided below:",
                interactive=False
            )
            gr.Markdown("### Technical Breakdown:")
            gr.Markdown("The adjusted contributions of each feature represent log-odds contributions to the model's prediction. Positive contributions increase predicted risk whereas negative contributions reduce predicted risk relative to the reference values. A zero contribution indicates no difference in contribution compared to the chosen reference. The adjusted contributions are calculated by comparing the applicant's feature values to reference values, which represent a baseline scenario.")
            technical_breakdown = gr.Dataframe(
                label="The technical breakdown of the lending decision explained below:",
                interactive=False
            )

        assess_button.click(
            fn=predict_application,
            inputs=[
                employment_status,
                months_in_current_job,
                annual_income_gbp,
                monthly_expenses_gbp,
                housing_status,
                years_at_current_address,
                existing_debt_gbp,
                num_existing_credit_lines,
                num_late_payments_24m,
                credit_history,
                has_savings_account,
                savings_balance_gbp,
                checking_account_status,
                loan_amount_gbp,
                loan_term_months,
                has_guarantor
            ],
            outputs=[
                default_probability_output,
                decision_output,
                technical_breakdown,
                applicant_notice_output
            ]
        )

if __name__ == "__main__":
    demo.launch()
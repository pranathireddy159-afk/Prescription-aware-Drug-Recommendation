import streamlit as st
import pandas as pd
from difflib import get_close_matches

# Load datasets
symptoms_df = pd.read_csv("disease_symptoms.csv")
rec_df = pd.read_csv("recommendations.csv")
first_aid_df = pd.read_csv("first_aid.csv")

st.set_page_config(page_title="Prescription-Aware Drug Recommendation", layout="wide")
st.title("💊 Prescription-Aware Drug Recommendation System")
st.info("⚠️ This system does NOT replace doctors. Consult a doctor for severe symptoms.")

# Normalize disease names in first_aid_df
first_aid_df['disease_norm'] = first_aid_df['disease'].str.lower().str.replace(" ", "_")

# Prepare list of unique symptoms
all_symptoms = sorted(symptoms_df['symptoms'].unique())

# Wrap input in a form to allow Enter key submission
with st.form("symptom_form"):
    user_symptoms = st.multiselect(
        "Select or type your symptoms:",
        all_symptoms,
        help="You can type to search symptoms or select from the list"
    )
    submitted = st.form_submit_button("Get Recommendation")

# Process recommendations after form submission
if submitted:
    if not user_symptoms:
        st.warning("Please select or type at least one symptom.")
    else:
        # Fuzzy match user input to dataset symptoms
        matched_symptoms = []
        for typed in user_symptoms:
            match = get_close_matches(typed.lower().replace(" ", "_"), all_symptoms, n=1, cutoff=0.6)
            if match:
                matched_symptoms.append(match[0])
            else:
                st.warning(f"No match found for '{typed}'")

        if not matched_symptoms:
            st.error("No valid symptoms matched. Please consult a doctor.")
        else:
            emergency_detected = False

            for symptom in matched_symptoms:
                symptom_row = symptoms_df[symptoms_df['symptoms'] == symptom]
                if symptom_row.empty:
                    st.warning(f"No data for symptom: {symptom}")
                    continue

                disease = symptom_row.iloc[0]['disease']
                severity = symptom_row.iloc[0]['severity']

                # Card-style layout
                col1, col2 = st.columns([2, 3])

                with col1:
                    st.subheader(f"Symptom: {symptom.replace('_',' ').capitalize()}")
                    st.write(f"Possible Condition: {disease.replace('_',' ')}")

                    # Colored severity badge and emergency detection
                    if severity.lower() == "high":
                        emergency_detected = True
                        st.markdown(f"<span style='color:red;font-weight:bold'>Severity: {severity.capitalize()}</span>", unsafe_allow_html=True)
                        
                        # Normalize disease names for first aid matching
                        disease_norm = disease.lower().replace(" ", "_")
                        aid = first_aid_df[first_aid_df['disease_norm'] == disease_norm]

                        if not aid.empty:
                            st.warning(f"🆘 Immediate First Aid: {aid.iloc[0]['first_aid']}")
                        else:
                            st.info("No first aid available for this disease. Seek medical help immediately.")
                    elif severity.lower() == "medium":
                        st.markdown(f"<span style='color:orange;font-weight:bold'>Severity: {severity.capitalize()}</span>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<span style='color:green;font-weight:bold'>Severity: {severity.capitalize()}</span>", unsafe_allow_html=True)

                with col2:
                    # Recommendations for low/medium severity
                    rec = rec_df[rec_df['disease'] == disease]
                    if not rec.empty and severity.lower() != "high":
                        rec = rec.iloc[0]
                        st.write("💊 Medication:", rec['medicine'])
                        st.write("🥗 Diet:", rec['diet'])
                        st.write("🏃 Workout:", rec['workout'])
                        st.write("⚠️ Precautions:", rec['precautions'])
                        st.write("🚫 Warning:", rec['warning'])

            if emergency_detected:
                st.error("🚨 Emergency detected. Do not rely on this system for severe symptoms. Seek medical help immediately.")

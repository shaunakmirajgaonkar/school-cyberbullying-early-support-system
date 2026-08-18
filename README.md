# 🧭 SafeSignal Local — School Cyberbullying Early-Support System

Privacy-conscious, local-first decision-support software for screening anonymized student reports for potential cyberbullying patterns and helping trained human counselors prioritize supportive review.

## Core principles

- 100% local processing
- No external APIs
- Transparent rule-based screening
- Human-in-the-loop support routing
- Synthetic demonstration data
- CSV validation and scored export
- No automated disciplinary decisions
- No diagnosis or perpetrator identification

## Features

- 0–100 support-screen score
- Lower / Moderate / High / Critical review levels
- Threat, repetition, humiliation, image-sharing, impersonation and other signal analysis
- Individual report review
- Human-support queue
- Plotly analytics
- Local CSV Data Lab
- Explainable factor contributions
- Responsible-use and privacy guidance

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 validate_data.py
python3 -m streamlit run app.py
```

## Important

This software is a screening aid, not proof that cyberbullying occurred. Do not use the score as the sole basis for discipline, punishment, labeling, exclusion, or legal conclusions. Follow your school's safeguarding, counseling, privacy, and emergency procedures.

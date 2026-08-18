# Run Instructions

1. Create a virtual environment.
2. Install requirements.
3. Validate the included synthetic dataset.
4. Start Streamlit.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 validate_data.py
python3 -m streamlit run app.py
```

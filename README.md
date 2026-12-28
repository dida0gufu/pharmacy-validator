# Pharmacy Dosage & Prescription Rule Validator

C/Flex rule validator exposed through **Streamlit** and **GitHub**.

## Run locally
    gcc -O2 cpp/main.c cpp/parser.c cpp/lex.yy.c -o pharmacy_validator -lm
    pip install -r requirements.txt
    streamlit run app_streamlit.py

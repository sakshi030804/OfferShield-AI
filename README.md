\# 🛡️ OfferShield AI



\## AI-Powered Job Fraud Detection \& Risk Assessment



\*\*Developed and Presented by Sakshi Gupta\*\*



\## 📌 Project Overview



OfferShield AI is a Machine Learning-based application designed to help job seekers identify potentially fraudulent job postings and make informed career decisions.



The application combines Natural Language Processing, Machine Learning, suspicious keyword detection, and job credibility assessment.



\## 🎯 Problem Statement



Fake job postings and recruitment scams can expose job seekers to financial losses and personal information theft.



OfferShield AI helps users assess potentially suspicious job opportunities before applying.



\## ✨ Key Features



\- User registration and secure password hashing

\- Login and signup redirection

\- Machine Learning-based job fraud detection

\- Fraud score and risk classification

\- Suspicious keyword detection

\- Job credibility assessment

\- Personalized dashboard

\- Risk distribution donut chart

\- User-specific analysis history

\- Application recommendations

\- Individual PDF analysis reports

\- Complete history PDF with risk distribution chart

\- Direct LinkedIn login access

\- Responsive Charcoal and Emerald Green interface



\## 📊 Dataset



The project uses the Fake Job Postings dataset.



| Dataset Details | Value |

|---|---:|

| Total Job Postings | 17,880 |

| Total Columns | 18 |

| Genuine Job Postings | 17,014 |

| Fraudulent Job Postings | 866 |



The dataset includes job descriptions, company profiles, requirements, benefits, employment information, and fraud classification labels.



\## 🧠 Machine Learning Approach



1\. Data collection and preprocessing

2\. Missing-value handling

3\. Text cleaning

4\. TF-IDF feature extraction

5\. Model training

6\. Model evaluation

7\. Threshold-based risk classification

8\. Application integration



\### Models Used



\- Logistic Regression

\- Random Forest



Random Forest is used for the application's fraud risk scoring.



\## 🚦 Risk Classification



| Fraud Score | Risk Level |

|---|---|

| Below 20% | Low Risk |

| 20% to below 40% | Medium Risk |

| 40% and above | High Risk |



Suspicious keyword indicators and credibility concerns provide additional information for users.



\## 🛠️ Technologies Used



\- Python

\- Streamlit

\- MySQL

\- Scikit-learn

\- Pandas

\- Plotly

\- Natural Language Processing

\- TF-IDF

\- Joblib

\- Bcrypt

\- ReportLab

\- Regular Expressions



\## 📁 Project Structure



```text

OfferShield-AI/

│

├── app.py

├── Model\_Training.ipynb

├── fake\_job\_postings.csv

├── connection.sql

├── requirements.txt

├── README.md

├── .gitignore

│

├── models/

│   └── offershield\_models.pkl

│

└── .streamlit/

&#x20;   └── config.toml

```



\## 🚀 Installation and Setup



\### 1. Clone the repository



```bash

git clone https://github.com/sakshi030804/OfferShield-AI.git

```



\### 2. Open the project folder



```bash

cd OfferShield-AI

```



\### 3. Install required libraries



```bash

pip install -r requirements.txt

```



For reliable model loading, use compatible versions of Python and scikit-learn with the saved training environment.



\### 4. Configure MySQL



Install and start MySQL Server.



Create the required database and tables by reviewing the schema statements in `connection.sql`.



Create a local file named `.streamlit/secrets.toml`:



```toml

\[mysql]

host = "localhost"

port = 3306

user = "your\_mysql\_username"

password = "your\_mysql\_password"

database = "offershield\_db"

```



Replace the placeholder credentials with your own MySQL configuration.



Never upload your secrets.toml file to GitHub.



\### 5. Run the application



```bash

python -m streamlit run app.py

```



Open the local Streamlit application in your browser.



\## 🔮 Future Enhancements



\- Automated PDF report delivery through email

\- Public cloud deployment

\- Email ownership verification

\- Multilingual job description analysis

\- Job URL-based analysis

\- External company verification

\- Improved model explainability and fraud detection



\## ⚠️ Disclaimer



OfferShield AI provides a Machine Learning-based risk assessment and separate text-based credibility checks.



The application does not guarantee that a job posting is genuine or fraudulent. Users should independently verify employers and recruitment opportunities before applying, sharing sensitive information, or making payments.



\## 👩‍💻 Author



\*\*Sakshi Gupta\*\*



BSc IT | Data Science \& Analytics



Developed for the Data Science Project Competition — December 2026.


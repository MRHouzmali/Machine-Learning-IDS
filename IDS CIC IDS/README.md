# 🛡️ IDS CIC IDS – Intrusion Detection System using Machine Learning

## Overview

This project presents a complete **Intrusion Detection System (IDS)** based on **Machine Learning** for detecting malicious network traffic. It combines multiple machine learning models with an interactive **Streamlit Dashboard** to classify network flows as either **Benign** or **Attack**.

The system was developed as a final-year project (PFE) to demonstrate how Artificial Intelligence can improve network security by providing fast and accurate intrusion detection.

---

# Objectives

* Detect malicious network traffic automatically.
* Compare different Machine Learning algorithms.
* Provide an intuitive dashboard for cybersecurity analysis.
* Visualize prediction results and attack statistics.
* Allow users to upload CSV traffic files for analysis.

---

# Project Structure

```text
IDS CIC IDS/
│
├── IDS_Dashboard/
│   ├── app.py
│   ├── assets/
│   │   ├── Logo.png
│   │   └── Style.css
│   │
│   ├── models/
│   │   ├── random_forest_ids.pkl
│   │   ├── xgboost_ids.pkl
│   │   ├── knn_ids.pkl
│   │   ├── scaler.pkl
│   │   ├── label_encoder.pkl
│   │   └── features.pkl
│   │
│   ├── utils/
│   │   ├── preprocessing.py
│   │   ├── predictor.py
│   │   ├── loader.py
│   │   ├── metrics.py
│   │   └── charts.py
│   │
│   ├── uploads/
│   ├── results/
│   ├── requirements.txt
│   └── README.md
│
├── MachineLearningCVE/
│   ├── Monday-WorkingHours.pcap_ISCX.csv
│   ├── Tuesday-WorkingHours.pcap_ISCX.csv
│   ├── Wednesday-workingHours.pcap_ISCX.csv
│   ├── Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv
│   ├── Friday-WorkingHours-Morning.pcap_ISCX.csv
│   └── ...
│
└── test file/
```

---

# Machine Learning Models

The IDS supports multiple supervised Machine Learning algorithms:

* Random Forest
* XGBoost
* K-Nearest Neighbors (KNN)

Each trained model is stored inside the **models/** directory and can be loaded directly by the dashboard.

---

# Dataset

The project uses the **CIC-IDS2017** dataset developed by the Canadian Institute for Cybersecurity (CIC).

It contains both normal and malicious network traffic including attacks such as:

* DDoS
* PortScan
* Brute Force
* Web Attack
* Infiltration
* Botnet

---

# Technologies Used

* Python 3
* Streamlit
* Pandas
* NumPy
* Scikit-learn
* XGBoost
* Joblib
* Matplotlib

---

# Installation

Clone the repository:

```bash
git clone https://github.com/your-username/IDS-CIC-IDS.git
```

Enter the project folder:

```bash
cd IDS_Dashboard
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# Run the Dashboard

```bash
streamlit run app.py
```

The application will start locally and open automatically in your browser.

---

# Dashboard Features

* Professional user interface.
* Upload CSV network traffic files.
* Automatic preprocessing.
* Model selection.
* Intrusion prediction.
* Performance metrics.
* Attack distribution charts.
* Download prediction results.

---

# Workflow

1. Upload a CSV file.
2. Select a Machine Learning model.
3. Preprocess the data.
4. Predict network traffic labels.
5. Display statistics and visualizations.
6. Export the prediction results.

---

# Future Improvements

* Real-time packet capture.
* Live traffic monitoring.
* Deep Learning integration.
* Explainable AI (SHAP/LIME).
* REST API support.
* User authentication.
* Docker deployment.

---

# Author

**Mohammed Houzmali**

Licence in Computer Science and Artificial Intelligence (IIA)

Université Mohammed Premier (UMP)

---

# License

This project is developed for educational and research purposes.

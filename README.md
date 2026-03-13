# 📧 Smart Email Spam Detector

A full-stack machine learning web application that detects spam emails using **TF-IDF + Multinomial Naive Bayes**, with a **Gmail-inspired UI** built on Flask, HTML, CSS, and JavaScript.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 📝 **Paste & Detect** | Paste any email text and get an instant spam/safe prediction |
| 📁 **Upload .eml File** | Upload a real exported email file and classify it |
| 📬 **Demo Inbox** | Preloaded 12 realistic emails auto-classified on load |
| 📊 **Statistics Dashboard** | Pie chart + bar chart showing spam distribution |
| 🎨 **Gmail-Inspired UI** | Familiar red/white design with sidebar navigation |
| 🔴🟢 **Color Coding** | Spam highlighted red, safe highlighted green |
| 📈 **Probability Scores** | Progress bars showing spam/safe probability percentages |

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| **Frontend** | HTML5, CSS3, JavaScript (Vanilla) |
| **Charts** | Chart.js v4 |
| **Backend** | Python 3.x, Flask, Flask-CORS |
| **Machine Learning** | Scikit-learn (TF-IDF + Multinomial Naive Bayes) |
| **Data Processing** | Pandas, NumPy |
| **Email Parsing** | Python `email` standard library |

---

## 📁 Project Structure

```
smart-spam-detector/
│
├── dataset/
│   ├── create_dataset.py       # Script to generate training dataset
│   └── spam.csv                # Generated training data (80 samples)
│
├── model/
│   ├── train_model.py          # ML training script
│   └── spam_model.pkl          # Trained model (generated after training)
│
├── backend/
│   └── app.py                  # Flask REST API server
│
├── frontend/
│   ├── templates/
│   │   └── index.html          # Main HTML page
│   └── static/
│       ├── css/
│       │   └── style.css       # Gmail-inspired stylesheet
│       └── js/
│           └── app.js          # Frontend JavaScript
│
├── screenshots/                # Add your screenshots here
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

---

## ⚙️ Setup Instructions

### Prerequisites
- Python 3.8 or above
- pip (Python package manager)
- A modern web browser

### Step 1 — Clone the Repository

```bash
git clone https://github.com/yourusername/smart-spam-detector.git
cd smart-spam-detector
```

### Step 2 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3 — Generate the Dataset

```bash
python dataset/create_dataset.py
```

This creates `dataset/spam.csv` with 80 labeled email samples (40 spam + 40 safe).

### Step 4 — Train the ML Model

```bash
python model/train_model.py
```

This trains the TF-IDF + Naive Bayes model and saves it as `model/spam_model.pkl`.

You will see output like:
```
✅ Loaded dataset: 80 samples
📊 Model Evaluation:
   Accuracy: 93.75%
✅ Model saved to: model/spam_model.pkl
```

### Step 5 — Run the Flask Server

```bash
python backend/app.py
```

You should see:
```
🚀 Smart Email Spam Detector — Backend Server
   URL: http://localhost:5000
```

### Step 6 — Open the App

Open your browser and go to:

```
http://localhost:5000
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Serves the frontend dashboard |
| `GET` | `/health` | Health check — confirms server and model are ready |
| `POST` | `/predict` | Classify pasted email text |
| `POST` | `/upload-eml` | Parse and classify a `.eml` file |
| `GET` | `/demo-emails` | Returns 12 preloaded emails with classifications |
| `POST` | `/filter-spam` | Batch classify multiple emails at once |

### Example: `/predict`

**Request:**
```json
POST /predict
Content-Type: application/json

{
  "text": "Congratulations! You have won a $1000 gift card. Click here to claim!"
}
```

**Response:**
```json
{
  "success": true,
  "prediction": "spam",
  "is_spam": true,
  "spam_probability": 99.56,
  "safe_probability": 0.44,
  "confidence": 99.56
}
```

---

## 🧠 How the ML Model Works

1. **Dataset**: 80 labeled emails (40 spam, 40 safe) stored in `dataset/spam.csv`
2. **Preprocessing**: Text is lowercased, URLs/emails/numbers replaced with tokens, special characters removed
3. **Vectorization**: TF-IDF with unigrams + bigrams, top 10,000 features
4. **Classifier**: Multinomial Naive Bayes (`alpha=0.1`)
5. **Pipeline**: Scikit-learn `Pipeline` bundles vectorizer + classifier for clean inference
6. **Output**: Binary label (`spam`/`ham`) + probability score (0–100%)

---

## 📤 How to Export a .eml File

| Email Client | Steps |
|---|---|
| **Gmail** | Open email → More (⋮ icon) → Download message |
| **Outlook** | File → Save As → Save as type: Outlook Message Format |
| **Thunderbird** | Right-click email → Save As → .eml file |

---

## 🖼️ Screenshots

> Add your screenshots to the `screenshots/` folder and update this section.

| Dashboard (Inbox) | Spam Detection Result |
|---|---|
| *(Add screenshot)* | *(Add screenshot)* |

---

## 🔮 Possible Future Improvements

- Integrate real Gmail API with OAuth 2.0 for live inbox scanning
- Train on larger dataset (e.g. Enron email corpus, 500K+ emails)
- Add user accounts and personal spam history
- Deploy to cloud (Render, Railway, or Heroku)
- Add email forwarding detection and phishing URL analysis

---

## 👨‍💻 Author

Built as a mini-project submission demonstrating:
- Machine Learning (Scikit-learn, NLP, TF-IDF)
- Backend Development (Flask REST API)
- Frontend Development (HTML, CSS, JS, Chart.js)
- Email file parsing (Python `email` library)

---

## 📄 License

MIT License — free to use for educational and personal projects.
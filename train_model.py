import os
import pickle
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
from sklearn.pipeline import Pipeline
import re


# ─────────────────────────────────────────────
# Text Preprocessing
# ─────────────────────────────────────────────

def preprocess_text(text):
    """Clean and normalize email text before vectorization."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'http\S+|www\S+', ' url ', text)       # Replace URLs
    text = re.sub(r'\S+@\S+', ' email ', text)             # Replace emails
    text = re.sub(r'\$[\d,]+', ' money ', text)            # Replace dollar amounts
    text = re.sub(r'\d+', ' number ', text)                # Replace numbers
    text = re.sub(r'[^a-z\s]', ' ', text)                  # Remove special chars
    text = re.sub(r'\s+', ' ', text).strip()               # Normalize whitespace
    return text


# ─────────────────────────────────────────────
# Load Dataset
# ─────────────────────────────────────────────

def load_dataset():
    """Load dataset from CSV file in the dataset folder."""
    dataset_path = os.path.join(
        os.path.dirname(__file__), '..', 'dataset', 'spam.csv'
    )
    dataset_path = os.path.abspath(dataset_path)

    if not os.path.exists(dataset_path):
        raise FileNotFoundError(
            f"Dataset not found at {dataset_path}. "
            "Run dataset/create_dataset.py first."
        )

    df = pd.read_csv(dataset_path)
    print(f"✅ Loaded dataset: {len(df)} samples")
    print(f"   Spam: {len(df[df['label']=='spam'])} | Safe (ham): {len(df[df['label']=='ham'])}")
    return df


# ─────────────────────────────────────────────
# Train Model
# ─────────────────────────────────────────────

def train_model(df):
    """Train TF-IDF + Naive Bayes pipeline."""

    # Preprocess texts
    df['clean_text'] = df['text'].apply(preprocess_text)

    X = df['clean_text']
    y = df['label']

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Build pipeline: TF-IDF Vectorizer + Naive Bayes
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(
            ngram_range=(1, 2),       # Unigrams and bigrams
            max_features=10000,       # Top 10k features
            stop_words='english',     # Remove common words
            sublinear_tf=True,        # Log normalization
        )),
        ('clf', MultinomialNB(alpha=0.1))
    ])

    # Train
    pipeline.fit(X_train, y_train)

    # Evaluate
    y_pred = pipeline.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)

    print(f"\n📊 Model Evaluation:")
    print(f"   Accuracy: {accuracy * 100:.2f}%")
    print(f"\n{classification_report(y_test, y_pred)}")
    print(f"Confusion Matrix:\n{confusion_matrix(y_test, y_pred)}")

    return pipeline


# ─────────────────────────────────────────────
# Save Model
# ─────────────────────────────────────────────

def save_model(pipeline):
    """Save the trained pipeline as a pickle file."""
    model_dir = os.path.dirname(__file__)
    model_path = os.path.join(model_dir, 'spam_model.pkl')

    with open(model_path, 'wb') as f:
        pickle.dump(pipeline, f)

    size_kb = os.path.getsize(model_path) / 1024
    print(f"\n✅ Model saved to: {model_path} ({size_kb:.1f} KB)")
    return model_path


# ─────────────────────────────────────────────
# Predict (utility for testing)
# ─────────────────────────────────────────────

def predict(pipeline, text):
    """Predict spam/ham and return label + probability."""
    clean = preprocess_text(text)
    label = pipeline.predict([clean])[0]
    proba = pipeline.predict_proba([clean])[0]
    classes = pipeline.classes_

    spam_idx = list(classes).index('spam')
    spam_prob = proba[spam_idx]

    return {
        'prediction': label,
        'is_spam': label == 'spam',
        'spam_probability': round(float(spam_prob) * 100, 2),
        'safe_probability': round((1 - float(spam_prob)) * 100, 2),
    }


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────

if __name__ == '__main__':
    print("🚀 Smart Email Spam Detector — Model Training")
    print("=" * 50)

    df = load_dataset()
    pipeline = train_model(df)
    model_path = save_model(pipeline)

    print("\n🧪 Quick Test Predictions:")
    test_cases = [
        "Congratulations! You've won a $1000 gift card. Click here to claim!",
        "Hi John, the meeting is confirmed for tomorrow at 3 PM.",
        "URGENT: Your account has been suspended. Verify now!",
        "Please find attached the report for your review.",
    ]
    for text in test_cases:
        result = predict(pipeline, text)
        tag = "🔴 SPAM" if result['is_spam'] else "🟢 SAFE"
        print(f"\n   {tag} ({result['spam_probability']}% spam)")
        print(f"   Text: {text[:60]}...")

    print("\n✅ Training complete! You can now run the Flask backend.")
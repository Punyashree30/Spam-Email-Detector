import os
import re
import json
import email
import pickle
import base64
from email import policy
from email.parser import BytesParser, Parser

from flask import Flask, request, jsonify, render_template, send_from_directory

# ─────────────────────────────────────────────
# App Setup
# ─────────────────────────────────────────────

app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), '..', 'frontend', 'templates'),
    static_folder=os.path.join(os.path.dirname(__file__), '..', 'frontend', 'static'),
)

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin']  = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    return response

# ─────────────────────────────────────────────
# Load ML Model
# ─────────────────────────────────────────────

MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'model', 'spam_model.pkl')

def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            "Model not found. Run: python model/train_model.py"
        )
    with open(MODEL_PATH, 'rb') as f:
        return pickle.load(f)

pipeline = load_model()
print("✅ ML Model loaded successfully.")


# ─────────────────────────────────────────────
# Text Preprocessing
# ─────────────────────────────────────────────

def preprocess_text(text):
    """Normalize email text before feeding to the model."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'http\S+|www\S+', ' url ', text)
    text = re.sub(r'\S+@\S+', ' email ', text)
    text = re.sub(r'\$[\d,]+', ' money ', text)
    text = re.sub(r'\d+', ' number ', text)
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# ─────────────────────────────────────────────
# Prediction Utility
# ─────────────────────────────────────────────

def classify_text(text):
    """Run spam classification and return structured result."""
    if not text or not text.strip():
        return None

    clean = preprocess_text(text)
    label = pipeline.predict([clean])[0]
    proba = pipeline.predict_proba([clean])[0]
    classes = list(pipeline.classes_)
    spam_idx = classes.index('spam')
    spam_prob = float(proba[spam_idx]) * 100

    return {
        'prediction': 'spam' if label == 'spam' else 'safe',
        'is_spam': label == 'spam',
        'spam_probability': round(spam_prob, 2),
        'safe_probability': round(100 - spam_prob, 2),
        'confidence': round(max(spam_prob, 100 - spam_prob), 2),
    }


# ─────────────────────────────────────────────
# EML Parsing Utility
# ─────────────────────────────────────────────

def extract_eml_content(file_bytes):
    """Parse a .eml file and extract subject, sender, and body text."""
    try:
        msg = BytesParser(policy=policy.default).parsebytes(file_bytes)

        subject = msg.get('Subject', 'No Subject')
        sender  = msg.get('From', 'Unknown Sender')
        date    = msg.get('Date', '')

        # Extract body (prefer plain text, fallback to HTML stripped)
        body = ''
        if msg.is_multipart():
            for part in msg.walk():
                ctype = part.get_content_type()
                if ctype == 'text/plain':
                    body = part.get_content()
                    break
                elif ctype == 'text/html' and not body:
                    html = part.get_content()
                    body = re.sub(r'<[^>]+>', ' ', html)  # Strip HTML tags
        else:
            body = msg.get_content()
            if msg.get_content_type() == 'text/html':
                body = re.sub(r'<[^>]+>', ' ', body)

        body = re.sub(r'\s+', ' ', body).strip()

        return {
            'subject': subject,
            'sender': sender,
            'date': date,
            'body': body,
            'full_text': f"{subject} {body}",
        }

    except Exception as e:
        return {'error': str(e)}


# ─────────────────────────────────────────────
# Demo Emails
# ─────────────────────────────────────────────

DEMO_EMAILS = [
    {
        'id': 1,
        'sender': 'noreply@prizecentral.com',
        'subject': 'Congratulations! You\'ve Won a $1,000 Gift Card!',
        'preview': 'You have been selected as our lucky winner this week...',
        'body': 'Congratulations! You\'ve won a $1,000 Walmart gift card. You have been specially selected from millions of entries. Click here immediately to claim your prize before it expires!',
        'date': 'Mar 5, 2025',
    },
    {
        'id': 2,
        'sender': 'manager@company.com',
        'subject': 'Q1 Project Status Update — Action Required',
        'preview': 'Hi team, please find attached the Q1 project status report...',
        'body': 'Hi team, please find attached the Q1 project status report for your review. We need everyone to submit their updates by Friday 5 PM so we can consolidate for the board meeting next Monday.',
        'date': 'Mar 5, 2025',
    },
    {
        'id': 3,
        'sender': 'security@paypa1-verify.net',
        'subject': 'URGENT: Your PayPal Account Has Been Suspended',
        'preview': 'Your PayPal account shows suspicious activity. Verify now...',
        'body': 'URGENT: Your PayPal account has been suspended due to suspicious activity. Click here immediately to verify your identity and restore access. Failure to act within 24 hours will result in permanent closure.',
        'date': 'Mar 4, 2025',
    },
    {
        'id': 4,
        'sender': 'hr@yourcompany.com',
        'subject': 'Annual Leave Policy Update — Please Read',
        'preview': 'Dear all, we have updated the annual leave policy effective April 1st...',
        'body': 'Dear all, we have updated the annual leave policy effective April 1st. Please review the attached document and acknowledge receipt by signing the form. Contact HR if you have any questions.',
        'date': 'Mar 4, 2025',
    },
    {
        'id': 5,
        'sender': 'deals@mega-pharma-online.xyz',
        'subject': 'Buy Medications Online — No Prescription Needed!',
        'preview': 'Get cheap medications delivered to your door. 90% discount...',
        'body': 'Buy cheap medications online without a prescription! 90% discount on all popular drugs. Fast worldwide shipping. No questions asked. Order now and get free shipping on orders over $50.',
        'date': 'Mar 3, 2025',
    },
    {
        'id': 6,
        'sender': 'library@university.edu',
        'subject': 'Book Reservation Ready for Pickup',
        'preview': 'The book you reserved is now available at the main library...',
        'body': 'Dear student, the book you reserved — "Introduction to Machine Learning" by Alpaydin — is now available for pickup at the main library counter. It will be held for 3 days. Please bring your student ID.',
        'date': 'Mar 3, 2025',
    },
    {
        'id': 7,
        'sender': 'richfast@getrich-now.biz',
        'subject': 'Make $5,000 Per Week Working From Home!',
        'preview': 'No experience needed. Start earning today with our proven system...',
        'body': 'Make $5,000 per week working from home! No experience needed. Our proven system has helped thousands of people achieve financial freedom. Start today and receive your first payment within 48 hours. Limited spots available!',
        'date': 'Mar 2, 2025',
    },
    {
        'id': 8,
        'sender': 'notifications@github.com',
        'subject': 'Pull Request Review Requested',
        'preview': 'Alex has requested your review on PR #47: Add spam detection feature...',
        'body': 'Alex has requested your review on Pull Request #47: "Add spam detection feature to email client". Please review the changes and provide your feedback. The PR includes 12 file changes and 340 additions.',
        'date': 'Mar 2, 2025',
    },
    {
        'id': 9,
        'sender': 'prince.alex@nigerian-transfer.com',
        'subject': 'Confidential Business Proposal — $10 Million Transfer',
        'preview': 'I am the son of a Nigerian prince and need your help transferring funds...',
        'body': 'Dear friend, I am Prince Alexander from Nigeria. I have $10 million USD that I need to transfer out of the country urgently. I need a trustworthy foreign partner. You will receive 30% commission. Please reply with your bank details.',
        'date': 'Mar 1, 2025',
    },
    {
        'id': 10,
        'sender': 'noreply@amazon.com',
        'subject': 'Your Order Has Been Shipped',
        'preview': 'Your order #112-3456789 has been shipped and will arrive by Thursday...',
        'body': 'Your order #112-3456789 has been shipped! Estimated delivery: Thursday, March 7. Your package contains: USB-C Hub (x1). You can track your shipment using the link in your account. Thank you for shopping with Amazon.',
        'date': 'Mar 1, 2025',
    },
    {
        'id': 11,
        'sender': 'alert@microsoft-security.phish.co',
        'subject': 'WARNING: Your Computer Has Been Infected!',
        'preview': 'Our system detected a dangerous virus on your PC. Call immediately...',
        'body': 'WARNING! Our security system has detected a dangerous virus on your computer. Your personal data is at risk. Call our toll-free number 1-800-FAKE-HELP immediately to speak with a certified technician. Do not ignore this alert!',
        'date': 'Feb 28, 2025',
    },
    {
        'id': 12,
        'sender': 'professor.smith@university.edu',
        'subject': 'Assignment 3 Feedback and Grade Posted',
        'preview': 'Dear student, your Assignment 3 has been graded. Please check the portal...',
        'body': 'Dear student, your Assignment 3 — Machine Learning Classification has been graded and feedback has been posted to the student portal. Overall a good submission. Please review the comments for areas of improvement before the final exam.',
        'date': 'Feb 28, 2025',
    },
]


# ─────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────

@app.route('/')
def index():
    """Serve the main frontend page."""
    return render_template('index.html')


@app.route('/health')
def health():
    """Health check endpoint."""
    return jsonify({'status': 'ok', 'model_loaded': pipeline is not None})


@app.route('/predict', methods=['POST'])
def predict():
    """
    Classify pasted email text.
    Request body: { "text": "email content here" }
    """
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({'error': 'Missing "text" field in request body.'}), 400

    text = data['text'].strip()
    if not text:
        return jsonify({'error': 'Email text cannot be empty.'}), 400

    result = classify_text(text)
    if result is None:
        return jsonify({'error': 'Failed to classify text.'}), 500

    return jsonify({
        'success': True,
        'input_text': text[:200] + '...' if len(text) > 200 else text,
        **result
    })


@app.route('/upload-eml', methods=['POST'])
def upload_eml():
    """
    Parse and classify a .eml file.
    Request: multipart/form-data with file field 'file'
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded. Use field name "file".'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No file selected.'}), 400

    if not file.filename.lower().endswith('.eml'):
        return jsonify({'error': 'Only .eml files are supported.'}), 400

    file_bytes = file.read()
    eml_data = extract_eml_content(file_bytes)

    if 'error' in eml_data:
        return jsonify({'error': f'Failed to parse .eml file: {eml_data["error"]}'}), 500

    result = classify_text(eml_data['full_text'])

    return jsonify({
        'success': True,
        'filename': file.filename,
        'subject': eml_data['subject'],
        'sender': eml_data['sender'],
        'date': eml_data['date'],
        'body_preview': eml_data['body'][:300] + '...' if len(eml_data['body']) > 300 else eml_data['body'],
        **result,
    })


@app.route('/demo-emails', methods=['GET'])
def demo_emails():
    """
    Return preloaded demo emails with spam classifications.
    """
    results = []
    spam_count = 0
    safe_count = 0

    for email_item in DEMO_EMAILS:
        text = f"{email_item['subject']} {email_item['body']}"
        result = classify_text(text)

        classified = {
            **email_item,
            **result,
        }
        results.append(classified)

        if result['is_spam']:
            spam_count += 1
        else:
            safe_count += 1

    return jsonify({
        'success': True,
        'total': len(results),
        'spam_count': spam_count,
        'safe_count': safe_count,
        'emails': results,
    })


@app.route('/filter-spam', methods=['POST'])
def filter_spam():
    """
    Classify a batch of emails at once.
    Request body: { "emails": [ { "subject": "...", "body": "..." }, ... ] }
    """
    data = request.get_json()
    if not data or 'emails' not in data:
        return jsonify({'error': 'Missing "emails" field.'}), 400

    emails = data['emails']
    results = []
    for item in emails:
        text = f"{item.get('subject', '')} {item.get('body', '')}"
        result = classify_text(text)
        results.append({**item, **result})

    spam_count = sum(1 for r in results if r.get('is_spam'))
    return jsonify({
        'success': True,
        'total': len(results),
        'spam_count': spam_count,
        'safe_count': len(results) - spam_count,
        'emails': results,
    })


# ─────────────────────────────────────────────
# Run
# ─────────────────────────────────────────────

if __name__ == '__main__':
    print("\n🚀 Smart Email Spam Detector — Backend Server")
    print("=" * 50)
    print("   URL: http://localhost:5000")
    print("=" * 50 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
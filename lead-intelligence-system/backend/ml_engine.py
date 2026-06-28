import os
import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

# Model file paths
MODEL_DIR = os.path.join("data", "models")
INTENT_MODEL_PATH = os.path.join(MODEL_DIR, "intent_model.pkl")
CONVERSION_MODEL_PATH = os.path.join(MODEL_DIR, "conversion_model.pkl")

# Global variables for loaded models
_intent_model = None
_conversion_model = None

# Synthetic dataset for Intent Detection (TF-IDF Classifier)
INTENT_TRAINING_DATA = [
    # Leads (buying intent = 1)
    ("I need a web designer to create a landing page for my dental clinic.", 1),
    ("Looking for someone to build a Shopify store for my clothing brand.", 1),
    ("Our company website is outdated. Can anyone recommend a web design agency?", 1),
    ("I need a WordPress developer to rebuild our e-commerce store ASAP.", 1),
    ("Who builds websites? We need a basic portfolio website for our startup.", 1),
    ("Looking for a professional developer to design our local bakery website.", 1),
    ("Need a custom web application built with React and Node.js. Budget is $10k.", 1),
    ("Our business website has crashed and we need a designer to fix and redesign it.", 1),
    ("Looking to hire a freelance web designer for a quick redesign job.", 1),
    ("Who is the best web developer in London? Need a site built.", 1),
    # Non-Leads (noise / general info = 0)
    ("Just published a new blog post on modern web design trends.", 0),
    ("Web design is so hard, CSS grid is extremely frustrating.", 0),
    ("Check out this awesome website I just built for my portfolio!", 0),
    ("How much does a junior web designer make in 2026?", 0),
    ("WordPress releases new security update version 6.9.", 0),
    ("HTML, CSS, and JavaScript are the core languages of the web.", 0),
    ("What are the best web design tools? Figma vs Sketch?", 0),
    ("Enjoying my weekend learning React and Tailwind CSS.", 0),
    ("Web design company looking to hire a full-time sales executive.", 0),
    ("AI is changing the landscape of web development.", 0),
]

def train_intent_model():
    """Trains the Intent Classifier model and saves it to a file."""
    print("[*] Training Intent Classifier model...")
    texts = [item[0] for item in INTENT_TRAINING_DATA]
    labels = [item[1] for item in INTENT_TRAINING_DATA]
    
    # Simple Pipeline: TF-IDF vectorizer + Logistic Regression classifier
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(stop_words='english', min_df=1)),
        ('clf', LogisticRegression(C=1.0))
    ])
    
    pipeline.fit(texts, labels)
    
    # Save model
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(pipeline, INTENT_MODEL_PATH)
    print(f"[+] Saved Intent Classifier model to {INTENT_MODEL_PATH}")
    return pipeline

def train_conversion_model():
    """Trains the Conversion Predictor model and saves it to a file."""
    print("[*] Training Conversion Predictor model...")
    
    # Synthetic lead records to train conversion probability
    # Features: [intent_score (0.0-1.0), sentiment_score (-1.0 to 1.0), has_tech (0 or 1), lead_score (10-100)]
    # Target: converted (0 or 1)
    data = [
        # high intent, high score, negative sentiment (high pain) -> converted
        ([0.9, -0.6, 1, 95], 1),
        ([0.8, -0.4, 1, 85], 1),
        ([0.85, -0.8, 0, 80], 1),
        ([0.95, 0.2, 1, 90], 1),
        ([0.7, -0.5, 1, 75], 1),
        
        # low intent, positive sentiment, low score -> not converted
        ([0.1, 0.6, 0, 20], 0),
        ([0.3, 0.4, 0, 35], 0),
        ([0.2, 0.1, 0, 30], 0),
        ([0.4, -0.1, 0, 45], 0),
        ([0.5, 0.5, 1, 55], 0),
        
        # Mixed leads
        ([0.75, 0.0, 1, 70], 1),
        ([0.6, -0.2, 0, 60], 0),
        ([0.8, 0.5, 0, 65], 1),
        ([0.5, -0.6, 1, 68], 0),
        ([0.3, -0.3, 1, 50], 0),
    ]
    
    X = np.array([item[0] for item in data])
    y = np.array([item[1] for item in data])
    
    model = LogisticRegression()
    model.fit(X, y)
    
    # Save model
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, CONVERSION_MODEL_PATH)
    print(f"[+] Saved Conversion Predictor model to {CONVERSION_MODEL_PATH}")
    return model

def load_models():
    """Loads intent and conversion models from disk. Trains them if missing."""
    global _intent_model, _conversion_model
    
    if _intent_model is None:
        if not os.path.exists(INTENT_MODEL_PATH):
            _intent_model = train_intent_model()
        else:
            try:
                _intent_model = joblib.load(INTENT_MODEL_PATH)
                print("[+] Loaded pre-trained Intent Classifier model.")
            except Exception as e:
                print(f"[-] Error loading Intent Classifier: {e}. Retraining...")
                _intent_model = train_intent_model()
                
    if _conversion_model is None:
        if not os.path.exists(CONVERSION_MODEL_PATH):
            _conversion_model = train_conversion_model()
        else:
            try:
                _conversion_model = joblib.load(CONVERSION_MODEL_PATH)
                print("[+] Loaded pre-trained Conversion Predictor model.")
            except Exception as e:
                print(f"[-] Error loading Conversion Predictor: {e}. Retraining...")
                _conversion_model = train_conversion_model()

def predict_intent(text: str) -> float:
    """
    Predicts the buying intent probability of a given text post.
    Returns: Float probability (0.0 to 1.0)
    """
    load_models()
    if _intent_model is None:
        return 0.0
    
    # LogisticRegression predict_proba returns [prob_0, prob_1]
    probabilities = _intent_model.predict_proba([text])[0]
    return float(probabilities[1])

def predict_conversion_probability(
    intent_score: float,
    sentiment_score: float,
    has_tech: bool,
    lead_score: int
) -> float:
    """
    Predicts the conversion probability of a lead using its metrics.
    Returns: Float probability (0.0 to 1.0)
    """
    load_models()
    if _conversion_model is None:
        return 0.0
        
    tech_int = 1 if has_tech else 0
    features = np.array([[intent_score, sentiment_score, tech_int, lead_score]])
    
    # Predict probability of class 1 (converted)
    probabilities = _conversion_model.predict_proba(features)[0]
    return float(probabilities[1])

import re
import spacy
from nltk.sentiment.vader import SentimentIntensityAnalyzer

# Load NLP libraries
# SpaCy and NLTK VADER lexicons are checked/downloaded automatically by run.py
try:
    nlp = spacy.load("en_core_web_sm")
except Exception:
    # Fallback if not loaded yet
    nlp = None

try:
    sia = SentimentIntensityAnalyzer()
except Exception:
    sia = None

# List of web technologies we want to explicitly extract
TECH_KEYWORDS = {
    "WordPress": [r"\bwordpress\b", r"\bwp\b"],
    "Shopify": [r"\bshopify\b"],
    "Wix": [r"\bwix\b"],
    "Squarespace": [r"\bsquarespace\b"],
    "Webflow": [r"\bwebflow\b"],
    "React": [r"\breact\b", r"\breactjs\b"],
    "Angular": [r"\bangular\b", r"\bangularjs\b"],
    "Vue": [r"\bvue\b", r"\bvuejs\b"],
    "Next.js": [r"\bnext\.js\b", r"\bnextjs\b"],
    "Tailwind CSS": [r"\btailwind\b"],
    "Bootstrap": [r"\bbootstrap\b"],
    "PHP": [r"\bphp\b"],
    "Laravel": [r"\blaravel\b"],
    "Django": [r"\bdjango\b"],
    "Node.js": [r"\bnode\b", r"\bnodejs\b"],
    "HTML/CSS": [r"\bhtml\b", r"\bcss\b"],
    "Magento": [r"\bmagento\b"],
    "WooCommerce": [r"\bwoocommerce\b"]
}

def analyze_sentiment(text: str) -> tuple[str, float]:
    """
    Analyzes the sentiment of a given text.
    Returns: (Sentiment Label, Sentiment Compound Score)
    """
    if not sia:
        return "Neutral", 0.0
    
    scores = sia.polarity_scores(text)
    compound = scores["compound"]
    
    if compound >= 0.05:
        return "Positive", compound
    elif compound <= -0.05:
        return "Negative", compound
    else:
        return "Neutral", compound

def extract_tech_stack(text: str) -> str:
    """
    Scans the text for specific web technologies.
    Returns: A comma-separated string of identified technologies.
    """
    extracted = []
    text_lower = text.lower()
    
    for tech, patterns in TECH_KEYWORDS.items():
        for pattern in patterns:
            if re.search(pattern, text_lower):
                extracted.append(tech)
                break  # Move to next technology
                
    return ", ".join(extracted) if extracted else "Not Specified"

def extract_location(text: str) -> str:
    """
    Uses SpaCy Named Entity Recognition to extract locations (GPE/LOC).
    Returns: String of locations or 'Unknown'.
    """
    if not nlp:
        return "Unknown"
        
    doc = nlp(text)
    locations = []
    
    for ent in doc.ents:
        if ent.label_ in ("GPE", "LOC"):
            locations.append(ent.text)
            
    # Remove duplicates
    locations = list(set(locations))
    return ", ".join(locations) if locations else "Unknown"

def calculate_heuristic_lead_score(
    text: str, 
    intent_score: float, 
    sentiment_label: str, 
    has_tech: bool
) -> int:
    """
    Calculates a heuristic score from 0 to 100 indicating how strong the lead is.
    """
    # Base score
    score = 30
    
    # 1. Intent score contribution (intent_score is 0.0 to 1.0)
    score += int(intent_score * 35)
    
    # 2. Sentiment contribution (Negative sentiment on current state = higher pain point = better lead)
    if sentiment_label == "Negative":
        score += 15
    elif sentiment_label == "Positive":
        # Positive sentiment might mean they're already happy with their setup, less desperate
        score -= 5
        
    # 3. Explicit Tech contribution (shows they have specific needs)
    if has_tech:
        score += 10
        
    # 4. Budget/Timeline urgency triggers
    urgency_terms = [r"\bbudget\b", r"\bcost\b", r"\bprice\b", r"\burgent\b", r"\basap\b", r"\bsoon\b", r"\bpay\b", r"\bhire\b", r"\blooking for\b", r"\bneed\b"]
    text_lower = text.lower()
    for term in urgency_terms:
        if re.search(term, text_lower):
            score += 10
            break
            
    # Clamp score between 10 and 100
    return max(10, min(100, score))

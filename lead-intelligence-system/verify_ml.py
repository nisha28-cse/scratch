from backend.ml_engine import predict_intent, predict_conversion_probability
from backend.nlp_engine import (
    analyze_sentiment,
    extract_tech_stack,
    extract_location,
    calculate_heuristic_lead_score
)

def test_nlp_ml_pipeline():
    print("[*] Testing AI & NLP Engines on custom social media texts...")
    
    # Test Lead 1: High Buying Intent Lead
    text_lead = "Looking for a professional WordPress developer to redesign our local restaurant website in Chicago! Budget is $2000 and timeline is urgent. Help!"
    
    intent_lead = predict_intent(text_lead)
    sentiment_lbl, sentiment_score = analyze_sentiment(text_lead)
    tech_stack = extract_tech_stack(text_lead)
    location = extract_location(text_lead)
    
    has_tech = (tech_stack != "Not Specified")
    lead_score = calculate_heuristic_lead_score(text_lead, intent_lead, sentiment_lbl, has_tech)
    conversion_prob = predict_conversion_probability(intent_lead, sentiment_score, has_tech, lead_score)
    
    print("\n[+] TEST CASE 1: High-Intent Social Post")
    print(f"  Text: \"{text_lead}\"")
    print(f"  AI Intent Probability:   {round(intent_lead * 100, 1)}% (Leads target >= 50%)")
    print(f"  NLP Sentiment:           {sentiment_lbl} (Compound Score: {sentiment_score})")
    print(f"  Extracted Tech Stack:    {tech_stack}")
    print(f"  Extracted Location:      {location}")
    print(f"  Heuristic Lead Score:    {lead_score} / 100")
    print(f"  ML Conversion Predict:   {round(conversion_prob * 100, 1)}%")
    
    # Assertions
    assert intent_lead >= 0.5, "Error: Lead 1 should have high intent score!"
    assert "WordPress" in tech_stack, "Error: Technology WordPress was not extracted!"
    assert "Chicago" in location, "Error: Location Chicago was not extracted!"
    
    # Test Lead 2: Tech Gossip / Non-Lead
    text_gossip = "React 19 has some cool new server components. Webflow released a new dashboard design too. CSS is getting better."
    
    intent_gossip = predict_intent(text_gossip)
    print("\n[+] TEST CASE 2: Non-Intent (Discussion) Social Post")
    print(f"  Text: \"{text_gossip}\"")
    print(f"  AI Intent Probability:   {round(intent_gossip * 100, 1)}%")
    
    assert intent_gossip < 0.5, "Error: Lead 2 should have low intent score!"
    
    print("\n[++] ALL AI & NLP Pipeline tests passed successfully!")

if __name__ == "__main__":
    test_nlp_ml_pipeline()

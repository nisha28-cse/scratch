import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.database import engine, Base, get_db
from backend.models import Lead, Competitor, Keyword, Interaction
from backend.nlp_engine import (
    analyze_sentiment,
    extract_tech_stack,
    extract_location,
    calculate_heuristic_lead_score
)
from backend.ml_engine import (
    load_models,
    predict_intent,
    predict_conversion_probability
)
from backend.mock_data_generator import generate_random_posts

# Define the lifespan of the application
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Create database tables if they do not exist
    Base.metadata.create_all(bind=engine)
    print("[+] Database tables initialized.")
    
    # 2. Trigger ML engine models loading/training
    print("[*] Initializing ML models...")
    load_models()
    
    # 3. Seed default keywords and competitors if empty
    db = next(get_db())
    try:
        if db.query(Keyword).count() == 0:
            for kw in ["website redesign", "hire web designer", "Shopify developer", "WordPress developer", "landing page custom"]:
                db.add(Keyword(keyword=kw))
            db.commit()
            print("[+] Seeded default target keywords.")
            
        if db.query(Competitor).count() == 0:
            for comp in ["PixelPerfect Designs", "ApexWeb Solutions", "DevCraft Studio"]:
                db.add(Competitor(name=comp))
            db.commit()
            print("[+] Seeded default competitor list.")
    finally:
        db.close()
        
    yield
    print("[-] Shutting down FastAPI application.")

app = FastAPI(
    title="AI-Powered Social Media Lead Intelligence System",
    description="Backend service to ingest social posts, analyze intent, score leads, and track competitors.",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "system": "Social Media Lead Intelligence API",
        "message": "Visit /docs for API documentation"
    }

# --- LEAD MANAGEMENT ---

@app.get("/leads")
def get_leads(
    status: str = Query(None),
    min_score: int = Query(None),
    tech: str = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Lead)
    
    if status:
        query = query.filter(Lead.status == status)
    if min_score is not None:
        query = query.filter(Lead.lead_score >= min_score)
    if tech:
        # Check if tech is inside our comma-separated column
        query = query.filter(Lead.tech_stack.like(f"%{tech}%"))
        
    # Sort by lead_score descending
    return query.order_by(Lead.lead_score.desc()).all()

@app.get("/leads/{lead_id}")
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead

@app.put("/leads/{lead_id}")
def update_lead(
    lead_id: int,
    status: str = Query(None),
    notes: str = Query(None),
    db: Session = Depends(get_db)
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    changes = []
    if status is not None:
        old_status = lead.status
        lead.status = status
        changes.append(f"Status changed from '{old_status}' to '{status}'")
    if notes is not None:
        lead.notes = notes
        changes.append("Notes updated")
        
    if changes:
        # Add interaction log
        interaction = Interaction(
            lead_id=lead.id,
            type="CRM Update",
            details="; ".join(changes)
        )
        db.add(interaction)
        db.commit()
        db.refresh(lead)
        
    return lead

@app.get("/leads/{lead_id}/interactions")
def get_lead_interactions(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return db.query(Interaction).filter(Interaction.lead_id == lead_id).order_by(Interaction.created_at.desc()).all()

@app.post("/leads/{lead_id}/interactions")
def add_interaction(
    lead_id: int,
    type: str,
    details: str,
    db: Session = Depends(get_db)
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
        
    interaction = Interaction(
        lead_id=lead_id,
        type=type,
        details=details
    )
    db.add(interaction)
    db.commit()
    return interaction

# --- KEYWORD MANAGEMENT ---

@app.get("/keywords")
def get_keywords(db: Session = Depends(get_db)):
    return db.query(Keyword).all()

@app.post("/keywords")
def add_keyword(keyword: str, db: Session = Depends(get_db)):
    keyword_clean = keyword.strip()
    if not keyword_clean:
        raise HTTPException(status_code=400, detail="Keyword cannot be empty")
        
    # Check if duplicate
    existing = db.query(Keyword).filter(Keyword.keyword == keyword_clean).first()
    if existing:
        return existing
        
    new_kw = Keyword(keyword=keyword_clean)
    db.add(new_kw)
    db.commit()
    db.refresh(new_kw)
    return new_kw

@app.delete("/keywords/{key_id}")
def delete_keyword(key_id: int, db: Session = Depends(get_db)):
    kw = db.query(Keyword).filter(Keyword.id == key_id).first()
    if not kw:
        raise HTTPException(status_code=404, detail="Keyword not found")
    db.delete(kw)
    db.commit()
    return {"message": "Keyword deleted successfully"}

# --- COMPETITOR MANAGEMENT ---

@app.get("/competitors")
def get_competitors(db: Session = Depends(get_db)):
    return db.query(Competitor).all()

@app.post("/competitors")
def add_competitor(name: str, social_handle: str = "", db: Session = Depends(get_db)):
    name_clean = name.strip()
    if not name_clean:
        raise HTTPException(status_code=400, detail="Competitor name cannot be empty")
        
    # Check duplicate
    existing = db.query(Competitor).filter(Competitor.name == name_clean).first()
    if existing:
        return existing
        
    new_comp = Competitor(name=name_clean, social_handle=social_handle.strip())
    db.add(new_comp)
    db.commit()
    db.refresh(new_comp)
    return new_comp

@app.delete("/competitors/{comp_id}")
def delete_competitor(comp_id: int, db: Session = Depends(get_db)):
    comp = db.query(Competitor).filter(Competitor.id == comp_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Competitor not found")
    db.delete(comp)
    db.commit()
    return {"message": "Competitor deleted successfully"}

# --- INGESTION SIMULATOR ---

@app.post("/ingest")
def trigger_ingestion(count: int = 5, db: Session = Depends(get_db)):
    """
    Simulates scraping social media, running the text through ML/NLP pipelines,
    and storing the discovered high-intent leads in the database.
    """
    posts = generate_random_posts(count)
    saved_leads_count = 0
    processed_posts = []
    
    # Load competitors to check for mentions
    competitors = [c.name.lower() for c in db.query(Competitor).all()]
    
    for post in posts:
        text = post["post_text"]
        
        # 1. Run intent classifier
        intent_score = predict_intent(text)
        
        # 2. Check for competitor mention
        mentions_competitor = False
        competitor_name = "None"
        for comp in competitors:
            if comp in text.lower():
                mentions_competitor = True
                competitor_name = comp
                break
                
        # A post is deemed a valid lead if buying intent is >= 0.45 or if it mentions a competitor
        # (which represents an opportunity to intercept/poach the customer)
        is_lead = (intent_score >= 0.45) or mentions_competitor
        
        post_details = {
            "username": post["username"],
            "platform": post["platform"],
            "text": text,
            "intent_score": round(intent_score, 2),
            "mentions_competitor": mentions_competitor,
            "is_lead": is_lead
        }
        
        if is_lead:
            # 3. Sentiment analysis
            sentiment, sentiment_score = analyze_sentiment(text)
            
            # 4. Tech stack extraction
            tech_stack = extract_tech_stack(text)
            
            # 5. Location extraction
            location = extract_location(text)
            
            # If competitor mentioned and sentiment is Negative, we get extra points
            # 6. Calculate heuristic lead score
            has_tech = (tech_stack != "Not Specified")
            lead_score = calculate_heuristic_lead_score(
                text=text,
                intent_score=intent_score,
                sentiment_label=sentiment,
                has_tech=has_tech
            )
            
            # Custom adjustments for competitor mentions
            if mentions_competitor:
                # If negative feedback about competitor, it's a goldmine!
                if sentiment == "Negative":
                    lead_score = min(100, lead_score + 15)
                else:
                    lead_score = min(100, lead_score + 5)
            
            # 7. Predict conversion probability
            conversion_prob = predict_conversion_probability(
                intent_score=intent_score,
                sentiment_score=sentiment_score,
                has_tech=has_tech,
                lead_score=lead_score
            )
            
            # Check if this lead already exists in DB to prevent duplicates (same user & text)
            existing_lead = db.query(Lead).filter(
                Lead.username == post["username"],
                Lead.post_text == text
            ).first()
            
            if not existing_lead:
                # Save to database
                db_lead = Lead(
                    username=post["username"],
                    platform=post["platform"],
                    post_text=text,
                    post_date=post["post_date"],
                    intent_score=intent_score,
                    sentiment=sentiment,
                    sentiment_score=sentiment_score,
                    tech_stack=tech_stack,
                    location=location,
                    lead_score=lead_score,
                    conversion_probability=conversion_prob,
                    status="New"
                )
                db.add(db_lead)
                db.commit()
                db.refresh(db_lead)
                
                # Create initial interaction
                init_interaction = Interaction(
                    lead_id=db_lead.id,
                    type="Discovery",
                    details=f"Lead discovered via {post['platform']} simulator. Intent Score: {round(intent_score, 2)}, Sentiment: {sentiment}, Extracted Tech: {tech_stack}."
                )
                db.add(init_interaction)
                db.commit()
                
                saved_leads_count += 1
                
        processed_posts.append(post_details)
        
    return {
        "processed_count": len(posts),
        "saved_leads_count": saved_leads_count,
        "processed_posts": processed_posts
    }

# --- ANALYTICS / METRICS ---

@app.get("/analytics")
def get_analytics(db: Session = Depends(get_db)):
    """
    Returns aggregated metrics for the frontend dashboard charts.
    """
    # 1. Total counts
    total_leads = db.query(Lead).count()
    if total_leads == 0:
        return {
            "total_leads": 0,
            "avg_lead_score": 0,
            "status_distribution": {},
            "sentiment_distribution": {},
            "tech_distribution": {}
        }
        
    # 2. Avg Lead Score
    avg_score = db.query(func.avg(Lead.lead_score)).scalar()
    
    # 3. Status Distribution
    status_counts = db.query(Lead.status, func.count(Lead.id)).group_by(Lead.status).all()
    status_dist = {status: count for status, count in status_counts}
    
    # 4. Sentiment Distribution
    sentiment_counts = db.query(Lead.sentiment, func.count(Lead.id)).group_by(Lead.sentiment).all()
    sentiment_dist = {sent: count for sent, count in sentiment_counts}
    
    # 5. Tech Stack Distribution
    leads = db.query(Lead.tech_stack).all()
    tech_counts = {}
    for l in leads:
        if l.tech_stack and l.tech_stack != "Not Specified":
            for tech in l.tech_stack.split(", "):
                tech_counts[tech] = tech_counts.get(tech, 0) + 1
                
    return {
        "total_leads": total_leads,
        "avg_lead_score": round(float(avg_score), 1) if avg_score else 0,
        "status_distribution": status_dist,
        "sentiment_distribution": sentiment_dist,
        "tech_distribution": tech_counts
    }

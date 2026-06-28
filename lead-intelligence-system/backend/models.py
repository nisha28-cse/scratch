import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.database import Base

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), nullable=False)
    platform = Column(String(50), nullable=False)  # Twitter, Reddit, Facebook, etc.
    post_text = Column(Text, nullable=False)
    post_date = Column(DateTime, default=datetime.datetime.utcnow)
    
    # AI & NLP outputs
    intent_score = Column(Float, default=0.0)      # Raw ML intent prediction probability
    sentiment = Column(String(20), default="Neutral") # Negative, Neutral, Positive
    sentiment_score = Column(Float, default=0.0)    # VADER compound score (-1.0 to 1.0)
    
    # 3rd Operational Tweak: Explicit tech stack storage
    tech_stack = Column(String(255), default="")    # Comma-separated (e.g., "WordPress, React")
    location = Column(String(100), default="Unknown")
    
    # Lead Scoring & Conversion Metrics
    lead_score = Column(Integer, default=0)         # Score from 0 to 100
    conversion_probability = Column(Float, default=0.0) # ML predicted probability of conversion
    
    # CRM Fields
    status = Column(String(50), default="New")      # New, Contacted, In Progress, Closed-Won, Closed-Lost
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    interactions = relationship("Interaction", back_populates="lead", cascade="all, delete-orphan")


class Competitor(Base):
    __tablename__ = "competitors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    social_handle = Column(String(100), default="")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class Keyword(Base):
    __tablename__ = "keywords"

    id = Column(Integer, primary_key=True, index=True)
    keyword = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    type = Column(String(50), nullable=False)  # Email, DM, Call, Status Change, Note
    details = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    lead = relationship("Lead", back_populates="interactions")

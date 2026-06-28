from backend.database import SessionLocal
from backend.models import Keyword, Competitor, Lead

def verify_seeding():
    print("[*] Connecting to SQLite database to verify seeds...")
    db = SessionLocal()
    try:
        keywords = db.query(Keyword).all()
        print(f"\n[+] Seeded Keywords ({len(keywords)}):")
        for kw in keywords:
            print(f"  - {kw.keyword} (Added: {kw.created_at})")
            
        competitors = db.query(Competitor).all()
        print(f"\n[+] Seeded Competitors ({len(competitors)}):")
        for comp in competitors:
            print(f"  - {comp.name} | Handle: {comp.social_handle or 'None'}")
            
        leads = db.query(Lead).all()
        print(f"\n[+] Discovered Leads: {len(leads)}")
        
    except Exception as e:
        print(f"[-] Database verification error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    verify_seeding()

import random
import datetime

# Predefined templates of social media posts for our simulated scraper/crawler
MOCK_TEMPLATES = [
    # Leads (intent = 1)
    {
        "platform": "Twitter",
        "username": "@boba_delight",
        "text": "Our current Squarespace site is so slow and clunky. Need a web designer in Los Angeles to migrate us to Shopify and build a custom order page. Hit my DMs with portfolios!",
        "days_ago": 1
    },
    {
        "platform": "Reddit",
        "username": "u/marketing_maven_nyc",
        "text": "Looking for a professional web designer to build a brand new portfolio website for our agency in New York. Budget is $5,000. We prefer WordPress or Webflow. Timeline is 3 weeks.",
        "days_ago": 2
    },
    {
        "platform": "Facebook",
        "username": "Sarah Jenkins",
        "text": "Can anyone recommend a good local web design company? Our family restaurant website is broken, and we need a complete redesign. Location: Chicago.",
        "days_ago": 0
    },
    {
        "platform": "Twitter",
        "username": "@tech_startup_ceo",
        "text": "We need a SaaS landing page built using React and Tailwind CSS. Must be fully responsive and SEO optimized. Looking to hire immediately. Budget: $4000.",
        "days_ago": 1
    },
    {
        "platform": "Reddit",
        "username": "u/organic_grind",
        "text": "Need help setting up a WooCommerce store. My developer vanished halfway through the project. I have a $1500 budget to get it finished and launched. Location: Seattle.",
        "days_ago": 3
    },
    {
        "platform": "Facebook",
        "username": "Robert Miller",
        "text": "Our business website is so outdated it doesn't work on mobile phones. Need a web developer to rewrite it. Maybe use Wix or WordPress? Recommendations?",
        "days_ago": 2
    },
    {
        "platform": "Twitter",
        "username": "@fitness_coach_dan",
        "text": "Looking for a web designer to create a landing page for my online training program. Needs email subscription integration.",
        "days_ago": 0
    },
    {
        "platform": "Reddit",
        "username": "u/dental_clinic_admin",
        "text": "We need a website redesign for our dental practice in Boston. Looking for agencies that specialize in medical SEO and clean design.",
        "days_ago": 4
    },
    
    # Competitor Mentions (intent = 1 or 0, showing competitor tracking)
    {
        "platform": "Twitter",
        "username": "@frustrated_biz",
        "text": "Extremely disappointed with PixelPerfect Designs. They charged us $8k for a buggy WordPress site and won't respond to support requests. Need a new developer to take over.",
        "days_ago": 1
    },
    {
        "platform": "Reddit",
        "username": "u/store_owner_9",
        "text": "Has anyone here worked with ApexWeb Solutions? They quoted me $10k for a Shopify store. Is that a normal price or should I look elsewhere?",
        "days_ago": 2
    },
    
    # Non-Leads (intent = 0)
    {
        "platform": "Twitter",
        "username": "@web_design_daily",
        "text": "10 CSS tips to improve your website's load speed. Grid vs Flexbox is always a great debate. Check out our latest article!",
        "days_ago": 1
    },
    {
        "platform": "Reddit",
        "username": "u/react_dev_helper",
        "text": "React 19 is officially out! Check out the documentation for the new server components and hook updates.",
        "days_ago": 2
    },
    {
        "platform": "Facebook",
        "username": "David Cooper",
        "text": "Just finished building my personal portfolio using HTML and vanilla CSS. Feels good to finally publish it!",
        "days_ago": 3
    },
    {
        "platform": "Twitter",
        "username": "@tech_news_bot",
        "text": "Study shows 53% of mobile users abandon sites that take longer than 3 seconds to load. Web performance is critical.",
        "days_ago": 0
    },
    {
        "platform": "Reddit",
        "username": "u/graphic_designer_101",
        "text": "Figma is introducing some incredible new prototyping animations. What are your thoughts on their new UI updates?",
        "days_ago": 5
    },
    {
        "platform": "Facebook",
        "username": "Emma Watson",
        "text": "Web design is not just about making things look pretty; it's about solving user problems and conversion rate optimization.",
        "days_ago": 4
    }
]

def generate_random_posts(count: int = 5) -> list[dict]:
    """
    Generates a list of random simulated social media posts.
    """
    posts = []
    
    # Select random samples
    selected = random.choices(MOCK_TEMPLATES, k=count)
    
    for item in selected:
        # Generate a timestamp based on days_ago
        post_time = datetime.datetime.utcnow() - datetime.timedelta(
            days=item["days_ago"],
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )
        
        # Sometimes randomize username slightly to simulate different users
        username = item["username"]
        if random.random() > 0.5:
            username += str(random.randint(10, 99))
            
        posts.append({
            "platform": item["platform"],
            "username": username,
            "post_text": item["text"],
            "post_date": post_time
        })
        
    return posts

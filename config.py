import os
from dotenv import load_dotenv
load_dotenv()
DATABASE_URL=os.getenv("DATABASE_URL","sqlite:///./cloudguard.db")
AWS_PROFILE=os.getenv("AWS_PROFILE") or None
AWS_REGION=os.getenv("AWS_REGION","us-east-1")
AWS_COST_EXPLORER_ENABLED=os.getenv("AWS_COST_EXPLORER_ENABLED","false").lower()=="true"

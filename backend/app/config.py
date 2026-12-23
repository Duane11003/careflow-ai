from dotenv import load_dotenv
import os

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")
COGNITO_REGION=os.getenv("COGNITO_REGION")
COGNITO_USER_POOL_ID=os.getenv("COGNITO_USER_POOL_ID")
COGNITO_CLIENT_ID=os.getenv("COGNITO_CLIENT_ID")



if OPENAI_API_KEY is None:
    raise ValueError("No open api key found")

if DATABASE_URL is None:
    raise ValueError("No DATABASE_URL found")

if COGNITO_REGION is None:
    raise ValueError("No COGNITO_REGION found")

if COGNITO_USER_POOL_ID is None:
    raise ValueError("No COGNITO_USER_POOL_ID found")

if COGNITO_CLIENT_ID is None:
    raise ValueError("No COGNITO_CLIENT_ID found")

COGNITO_ISSUER = (
    f"https://cognito-idp.{COGNITO_REGION}.amazonaws.com/"
    f"{COGNITO_USER_POOL_ID}"
)

COGNITO_JWKS_URL = f"{COGNITO_ISSUER}/.well-known/jwks.json"
import httpx
from fastapi import HTTPException
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class PhotonAuth:
    def __init__(self):
        self.base_url = settings.PHOTON_BASE_URL
        self.api_key = settings.PHOTON_API_KEY
    
    async def verify_oauth_token(self, provider: str, token: str) -> dict:
        """Verify OAuth token with Photon"""
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "provider": provider,
                    "token": token
                }
                
                response = await client.post(
                    f"{self.base_url}/auth/verify",
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    logger.error(f"Photon auth failed: {response.status_code} - {response.text}")
                    raise HTTPException(status_code=401, detail="Authentication failed")
                    
        except httpx.RequestError as e:
            logger.error(f"Photon auth request error: {str(e)}")
            raise HTTPException(status_code=503, detail="Authentication service unavailable")
    
    async def initiate_email_login(self, email: str) -> dict:
        """Initiate passwordless email login"""
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "email": email,
                    "redirect_url": "http://localhost:3000/auth/callback"  # Update with your frontend URL
                }
                
                response = await client.post(
                    f"{self.base_url}/auth/email/login",
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    logger.error(f"Email login initiation failed: {response.status_code} - {response.text}")
                    raise HTTPException(status_code=400, detail="Email login initiation failed")
                    
        except httpx.RequestError as e:
            logger.error(f"Email login request error: {str(e)}")
            raise HTTPException(status_code=503, detail="Authentication service unavailable")
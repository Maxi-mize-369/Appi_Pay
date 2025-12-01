from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from typing import Optional
import logging
import secrets
from datetime import datetime

from app.auth.photon_auth import PhotonAuth
from app.auth.jwt_handler import create_access_token, verify_token
from app.wallet.aptos_wallet import AptosWalletManager
from app.ai.chat_manager import AIChatManager
from app.database.models import db

router = APIRouter()
security = HTTPBearer()
logger = logging.getLogger(__name__)

# Pydantic models
class OAuthLoginRequest(BaseModel):
    provider: str
    token: str

class EmailLoginRequest(BaseModel):
    email: str

class UpdateProfileRequest(BaseModel):
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None

class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    wallet_address: str
    is_new_user: bool

class ChatMessageRequest(BaseModel):
    message: str
    agent_type: str = "general"  # general, budget, security

class ChatMessageResponse(BaseModel):
    response: str
    message_id: str

@router.post("/auth/oauth", response_model=AuthResponse)
async def oauth_login(request: OAuthLoginRequest):
    """OAuth login with Photon"""
    try:
        photon_auth = PhotonAuth()
        # For demo purposes, we'll simulate successful auth
        # auth_result = await photon_auth.verify_oauth_token(request.provider, request.token)
        
        # Mock auth result for now
        auth_result = {
            "user_id": f"photon_{secrets.token_hex(8)}",
            "email": f"user{secrets.token_hex(4)}@example.com",
            "name": "Demo User",
            "avatar": None
        }
        
        # Check if user exists
        user = db.get_user_by_photon_id(auth_result.get("user_id"))
        
        if not user:
            # Create new user
            user_id = db.create_user(
                photon_id=auth_result.get("user_id"),
                email=auth_result.get("email"),
                full_name=auth_result.get("name"),
                avatar_url=auth_result.get("avatar")
            )
            
            # Generate wallet for new user
            wallet_manager = AptosWalletManager()
            wallet = wallet_manager.generate_wallet()
            
            # Save wallet to database
            db.create_wallet(
                user_id=user_id,
                address=wallet["address"],
                public_key=wallet["public_key"],
                private_key_encrypted=wallet["private_key_encrypted"]
            )
            
            is_new_user = True
        else:
            user_id = user["id"]
            is_new_user = False
        
        # Get user's primary wallet
        wallet = db.get_primary_wallet(user_id)
        
        # Create JWT token
        access_token = create_access_token(
            data={"sub": str(user_id), "email": auth_result.get("email", "")}
        )
        
        return AuthResponse(
            access_token=access_token,
            user_id=user_id,
            wallet_address=wallet["address"] if wallet else "0x0",
            is_new_user=is_new_user
        )
        
    except Exception as e:
        logger.error(f"OAuth login error: {str(e)}")
        raise HTTPException(status_code=401, detail="Authentication failed")

@router.post("/auth/email/initiate")
async def initiate_email_login(request: EmailLoginRequest):
    """Initiate passwordless email login"""
    try:
        photon_auth = PhotonAuth()
        # For demo, we'll simulate the email sending
        # result = await photon_auth.initiate_email_login(request.email)
        
        return {
            "message": "Login email sent successfully",
            "email": request.email,
            "status": "sent"
        }
        
    except Exception as e:
        logger.error(f"Email login initiation error: {str(e)}")
        raise HTTPException(status_code=400, detail="Failed to send login email")


@router.post("/auth/email/verify", response_model=AuthResponse)
async def email_verify(request: EmailLoginRequest):
    """Verify email login (simple passwordless flow). Creates user if not exists and returns a JWT."""
    try:
        user = db.get_user_by_email(request.email)

        if not user:
            # Create new user without photon_id
            user_id = db.create_user(
                photon_id=None,
                email=request.email,
                full_name=None,
                avatar_url=None
            )

            # Generate wallet for new user
            wallet_manager = AptosWalletManager()
            wallet = wallet_manager.generate_wallet()

            # Save wallet to database
            db.create_wallet(
                user_id=user_id,
                address=wallet["address"],
                public_key=wallet["public_key"],
                private_key_encrypted=wallet["private_key_encrypted"]
            )

            is_new_user = True
        else:
            user_id = user["id"]
            is_new_user = False

        wallet = db.get_primary_wallet(user_id)

        access_token = create_access_token(
            data={"sub": str(user_id), "email": request.email}
        )

        return AuthResponse(
            access_token=access_token,
            user_id=user_id,
            wallet_address=wallet["address"] if wallet else "0x0",
            is_new_user=is_new_user
        )

    except Exception as e:
        logger.error(f"Email verify error: {str(e)}")
        raise HTTPException(status_code=400, detail="Failed to verify email login")


@router.put("/user/profile")
async def update_user_profile(request: UpdateProfileRequest, token: str = Depends(security)):
    """Update profile fields for the authenticated user."""
    payload = verify_token(token.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = int(payload.get("sub"))

    success = db.update_user(
        user_id,
        full_name=request.full_name,
        avatar_url=request.avatar_url
    )

    if not success:
        raise HTTPException(status_code=400, detail="No fields provided to update")

    user = db.get_user_by_id(user_id)
    return {"message": "Profile updated successfully", "user": user}

@router.get("/user/profile")
async def get_user_profile(token: str = Depends(security)):
    """Get user profile (protected route)"""
    payload = verify_token(token.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    user = db.get_user_by_id(int(user_id))
    wallet = db.get_primary_wallet(int(user_id))
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "user_id": user["id"],
        "email": user["email"],
        "full_name": user["full_name"],
        "wallet_address": wallet["address"] if wallet else "0x0",
        "avatar_url": user["avatar_url"]
    }

@router.get("/wallet/balance")
async def get_wallet_balance(token: str = Depends(security)):
    """Get wallet balance (protected route)"""
    payload = verify_token(token.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    wallet = db.get_primary_wallet(int(user_id))
    
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    
    # Mock balance - replace with actual Aptos query
    wallet_manager = AptosWalletManager()
    balance = await wallet_manager.get_account_balance(wallet["address"])
    
    return {
        "balance_apt": balance,
        "balance_usd": balance * 8.5,  # Mock conversion rate
        "address": wallet["address"]
    }

@router.get("/transactions")
async def get_transactions(token: str = Depends(security)):
    """Get user transactions (protected route)"""
    payload = verify_token(token.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )
    
    user_id = payload.get("sub")
    transactions = db.get_user_transactions(int(user_id))
    
    return {
        "transactions": transactions,
        "count": len(transactions)
    }

# AI Chat endpoints
@router.post("/ai/chat", response_model=ChatMessageResponse)
async def chat_with_ai(
    request: ChatMessageRequest,
    token: str = Depends(security)
):
    """Chat with AI assistant"""
    payload = verify_token(token.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )
    
    user_id = payload.get("sub", "unknown")
    
    try:
        chat_manager = AIChatManager()
        context = {"agent_type": request.agent_type}
        
        response = await chat_manager.process_message(
            user_id=user_id,
            message=request.message,
            context=context
        )
        
        # Save chat history
        db.save_chat_message(
            user_id=int(user_id),
            message=request.message,
            response=response,
            agent_type=request.agent_type
        )
        
        return ChatMessageResponse(
            response=response,
            message_id=f"msg_{user_id}_{hash(request.message)}"
        )
        
    except Exception as e:
        logger.error(f"AI chat error: {str(e)}")
        raise HTTPException(status_code=500, detail="AI service temporarily unavailable")

@router.post("/ai/chat/clear")
async def clear_chat_history(token: str = Depends(security)):
    """Clear chat history for user"""
    payload = verify_token(token.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )
    
    user_id = payload.get("sub", "unknown")
    
    try:
        chat_manager = AIChatManager()
        chat_manager.clear_memory(user_id)
        
        return {"message": "Chat history cleared successfully"}
        
    except Exception as e:
        logger.error(f"Clear chat error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to clear chat history")

@router.get("/ai/agents")
async def get_ai_agents(token: str = Depends(security)):
    """Get available AI agents and their suggestions"""
    payload = verify_token(token.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )
    
    try:
        chat_manager = AIChatManager()
        agents = chat_manager.get_agent_suggestions()
        
        return {
            "agents": agents,
            "general_suggestions": [
                "How do I send money to someone?",
                "What are the transaction fees?",
                "How does fee-back rewards work?",
                "Explain Aptos blockchain security",
                "How to check my transaction history?"
            ]
        }
        
    except Exception as e:
        logger.error(f"Get agents error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to load agents")

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "aptos-pay-api",
        "timestamp": datetime.now().isoformat()
    }
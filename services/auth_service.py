"""
Authentication Service - Handles user authentication and session management
"""
from jose import jwt, JWTError
import bcrypt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from config.settings import settings


class AuthService:
    """Handles user authentication with JWT tokens"""
    
    def __init__(self):
        # Use Gemini API key as JWT secret (in production, use a separate secret)
        self.jwt_secret = settings.gemini_api_key or "medichain-secret-key-change-in-production"
        self.jwt_algorithm = "HS256"
        self.access_token_expire_minutes = 60 * 24 * 7  # 7 days
    
    def hash_password(self, password: str) -> str:
        """Hash a password using bcrypt directly"""
        try:
            # Convert password to bytes
            password_bytes = password.encode('utf-8')
            
            # Bcrypt has a max password length of 72 bytes
            if len(password_bytes) > 72:
                password_bytes = password_bytes[:72]
            
            # Generate salt and hash
            salt = bcrypt.gensalt()
            hashed = bcrypt.hashpw(password_bytes, salt)
            
            # Return as string
            return hashed.decode('utf-8')
        except Exception as e:
            print(f"Error in hash_password: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against a hash"""
        try:
            # Convert to bytes
            password_bytes = plain_password.encode('utf-8')
            
            # Bcrypt has a max password length of 72 bytes
            if len(password_bytes) > 72:
                password_bytes = password_bytes[:72]
            
            hashed_bytes = hashed_password.encode('utf-8')
            
            # Verify
            return bcrypt.checkpw(password_bytes, hashed_bytes)
        except Exception as e:
            print(f"Password verification error: {e}")
            return False
    
    def create_access_token(self, data: Dict[str, Any]) -> str:
        """Create a JWT access token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode.update({"exp": expire})
        
        encoded_jwt = jwt.encode(
            to_encode,
            self.jwt_secret,
            algorithm=self.jwt_algorithm
        )
        return encoded_jwt
    
    def decode_access_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Decode and verify a JWT token"""
        try:
            payload = jwt.decode(
                token,
                self.jwt_secret,
                algorithms=[self.jwt_algorithm]
            )
            return payload
        except JWTError as e:
            print(f"JWT decode error: {e}")
            return None
    
    def create_user_tokens(self, patient_id: str, email: str) -> Dict[str, str]:
        """Create access token for a user"""
        token_data = {
            "patient_id": patient_id,
            "email": email,
            "type": "access"
        }
        access_token = self.create_access_token(token_data)
        
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }


# Singleton instance
auth_service = AuthService()

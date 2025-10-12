import base64
import hashlib
import secrets
import requests
from typing import Dict, Optional, Any
from urllib.parse import urlencode
from datetime import datetime, timedelta
import jwt
from fastapi import HTTPException, status
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class XeroOAuthManager:
    """
    Implements OAuth 2.0 with PKCE flow for Xero integration
    """
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.auth_url = "https://login.xero.com/identity/connect/authorize"
        self.token_url = "https://identity.xero.com/connect/token"
        self.user_info_url = "https://api.xero.com/identity/api.xro/2.0/Users"
        self.scopes = [
            "openid",
            "profile",
            "email",
            "accounting.transactions",
            "accounting.transactions.read",
            "accounting.reports.read",
            "accounting.journals.read",
            "accounting.settings",
            "accounting.settings.read",
            "accounting.contacts",
            "accounting.contacts.read",
            "accounting.attachments",
            "accounting.attachments.read",
            "offline_access"
        ]

    def generate_pkce_pair(self) -> tuple[str, str]:
        """
        Generate a code verifier and code challenge for PKCE
        """
        code_verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8')
        # Remove padding
        code_verifier = code_verifier.rstrip('=')
        
        # Generate code challenge
        code_challenge = hashlib.sha256(code_verifier.encode('utf-8')).digest()
        code_challenge = base64.urlsafe_b64encode(code_challenge).decode('utf-8')
        code_challenge = code_challenge.rstrip('=')
        
        return code_verifier, code_challenge

    def get_auth_url(self, state: Optional[str] = None) -> str:
        """
        Generate the authorization URL for Xero OAuth
        """
        code_verifier, code_challenge = self.generate_pkce_pair()
        
        params = {
            'response_type': 'code',
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'scope': ' '.join(self.scopes),
            'state': state or secrets.token_urlsafe(16),
            'code_challenge': code_challenge,
            'code_challenge_method': 'S256'
        }
        
        # Store the code_verifier in session or state for later use
        # In a real implementation, this would be stored securely
        auth_url = f"{self.auth_url}?{urlencode(params)}"
        
        return auth_url, code_verifier

    def exchange_code_for_token(self, 
                                authorization_code: str, 
                                code_verifier: str) -> Dict[str, Any]:
        """
        Exchange authorization code for access and refresh tokens
        """
        payload = {
            'grant_type': 'authorization_code',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'code': authorization_code,
            'redirect_uri': self.redirect_uri,
            'code_verifier': code_verifier
        }

        headers = {
            'Content-Type': 'application/x-www-form-urlencoded'
        }

        response = requests.post(self.token_url, data=payload, headers=headers)

        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Error exchanging code for token: {response.text}"
            )

        token_data = response.json()
        
        # Add expiration time
        token_data['expires_at'] = datetime.utcnow() + timedelta(seconds=token_data['expires_in'])
        
        return token_data

    def refresh_access_token(self, refresh_token: str) -> Dict[str, Any]:
        """
        Refresh the access token using the refresh token
        """
        payload = {
            'grant_type': 'refresh_token',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'refresh_token': refresh_token
        }

        headers = {
            'Content-Type': 'application/x-www-form-urlencoded'
        }

        response = requests.post(self.token_url, data=payload, headers=headers)

        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Error refreshing token: {response.text}"
            )

        token_data = response.json()
        
        # Add expiration time
        token_data['expires_at'] = datetime.utcnow() + timedelta(seconds=token_data['expires_in'])
        
        return token_data

    def validate_token(self, access_token: str) -> bool:
        """
        Validate the access token by making a request to Xero's user info endpoint
        """
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }

        response = requests.get(self.user_info_url, headers=headers)

        return response.status_code == 200
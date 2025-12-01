from aptos_sdk.account import Account
from aptos_sdk.async_client import RestClient
from aptos_sdk import ed25519
import json
import logging
from cryptography.fernet import Fernet
import base64
from app.config import settings

logger = logging.getLogger(__name__)

class AptosWalletManager:
    def __init__(self):
        self.client = RestClient(settings.APTOS_NODE_URL)
        # In production, use a secure key from environment variables
        self.cipher_suite = Fernet(base64.urlsafe_b64encode(settings.JWT_SECRET_KEY.encode()[:32].ljust(32, b'\0')))
    
    def generate_wallet(self) -> dict:
        """Generate a new Aptos wallet"""
        try:
            account = Account.generate()

            # Extract private key bytes in a safe way
            private_key_bytes = account.private_key.to_bytes()
            private_key_encrypted = self.cipher_suite.encrypt(private_key_bytes).decode()

            # Public key as hex
            try:
                public_key_bytes = account.public_key().to_bytes()
            except Exception:
                # fallback: try to get crypto bytes
                public_key_bytes = account.public_key().to_crypto_bytes()

            # Address string (AccountAddress -> string with 0x prefix)
            address_str = str(account.account_address)

            return {
                "address": address_str,
                "public_key": public_key_bytes.hex(),
                "private_key_encrypted": private_key_encrypted
            }
        except Exception as e:
            logger.error(f"Wallet generation error: {str(e)}")
            raise Exception("Failed to generate wallet")
    
    async def get_account_balance(self, address: str) -> float:
        """Get account balance in APT"""
        try:
            resource = await self.client.account_resource(
                address,
                "0x1::coin::CoinStore<0x1::aptos_coin::AptosCoin>"
            )
            balance = int(resource["data"]["coin"]["value"])
            return balance / 100000000  # Convert from octas to APT
        except Exception as e:
            logger.error(f"Balance check error for {address}: {str(e)}")
            return 0.0
    
    async def fund_account(self, address: str) -> bool:
        """Fund account using faucet (for devnet)"""
        try:
            await self.client.faucet_fund_address(address, 100000000)  # 1 APT
            return True
        except Exception as e:
            logger.error(f"Account funding error: {str(e)}")
            return False
    
    def decrypt_private_key(self, encrypted_key: str) -> bytes:
        """Decrypt private key for transaction signing"""
        try:
            decrypted = self.cipher_suite.decrypt(encrypted_key.encode())
            return decrypted
        except Exception as e:
            logger.error(f"Private key decryption error: {str(e)}")
            raise Exception("Failed to decrypt private key")
    
    def create_account_from_private_key(self, private_key_bytes: bytes):
        """Create Account object from decrypted private key bytes"""
        try:
            private_key = ed25519.PrivateKey.from_bytes(private_key_bytes)
            return Account(private_key)
        except Exception as e:
            logger.error(f"Account creation from private key error: {str(e)}")
            raise Exception("Failed to create account from private key")
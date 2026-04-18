import os
import base64
import hashlib
import re
import httpx
from app.core.config import settings


class XService:
    AUTH_URL = "https://twitter.com/i/oauth2/authorize"
    TOKEN_URL = "https://api.twitter.com/2/oauth2/token"
    TWEETS_URL = "https://api.twitter.com/2/tweets"
    SEARCH_URL = "https://api.twitter.com/2/tweets/search/recent"
    ME_URL = "https://api.twitter.com/2/users/me"

    @staticmethod
    def generate_pkce_pair():
        verifier = base64.urlsafe_b64encode(os.urandom(40)).decode("utf-8")
        verifier = re.sub(r"[^a-zA-Z0-9]", "", verifier)[:64]
        challenge = (
            base64.urlsafe_b64encode(
                hashlib.sha256(verifier.encode()).digest()
            )
            .decode("utf-8")
            .rstrip("=")
        )
        return verifier, challenge

    def _basic_auth_header(self) -> str:
        creds = f"{settings.X_CLIENT_ID}:{settings.X_CLIENT_SECRET}"
        return "Basic " + base64.b64encode(creds.encode()).decode()

    def build_auth_url(self, state: str, challenge: str) -> str:
        scopes = "tweet.read tweet.write users.read offline.access"
        return (
            f"{self.AUTH_URL}?response_type=code"
            f"&client_id={settings.X_CLIENT_ID}"
            f"&redirect_uri={settings.X_REDIRECT_URI}"
            f"&scope={scopes.replace(' ', '%20')}"
            f"&state={state}"
            f"&code_challenge={challenge}"
            f"&code_challenge_method=S256"
        )

    async def exchange_code(self, code: str, verifier: str) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                self.TOKEN_URL,
                data={
                    "code": code,
                    "grant_type": "authorization_code",
                    "client_id": settings.X_CLIENT_ID,
                    "redirect_uri": settings.X_REDIRECT_URI,
                    "code_verifier": verifier,
                },
                headers={"Authorization": self._basic_auth_header()},
            )
            return resp.json()

    async def refresh_token(self, refresh_token: str) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                self.TOKEN_URL,
                data={
                    "refresh_token": refresh_token,
                    "grant_type": "refresh_token",
                    "client_id": settings.X_CLIENT_ID,
                },
                headers={"Authorization": self._basic_auth_header()},
            )
            return resp.json()

    async def get_me(self, access_token: str) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                self.ME_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            return resp.json()

    async def post_tweet(self, access_token: str, text: str) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                self.TWEETS_URL,
                json={"text": text},
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Content-Type": "application/json",
                },
            )
            return resp.json()

    async def reply_tweet(self, access_token: str, text: str, reply_to_id: str) -> dict:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                self.TWEETS_URL,
                json={"text": text, "reply": {"in_reply_to_tweet_id": reply_to_id}},
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Content-Type": "application/json",
                },
            )
            return resp.json()

    async def search_recent(self, access_token: str, query: str, max_results: int = 20) -> dict:
        """Search recent tweets for a niche query."""
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                self.SEARCH_URL,
                params={
                    "query": f"{query} -is:retweet lang:en",
                    "max_results": max_results,
                    "tweet.fields": "public_metrics,created_at,author_id",
                },
                headers={"Authorization": f"Bearer {access_token}"},
            )
            return resp.json()


x_service = XService()

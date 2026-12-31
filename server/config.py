from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")
    app_env: Literal["development", "production"] = "development"
    groq_api_key: SecretStr = SecretStr("")
    groq_model: str = "openai/gpt-oss-20b"
    groq_fallback_model: str = "openai/gpt-oss-20b"
    groq_vision_model: str = "qwen/qwen3.8-27b"
    langfuse_public_key: str = ""
    langfuse_secret_key: SecretStr = SecretStr("")
    langfuse_base_url: str = "https://cloud.langfuse.com"
    pinecone_index_host: str = ""
    pinecone_index_name: str = "portfolio-ai"
    pinecone_api_key: SecretStr = SecretStr("")
    pinecone_namespace: str = "portfolio-v1"
    origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    requests_per_minute: int = 20
    max_concurrent: int = 6
    timeout_seconds: int = 45

    def validate_deployment(self, *, seed=False):

        def https_origin(value):
            u = urlsplit(value.strip())
            return (
                u.scheme == "https"
                and bool(u.hostname)
                and not (u.username or u.password or u.query or u.fragment or u.path)
            )

        if not self.pinecone_api_key.get_secret_value().strip():
            raise RuntimeError(
                "Set PINECONE_API_KEY for the selected Pinecone project."
            )
        if not self.pinecone_namespace.strip():
            raise RuntimeError("PINECONE_NAMESPACE must be nonempty.")
        if self.pinecone_index_host:
            host = self.pinecone_index_host.strip().rstrip("/")
            if "://" not in host:
                host = "https://" + host
            if not https_origin(host) or not urlsplit(host).hostname.endswith(
                ".pinecone.io"
            ):
                raise RuntimeError("Use the Pinecone index host from the console.")
            self.pinecone_index_host = host
        elif self.app_env == "production" or not self.pinecone_index_name.strip():
            raise RuntimeError("Set PINECONE_INDEX_HOST to the index endpoint.")
        if self.app_env != "production":
            return
        if not seed:
            if not self.groq_api_key.get_secret_value().strip():
                raise RuntimeError("Production requires GROQ_API_KEY.")
            if not all(https_origin(o) for o in self.origins.split(",")):
                raise RuntimeError(
                    "Set ORIGINS to exact HTTPS frontend origins without trailing slashes."
                )

import os
# from typing import Dict

# Load configuration from environment variables with defaults
HOST = os.getenv("HOST", "https://datashare.ds2.icelab.cloud")
CONSUMER_CONTROL_PLANE = os.getenv("CONSUMER_CONTROL_PLANE", "https://datashare.ds2.icelab.cloud/consumer/cp")
CONSUMER_FEDERATED_CATALOG = os.getenv("CONSUMER_FEDERATED_CATALOG", "https://datashare.ds2.icelab.cloud/consumer/cs")
PROVIDER_FEDERATED_CATALOG = os.getenv("CONSUMER_FEDERATED_CATALOG", "https://datashare.ds2.icelab.cloud/consumer/cs")
CONSUMER_FEDERATED_CATALOG2 = os.getenv("CONSUMER_FEDERATED_CATALOG2", "https://datashare.ds2.icelab.cloud/consumer/fc")
REQUESTED_CATALOG = os.getenv("REQUESTED_CATALOG", "https://datashare.ds2.icelab.cloud/consumer/cp")
PROVIDER_DSP_URL = os.getenv("PROVIDER_DSP_URL", "http://provider-qna-controlplane:8082")
PROVIDER_ID = os.getenv("PROVIDER_ID", "did:web:provider-identityhub%3A7083:provider")
CONSUMER_ID = os.getenv("CONSUMER_ID", "did:web:consumer-identityhub%3A7083:consumer")
PROVIDER_PUBLIC_API = os.getenv("PROVIDER_PUBLIC_API", "https://datashare.ds2.icelab.cloud/provider-qna/public")
ASSET_REGISTRATION = os.getenv("ASSET_REGISTRATION", "https://datashare.ds2.icelab.cloud/provider-qna/cp")
PROVIDER_CATALOG_SERVER = os.getenv("PROVIDER_CATALOG_SERVER", "https://datashare.ds2.icelab.cloud/provider-catalog-server/cp/")

# API endpoints
CATALOG_URL = f"{REQUESTED_CATALOG}/api/management/v3/catalog/request"
CONTRACT_NEGOTIATION_URL = f"{CONSUMER_CONTROL_PLANE}/api/management/v3/contractnegotiations"
TRANSFER_PROCESS_URL = f"{CONSUMER_CONTROL_PLANE}/api/management/v3/transferprocesses"
POLICIES_URL = f"{CONSUMER_CONTROL_PLANE}/api/management/v3/policydefinitions"
ASSETS_URL = f"{CONSUMER_CONTROL_PLANE}/api/management/v3/assets"

API_KEY = os.getenv("API_KEY", "c3VwZXItdXNlcg==.c3VwZXItc2VjcmV0LWtleQo=")
CONTROL_PLANE_HEADERS = {
    "X-Api-Key": API_KEY,
    "Content-Type": "application/json"
}

CATALOG_HEADERS = {
    "X-API-Key": os.getenv("CATALOG_API_KEY", "password"),
    "Content-Type": "application/json"
}

PROVIDER_HEADERS = {
    "X-Api-Key": os.getenv("PROVIDER_API_KEY", "password"),
    "Content-Type": "application/json"
}

DEFAULT_CONSUMER_DID = os.getenv("DEFAULT_CONSUMER_DID", "did:web:consumer-identityhub%3A7083:consumer")

API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:8080").split(",") 
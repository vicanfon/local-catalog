from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any, Optional
import httpx
import asyncio
from edc_client import get_consumer_credentials, get_assets_with_permissions, establish_contract_and_transfer
from models import Credential, AssetWithPermissions
import json
from pymongo import MongoClient
from pydantic import BaseModel

# Mongo connection
client = MongoClient("mongodb://localhost:27017/")
db = client["validator_app"]      # database name
users_collection = db["users"]    # collection name

class LoginRequest(BaseModel):
    username: str

class EndpointRequest(BaseModel):
    endpoint: str
    participant_did: str

class Subscription(BaseModel):
    endpoint: str
    participant_did: str


# Import constants from edc_client
from config import (
    PROVIDER_DSP_URL,
    PROVIDER_CATALOG_SERVER,
    ASSET_REGISTRATION,
    CONSUMER_CONTROL_PLANE,
    TRANSFER_PROCESS_URL,
    PROVIDER_ID,
    CATALOG_HEADERS,
    CONTROL_PLANE_HEADERS,
    PROVIDER_PUBLIC_API,
    HOST,
    CONSUMER_FEDERATED_CATALOG,
    PROVIDER_FEDERATED_CATALOG
)

app = FastAPI(title="Validator REST API",
    description="API used provide access to the MVD API.",
    version="0.0.1",
    redoc_url="/validator-api/redoc",
    docs_url="/validator-api/docs",
    openapi_url="/validator-api/openapi.json")

# Configure CORS with default settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080", "http://localhost", "http://192.168.50.231:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Add CORS headers to all responses
@app.middleware("http")
async def add_cors_headers(request, call_next):
    if request.method == "OPTIONS":
        from starlette.responses import JSONResponse
        response = JSONResponse(
            content={"message": "Preflight request successful"},
            status_code=200,
        )
    else:
        response = await call_next(request)
    
    # Add CORS headers
    # response.headers["Access-Control-Allow-Origin"] = "http://localhost:8080"
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    
    return response


@app.get("/validator-api/credentials", response_model=List[Credential])
async def get_credentials(participant_id: str = "did:web:consumer-identityhub%3A7083:consumer"):

    return await get_consumer_credentials(participant_id=participant_id)


@app.get("/validator-api/debug")
async def debug():
    return {"status": "ok", "message": "Backend server is running"}

   
@app.get("/validator-api/assets")
async def get_assets(
    consumer_did: str = "did:web:consumer-identityhub%3A7083:consumer",
    endpoint: Optional[str] = None,
    did: Optional[str] = None
):

    print("Asset selection: ", consumer_did)   
    print("Asset endpoint is: ", endpoint)  
    print("Asset did is: ", did)  

    try:
        return await get_assets_with_permissions(consumer_did=consumer_did,end_point=endpoint, did=did)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/validator-api/contract")
async def establish_contract(request: Request):
    """Establish a contract negotiation for an asset"""
    try:
        body = await request.json()
        asset_id = body.get("asset_id")
        end_point = body.get("end_point")
        did = body.get("did")
        
        if not asset_id:
            raise HTTPException(status_code=400, detail="asset_id is required in the request body")
        
        print(f"Initiating contract negotiation for asset: {asset_id}")

        result = await establish_contract_and_transfer(asset_id, end_point, did)

        print("result for asset is: ", result)

        if not result.get("success"):
            print(f"Contract negotiation failed: {result.get('error')}")
            return result        

        return {
            "success": True,
            "negotiation_id": result.get("negotiation_id"),
            "contract_agreement_id": result.get("contract_agreement_id")
        }
    except Exception as e:
        print(f"Error establishing contract: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/validator-api/contract/transfer")
async def initiate_transfer(request: Request):
    """Initiate a data transfer for a contract agreement"""
    try:
        body = await request.json()
        
        # Extract values from the new request format
        asset_id = body.get("assetId")
        agreement_id = body.get("contractId")
        connector_id = body.get("connectorId", "provider")
        connector_address = body.get("connectorAddress")
        did = body.get("did")
        
        # Support both new and old request formats
        if not asset_id:
            asset_id = body.get("assetId")
        if not agreement_id:
            agreement_id = body.get("agreementId")
        
        if not agreement_id or not asset_id:
            raise HTTPException(status_code=400, detail="contractId (or agreementId) and assetId are required")
        
        print(f"Initiating transfer for agreement: {agreement_id}, asset: {asset_id}")
        
        # Create a transfer request
        transfer_req = {
            "@context": [
                "https://w3id.org/edc/connector/management/v0.0.1"
            ],
            "assetId": asset_id,
            "contractId": agreement_id,
            "connectorId": did,
            "counterPartyAddress": connector_address,
            "protocol": "dataspace-protocol-http",
            "transferType": "HttpData-PULL",
            "dataDestination": {
                "type": "HttpProxy"
            }
        }

        # transfer_req = {
        #     "@context": [
        #         "https://w3id.org/edc/connector/management/v0.0.1"
        #     ],
        #     "assetId": asset_id,
        #     "contractId": agreement_id,
        #     "connectorId": PROVIDER_ID,
        #     "counterPartyAddress": connector_address,
        #     "protocol": "dataspace-protocol-http",
        #     "transferType": "HttpData-PUSH",
        #     "dataDestination": {
        #         "type": "HttpData",
        #         "baseUrl": "http://host.docker.internal:4001/api/consumer/store"

        #     },

        # }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            transfer_resp = await client.post(
                TRANSFER_PROCESS_URL,
                json=transfer_req,
                headers=CATALOG_HEADERS
            )
            transfer_resp.raise_for_status()
            transfer_data = transfer_resp.json()
            
            transfer_id = transfer_data.get("@id")
            if not transfer_id:
                raise HTTPException(status_code=500, detail="Failed to get transfer ID from response")
            
            return {
                "success": True,
                "transfer_id": transfer_id,
                "message": "Transfer initiated successfully"
            }
    except Exception as e:
        print(f"Error initiating transfer: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/validator-api/contract/data/{transfer_id}/{provider}")
async def get_transfer_data(transfer_id: str, provider: str):
    """Get the data from a completed transfer"""
    if not transfer_id:
        raise HTTPException(status_code=400, detail="transfer_id is required")
    
    try:
        # First check if the transfer is completed
        async with httpx.AsyncClient(timeout=30.0) as client: 
            # Get the EDR data address from the consumer control plane
            edr_resp = await client.get(
                f"{CONSUMER_CONTROL_PLANE}/api/management/v3/edrs/{transfer_id}/dataaddress",
                headers=CATALOG_HEADERS
            )
            edr_resp.raise_for_status()
            edr_data = edr_resp.json()
            
            # Extract the endpoint and authorization from the EDR data address
            # endpoint = edr_data.get("endpoint")
            auth_token = edr_data.get("authorization")
            # auth_type = edr_data.get("authType", "bearer")
            
            # if not endpoint:
            #     raise HTTPException(status_code=500, detail="Endpoint not found in EDR data address")
            
            if not auth_token:
                raise HTTPException(status_code=500, detail="Authorization token not found in EDR data address")
            
            # Prepare headers for the data request
            data_headers = {}
            #if auth_type.lower() == "bearer":
            data_headers["Authorization"] = auth_token
            
            # Get the actual data from the provider's public API
            data_resp = await client.get(HOST+f"/{provider}/public"+"/api/public", headers=data_headers)
            data_resp.raise_for_status()
            
            # Try to parse as JSON, but return as text if not valid JSON
            try:
                return data_resp.json()
            except:
                return {"data": data_resp.text}
    except Exception as e:
        print(f"Error getting transfer data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/validator-api/contract/full")
async def establish_contract_full(asset_id: str = None, request: Request = None):
    if not asset_id:
        try:
            body = await request.json()
            asset_id = body.get("asset_id")
        except:
            pass
            
    if not asset_id:
        raise HTTPException(status_code=400, detail="asset_id is required as a query parameter or in the request body")
    
    print(f"Establishing contract for asset: {asset_id}")
    try:
        result = await establish_contract_and_transfer(asset_id)
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Failed to establish contract"))
        return result
    except Exception as e:
        print(f"Error in establish_contract_full: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/validator-api/participants")
async def get_participants():

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            participants_url = f"{CONSUMER_FEDERATED_CATALOG}/api/identity/v1alpha/participants"
            print(f"Fetching participants from: {participants_url}")
            
            resp = await client.get(
                participants_url,
                headers=CONTROL_PLANE_HEADERS
            )
            resp.raise_for_status()
            
            participants = resp.json()
            return participants
    except Exception as e:
        print(f"Error fetching participants: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/validator-api/assets/register")
async def register_asset(request: Request):
    """Register a new asset (without policies or contract definitions)"""
    try:
        # Parse request body
        body = await request.json()
        print("Registering asset with body: ", body)
        asset_name = body.get("name")
        asset_id = body.get("id")
        asset_description = body.get("description", "")
        endpoint_url = body.get("endpoint")
        attributes_metadata = body.get("attributesMetadata", {})

        if not asset_name or not endpoint_url:
            raise HTTPException(
                status_code=400,
                detail="Both name and endpoint URL are required"
            )

        async with httpx.AsyncClient(timeout=30.0) as client:
            # 1. Create the asset only
            asset_payload = {
                "@context": ["https://w3id.org/edc/connector/management/v0.0.1"],
                "@id": asset_id,
                "@type": "Asset",
                "properties": {
                    "description": asset_description,  
                    "published": "0",
                    "attributes": attributes_metadata,
                    "name": asset_name                         
                },                
                "dataAddress": {
                    "@type": "DataAddress",
                    "type": "HttpData",
                    "baseUrl": endpoint_url,
                    "proxyPath": "true",
                    "proxyQueryParams": "true"                             
                }
            }

            asset_resp = await client.post(
                f"{ASSET_REGISTRATION}/api/management/v3/assets",
                json=asset_payload,
                headers=CATALOG_HEADERS
            )
            asset_resp.raise_for_status()

            return {
                "success": True,
                "message": "Asset created successfully (not published yet)",
                "asset_id": asset_name
            }

    except httpx.HTTPStatusError as e:
        error_detail = f"Error in API call: {str(e)}. Response: {e.response.text}"
        print(error_detail)
        raise HTTPException(
            status_code=500,
            detail=error_detail
        )
    except Exception as e:
        print(f"Error registering asset: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
    
    
@app.put("/validator-api/provider/assets/{asset_id}")
async def update_asset(asset_id: str, request: Request):
    """Update an existing asset"""
    try:
        body = await request.json()
        async with httpx.AsyncClient(timeout=30.0) as client:
            # First get the current asset to update
            asset_resp = await client.get(
                f"{ASSET_REGISTRATION}/api/management/v3/assets/{asset_id}",
                headers=CATALOG_HEADERS
            )
            
            if asset_resp.status_code == 404:
                raise HTTPException(status_code=404, detail="Asset not found")
                
            asset_resp.raise_for_status()
            current_asset = asset_resp.json()
            
            # Update the asset with new data
            updated_asset = {**current_asset, **body}
            
            # Send the update (EDC typically uses PUT for updates)
            update_resp = await client.put(
                f"{ASSET_REGISTRATION}/api/management/v3/assets/{asset_id}",
                json=updated_asset,
                headers=CATALOG_HEADERS
            )
            update_resp.raise_for_status()
            
            return {"success": True, "message": "Asset updated successfully"}
            
    except Exception as e:
        print(f"Error updating asset: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/validator-api/provider/assets/{asset_id}")
async def delete_asset(asset_id: str):
    """Delete an asset"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            delete_resp = await client.delete(
                f"{ASSET_REGISTRATION}/api/management/v3/assets/{asset_id}",
                headers=CATALOG_HEADERS
            )
            
            if delete_resp.status_code == 404:
                raise HTTPException(status_code=404, detail="Asset not found")
                
            delete_resp.raise_for_status()
            
            return {"success": True, "message": "Asset deleted successfully"}
            
    except Exception as e:
        print(f"Error deleting asset: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    
# Add these endpoints to your main.py

@app.get("/validator-api/provider/assets")
async def get_provider_assets():
    """Get assets from the provider's own catalog (not the federated view)"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Query the provider's own assets
            assets_resp = await client.post(
                f"{ASSET_REGISTRATION}/api/management/v3/assets/request",
                json={
                    "@context": {"@vocab": "https://w3id.org/edc/v0.0.1/ns/"},
                    "@type": "QuerySpec"
                },
                headers=CATALOG_HEADERS
            )
            assets_resp.raise_for_status()
            return assets_resp.json()
    except Exception as e:
        print(f"Error fetching provider assets: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/validator-api/participants/roles/{participant_id}")
async def get_participant_roles(participant_id: str):
    """Determine if a participant is a consumer, provider, or both"""
    try:
        # This is a simplified implementation - you might need to check 
        # against your identity hub or other services to determine roles
        if "provider" in participant_id.lower():
            return {"roles": ["provider"]}
        elif "consumer" in participant_id.lower():
            return {"roles": ["consumer"]}
        else:
            # Default to consumer if we can't determine
            return {"roles": ["consumer"]}
    except Exception as e:
        print(f"Error determining roles: {str(e)}")
        return {"roles": ["consumer"]}  # Default fallback
    

# Add this to your main.py

@app.get("/validator-api/participants/filtered")
async def get_filtered_participants(role: str = None):
    """Get participants filtered by role"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            participants_url = f"{CONSUMER_FEDERATED_CATALOG}/api/identity/v1alpha/participants"
            resp = await client.get(participants_url, headers=CONTROL_PLANE_HEADERS)
            resp.raise_for_status()
            
            participants = resp.json()
            
            # Filter based on role
            if role:
                if role.lower() == 'provider':
                    filtered = [p for p in participants if 'provider' in p.get('did', '').lower() or 
                                 'provider' in p.get('participantId', '').lower() or
                                 'provider' in p.get('name', '').lower()]
                elif role.lower() == 'consumer':
                    filtered = [p for p in participants if 'consumer' in p.get('did', '').lower() or 
                                 'consumer' in p.get('participantId', '').lower() or
                                 'consumer' in p.get('name', '').lower()]
                else:
                    filtered = participants
                
                return filtered
            
            return participants
            
    except Exception as e:
        print(f"Error fetching filtered participants: {str(e)}")
        # Return default participants if API call fails
        if role and role.lower() == 'provider':
            return [{
                "participantContextId": "did:web:provider-identityhub%3A7083:provider",
                "did": "did:web:provider-identityhub%3A7083:provider",
                "name": "Default Provider"
            }]
        else:
            return [{
                "participantContextId": "did:web:consumer-identityhub%3A7083:consumer",
                "did": "did:web:consumer-identityhub%3A7083:consumer", 
                "name": "Default Consumer"
            }]
        
@app.post("/validator-api/assets/publish/{asset_id}")
async def publish_asset(asset_id: str, request: Request):
    """Publish an asset with selected policies"""
    try:
        body = await request.json()        
        asset = body.get("asset")
        print("Publishing asset with body: ", asset["properties"]["attributes"])
        policy_type = body.get("policy_type")  # "default" or "custom"
        selected_policy_id = body.get("selected_policy_id")  # For default policies
        custom_policy = body.get("custom_policy")  # For custom policies        
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            # 1. Update asset to published
            update_asset_resp = await client.put(
                f"{ASSET_REGISTRATION}/api/management/v3/assets",
                json={
                    "@context": ["https://w3id.org/edc/connector/management/v0.0.1"],
                    "@id": asset["@id"],
                    "@type": asset["@type"],
                    "properties": {
                        "description": asset["properties"]["description"],
                        "published": "1",
                        "attributes": asset["properties"]["attributes"],
                        "name": asset["properties"]["name"]
                    },
                    "dataAddress": {
                        "@type": asset["dataAddress"]["@type"],
                        "type": asset["dataAddress"]["type"],
                        "baseUrl": asset["dataAddress"]["baseUrl"],
                        "proxyPath": asset["dataAddress"]["proxyPath"],
                        "proxyQueryParams": asset["dataAddress"]["proxyQueryParams"]
                    }
                },
                headers=CATALOG_HEADERS
            )
            update_asset_resp.raise_for_status()
            
            # 2. Determine contract policy ID
            contract_policy_id = None
            
            if policy_type == "default":
                contract_policy_id = selected_policy_id
            elif policy_type == "custom" and custom_policy:
                # Create custom policy
                custom_policy_resp = await client.post(
                    f"{ASSET_REGISTRATION}/api/management/v3/policydefinitions",
                    json=custom_policy,
                    headers=CATALOG_HEADERS
                )
                custom_policy_resp.raise_for_status()
                contract_policy_id = custom_policy["@id"]
            
            if not contract_policy_id:
                raise HTTPException(status_code=400, detail="No valid policy provided")
            
            # 3. Create contract definition
            contract_definition_payload = {
                "@context": ["https://w3id.org/edc/connector/management/v0.0.1"],
                "@id": f"contract-def-{asset_id.lower().replace(' ', '-')}",
                "@type": "ContractDefinition",
                "accessPolicyId": "require-membership",  # Always use membership policy
                "contractPolicyId": contract_policy_id,
                "assetsSelector": {
                    "@type": "Criterion",
                    "operandLeft": "https://w3id.org/edc/v0.0.1/ns/id",
                    "operator": "=",
                    "operandRight": asset_id
                }
            }

            contract_definition_resp = await client.post(
                f"{ASSET_REGISTRATION}/api/management/v3/contractdefinitions",
                json=contract_definition_payload,
                headers=CATALOG_HEADERS
            )
            contract_definition_resp.raise_for_status()

            return {
                "success": True,
                "message": "Asset published successfully",
                "asset_id": asset_id,
                "contract_policy_id": contract_policy_id
            }

    except Exception as e:
        print(f"Error publishing asset: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    

@app.post("/validator-api/login")
def login(data: LoginRequest):
    """Create a user if not exists, otherwise return existing one"""
    user = users_collection.find_one({"username": data.username})
    if not user:
        new_user = {"username": data.username, "endpoints": []}
        users_collection.insert_one(new_user)
        return new_user
    return {"username": user["username"], "subscriptions": user.get("subscriptions", [])}


@app.post("/validator-api/users/{username}/endpoints")
def add_endpoint(username: str, data: EndpointRequest):
    """Add endpoint and participant DID to a user's account"""
    # Create subscription object
    subscription = {
        "endpoint": data.endpoint,
        "participant_did": data.participant_did
    }
    
    user = users_collection.find_one_and_update(
        {"username": username},
        {"$addToSet": {"subscriptions": subscription}},  # avoids duplicates
        return_document=True
    )
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"username": user["username"], "subscriptions": user.get("subscriptions", [])}


@app.get("/validator-api/users/{username}/endpoints")
def get_endpoints(username: str):
    """Get all subscriptions for a user"""
    user = users_collection.find_one({"username": username})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.get("subscriptions", [])
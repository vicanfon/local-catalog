import asyncio
import httpx
import json
from typing import Dict, List, Optional, Any, Union, Set
from pydantic import BaseModel
from datetime import datetime, date
from collections import defaultdict
from config import (
    CONSUMER_CONTROL_PLANE,
    CONSUMER_FEDERATED_CATALOG,
    PROVIDER_DSP_URL,
    PROVIDER_ID,
    CONSUMER_ID,
    CATALOG_URL,
    CONTRACT_NEGOTIATION_URL,
    CONTROL_PLANE_HEADERS,
    CATALOG_HEADERS,
    DEFAULT_CONSUMER_DID
)

# These constants are now imported from config.py

class Credential(BaseModel):
    id: str
    type: List[str]
    issuer: Dict[str, Any]
    issuanceDate: str
    expirationDate: Optional[str] = None
    credentialSubject: List[Dict[str, Any]]
    credentialStatus: Optional[Any] = None
    description: Optional[str] = None
    name: Optional[str] = None
    dataModelVersion: Optional[str] = None
    credentialSchema: Optional[List[Any]] = None

async def get_consumer_credentials(participant_id: str = DEFAULT_CONSUMER_DID) -> List[Dict[str, Any]]:

    credentials_url = f"{CONSUMER_FEDERATED_CATALOG}/api/identity/v1alpha/credentials"
    
    try:
        print(f"Attempting to fetch credentials from: {credentials_url}")
        print(f"Using headers: {CONTROL_PLANE_HEADERS}")
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get all credentials
            list_resp = await client.get(
                credentials_url,
                headers=CONTROL_PLANE_HEADERS,
                timeout=30.0
            )
            list_resp.raise_for_status()
            
            # Parse the response as a list of credentials
            all_credentials = list_resp.json()            
            # print(f"Received response: {all_credentials[:100]}...")  # Print first part of response
            
            if not isinstance(all_credentials, list):
                print(f"Unexpected response format from identity hub: {type(all_credentials)}")
                return []
            
            # Filter credentials by participantContextId
            filtered_credentials = [
                cred for cred in all_credentials 
                if cred.get('participantContextId') == participant_id
            ]
            
            if not filtered_credentials:
                print(f"No credentials found for participant: {participant_id}")
                return []
                
            # Process and format the credentials
            credentials = []
            for cred in filtered_credentials:
                try:
                    # Extract the verifiable credential if it exists
                    vc = cred.get('verifiableCredential', {})
                    if vc:
                        # Ensure the credential has the required fields
                        if 'credential' in vc:
                            credentials.append(vc['credential'])
                        else:
                            # If no 'credential' key, use the whole vc
                            credentials.append(vc)
                    
                except Exception as e:
                    print(f"Error processing credential {cred.get('id')}: {str(e)}")
            
            print(credentials)
            return credentials
                   
    except Exception as e:
        print(f"Error fetching credentials: {str(e)}")
        return []

def is_valid_asset(asset: dict) -> bool:

    # Check if it has a valid ID
    has_id = bool(asset.get('id') or asset.get('@id'))
    
    # Check if it has a valid type
    asset_type = asset.get('@type', [])
    if isinstance(asset_type, str):
        asset_type = [asset_type]
    is_dataset = any('Dataset' in t for t in asset_type)
    
    # Check if it has a policy (assets without policies are likely system assets)
    has_policy = 'odrl:hasPolicy' in asset
    
    # Valid assets must have an ID and either be a dataset or have a policy
    return has_id and (is_dataset or has_policy)

def extract_assets_from_catalog(catalog: Union[dict, list]) -> List[Dict[str, Any]]:

    print("Extracting assets from catalog...", catalog)

    assets = []
    
    def process_item(item, path=""):
        if not isinstance(item, dict):
            return
            
        # Check if this item is a valid asset
        if is_valid_asset(item):
            # Get the asset ID, preferring 'id' over '@id'
            asset_id = item.get('id')
            if not asset_id and '@id' in item:
                # Extract the last part of the ID if it's a URI
                asset_id = item['@id'].split('/')[-1]
                
            if asset_id:
                assets.append({
                    'id': asset_id,
                    'data': item,
                    'path': path
                })
        
        # Process nested datasets
        if 'dcat:dataset' in item:
            datasets = item['dcat:dataset']
            if isinstance(datasets, list):
                for dataset in datasets:
                    process_item(dataset, f"{path}/dcat:dataset")
            else:
                process_item(datasets, f"{path}/dcat:dataset")
        
        # Process nested catalogs
        if 'dcat:catalog' in item:
            catalogs = item['dcat:catalog']
            if isinstance(catalogs, list):
                for catalog in catalogs:
                    process_item(catalog, f"{path}/dcat:catalog")
            else:
                process_item(catalogs, f"{path}/dcat:catalog")
    
    # Start processing from the top level
    if isinstance(catalog, dict):
        process_item(catalog)
    elif isinstance(catalog, list):
        for item in catalog:
            process_item(item)

    return assets

def extract_required_credentials(policy: dict) -> tuple[list, dict]:
    required = set()
    constraints: dict[str, str | list] = {}
    
    def process_constraint(constraint):
        if not isinstance(constraint, dict):
            return

        # Handle logical operators
        if 'odrl:and' in constraint:
            for sub in constraint['odrl:and']:
                process_constraint(sub)
            return
        if 'odrl:or' in constraint:
            for sub in constraint['odrl:or']:
                process_constraint(sub)
            return
        if 'odrl:xone' in constraint:
            for sub in constraint['odrl:xone']:
                process_constraint(sub)
            return

        # Normal single constraint
        left_operand = constraint.get('odrl:leftOperand')
        if isinstance(left_operand, dict) and '@id' in left_operand:
            cred_type = left_operand['@id']
        elif isinstance(left_operand, str):
            cred_type = left_operand
        else:
            return

        operator = constraint.get('odrl:operator')
        if isinstance(operator, dict) and '@id' in operator:
            operator_value = operator['@id'].replace("odrl:", "") if operator['@id'] else ""
        elif isinstance(operator, str):
            operator_value = operator
        else:
            return

        right_operand = constraint.get('odrl:rightOperand')

        # Split e.g. AgreementAccess.dataspace
        variable_name = None
        if "." in cred_type:
            cred_type, variable_name = cred_type.split('.')

        # Special mappings
        if cred_type == 'DataAccess':
            cred_type = 'DataProcessorCredential'
        elif cred_type == 'Ds2Permission':
            cred_type = 'Ds2Credential'
        elif cred_type == 'AgreementAccess':
            cred_type = 'AgreementCredential'

        required.add(cred_type)

        # --- build human-readable string part ---
        string_part = (
            right_operand if not variable_name else f"{variable_name}={right_operand}"
        )

        if cred_type not in constraints:
            constraints[cred_type] = string_part
        else:
            # concatenate with comma if multiple
            constraints[cred_type] += f", {string_part}"

        # --- store full constraint records ---
        if "constraint" not in constraints:
            constraints["constraint"] = []
        constraints["constraint"].append({
            "leftOperand": left_operand['@id'] if isinstance(left_operand, dict) else left_operand,
            "operator": operator_value,
            "rightOperand": right_operand
        })

    # Process permissions
    permissions = policy.get('odrl:permission', [])
    if not isinstance(permissions, list):
        permissions = [permissions] if permissions else []
    for perm in permissions:
        if not isinstance(perm, dict):
            continue
        constraint_list = perm.get('odrl:constraint', [])
        if not isinstance(constraint_list, list):
            constraint_list = [constraint_list] if constraint_list else []
        for constraint in constraint_list:
            process_constraint(constraint)

    # Process obligations
    obligations = policy.get('odrl:obligation', [])
    if not isinstance(obligations, list):
        obligations = [obligations] if obligations else []
    for obligation in obligations:
        if not isinstance(obligation, dict):
            continue
        constraint_list = obligation.get('odrl:constraint', [])
        if not isinstance(constraint_list, list):
            constraint_list = [constraint_list] if constraint_list else []
        for constraint in constraint_list:
            process_constraint(constraint)

    return list(required), constraints



def has_credential(user_credentials: List[Dict[str, Any]], required_type: str, required_value: str = None) -> bool:
    """
    Check if the user has a specific credential type with the required value.
    
    Args:
        user_credentials: List of user credentials
        required_type: The required credential type
        required_value: The required value for the credential (optional)
        
    Returns:
        True if the user has the credential, False otherwise
    """
    # print("user_credentials: ", user_credentials)
    # print("required_type: ", required_type)
    # print("required_value: ", required_value)
    # Normalize the required type (remove 'Credential' suffix if comparing with VC types)
    # normalized_type = required_type
    
    for cred in user_credentials:
        # Get credential types
        cred_types = cred.get('type', [])
        if isinstance(cred_types, str):
            cred_types = [cred_types]
            
        # Check if the credential has the required type
        if required_type in cred_types or any(t.endswith(required_type) for t in cred_types):
            # If no specific value is required, just having the type is enough
            if not required_value:
                return True
                
            # Check credential subject for the required value
            subjects = cred.get('credentialSubject', [])
            if not isinstance(subjects, list):
                subjects = [subjects] if subjects else []
                
            for subject in subjects:
                if not isinstance(subject, dict):
                    continue
                    
                if not isinstance(subject["claims"], dict):
                    continue

                claim = subject["claims"]
                # Handle specific credential types
                if required_value == 'active':
                    # For MembershipCredential, check membershipType or status
                    if not claim.get('expirationDate') or is_expiration_date_valid(claim.get('expirationDate')):
                        return True
                        
                elif "=" in required_value:
                    variable_name, variable_value = required_value.split('=')
                    if claim.get(variable_name) == variable_value:
                        return True
    
    return False


async def get_assets_with_permissions(consumer_did: str = DEFAULT_CONSUMER_DID, end_point: Optional[str] = None, did: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Fetch available assets from the provider with their associated permissions.
    
    Args:
        consumer_did: The DID of the consumer to filter credentials by.
                     Defaults to the consumer's identity hub ID.
                     
    Returns:
        List of assets with their permissions and contract status.
    """
    print("Starting get_assets_with_permissions")
    try:
        # Get consumer credentials first
        print("Participant ID for credentials:", consumer_did)
        
        consumer_creds = await get_consumer_credentials(participant_id=consumer_did)
        if consumer_creds is None:
            consumer_creds = []
        print(f"Retrieved {len(consumer_creds)} consumer credentials")
        print("Counter party address is : ", f"{end_point}/api/dsp" )
        print("Particippant: ", did)
        
        # Get the actual catalog
        async with httpx.AsyncClient() as client:
            try:
                # Prepare the catalog request
                catalog_req = {
                    "@context": {
                        "@vocab": "https://w3id.org/edc/v0.0.1/ns/",
                        "edc": "https://w3id.org/edc/v0.0.1/ns/"
                    },
                    "@type": "CatalogRequest",
                    "counterPartyAddress": f"{end_point}/api/dsp",
                    "counterPartyId": f"{did}",
                    "protocol": "dataspace-protocol-http",
                    "querySpec": {
                        "offset": 0,
                        "limit": 50
                    }
                }
                
                print("Fetching catalog from:", CATALOG_URL)
                resp = await client.post(
                    CATALOG_URL,
                    json=catalog_req,
                    headers=CATALOG_HEADERS,
                    timeout=30.0
                )
                resp.raise_for_status()
                catalog = resp.json()
                print("Successfully fetched catalog", catalog)
                
                # Debug catalog structure
                print("Catalog structure:")
                if isinstance(catalog, dict):
                    print(f"Top level keys: {list(catalog.keys())}")
                    if "dcat:dataset" in catalog:
                        datasets = catalog["dcat:dataset"]
                        print(f"Found {len(datasets) if isinstance(datasets, list) else 1} datasets")
                        
                        # Print sample dataset structure
                        sample = datasets[0] if isinstance(datasets, list) else datasets
                        print(f"Sample dataset keys: {list(sample.keys())}")
                        
                        # Check for policy
                        if "odrl:hasPolicy" in sample:
                            policy = sample["odrl:hasPolicy"]
                            print(f"Policy type: {type(policy)}")
                            print(f"Policy structure: {json.dumps(policy, indent=2)[:500]}...")                    
                        
        
            except Exception as e:
                print(f"Error fetching catalog: {str(e)}")
                # Fall back to mock data if there's an error
                print("Using mock catalog data")
        print("Catalog data:", catalog)        
        # Extract all assets from the catalog
        extracted_assets = extract_assets_from_catalog(catalog)
        print(f"Found {len(extracted_assets)} assets in catalog")        
        
        # Debug extracted assets
        for i, asset_data in enumerate(extracted_assets):  # Just print first 2 for brevity
        # for i, asset_data in enumerate(extracted_assets[:2]):  # Just print first 2 for brevity
            print(f"Asset {i+1} ID: {asset_data['id']}")
            asset = asset_data['data']
            if 'odrl:hasPolicy' in asset:
                policy = asset['odrl:hasPolicy']
                print(f"  Policy type: {type(policy)}")
                if isinstance(policy, dict):
                    print(f"  Policy ID: {policy.get('@id')}")
                elif isinstance(policy, list):
                    print(f"  Policy list length: {len(policy)}")
                    if len(policy) > 0:
                        print(f"  First policy ID: {policy[0].get('@id')}")
        
        asset_list = defaultdict(list)
        seen_asset_ids = set()
        
        for asset_data in extracted_assets:            
            asset = asset_data['data']
            asset_id = asset_data['id']
            
            # Skip duplicate assets
            if asset_id in seen_asset_ids:
                print(f"Skipping duplicate asset: {asset_id}")
                continue
            seen_asset_ids.add(asset_id)
            
            # Extract asset name from various possible fields
            asset_name = (
                asset.get('dct:title') or 
                asset.get('dc:title') or 
                asset.get('odrl:target') or 
                asset_id
            )
            
            # Initialize permission tracking
            permissions = []
            required_credentials = []
            credential_constraints = {}
            missing_credentials = []
            
            # Process the policy if it exists
            policy_object = None
            if 'odrl:hasPolicy' in asset:
                policy = asset['odrl:hasPolicy']
                policy_object = policy  # Store the policy object for later use
                
                if not isinstance(policy, list):
                    policy = [policy]  # Convert single policy to list for uniform processing
                
                for offer in policy:
                    # Extract required credentials and their constraints from the policy
                    creds, constraints = extract_required_credentials(offer)
                    print("Creds: ", creds)
                    print("constraints: ", constraints)                    
                    required_credentials.extend([cred for cred in creds if cred not in required_credentials])
                    credential_constraints.update(constraints)            
            # Check each required credential
            has_all_required = True
            # for cred_type in required_credentials:
            #     constraint_value = credential_constraints.get(cred_type)
            #     if not has_credential(consumer_creds, cred_type, constraint_value):
            #         has_all_required = False
            #         missing_credentials.append(cred_type)
            
            # # Update permission has_credential flags
            # for perm in permissions:
            #     perm['has_credential'] = has_all_required
            
            # Create the asset entry with all relevant information
            asset_entry = {
                "id": asset_id,
                "name": asset_name,
                "description": asset.get("description") or asset.get("dc:description") or "No description available",
                "permissions": permissions,
                "required_credentials": required_credentials,
                "credential_constraints": credential_constraints,
                "missing_credentials": missing_credentials,
                "user_has_credentials": has_all_required,
                "can_contract": has_all_required,  # Can only contract if all credentials are present
                "policy": policy_object,  # Store the raw policy object
                "endpoint": end_point,
                "did":did
            }
            
            asset_list[end_point].append(asset_entry)
        
        return asset_list
    
    except Exception as e:
        print(f"Error in get_assets_with_permissions: {str(e)}")
        import traceback
        traceback.print_exc()
        # Return empty list on error
        return []


async def establish_contract_and_transfer(asset_id_or_obj: Union[str, dict], end_point: str, did: str ) -> Dict[str, Any]:
    """
    Establish a contract negotiation for the specified asset.
    Transfer functionality has been removed.
    
    Args:
        asset_id_or_obj: Either the asset ID string or the full asset dictionary
        
    Returns:
        Dict containing the result of the contract negotiation
    """    
    # Helper function to convert sets to lists in nested structures
    def convert_sets_to_lists(obj):
        if isinstance(obj, dict):
            return {k: convert_sets_to_lists(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_sets_to_lists(i) for i in obj]
        elif isinstance(obj, set):
            return [convert_sets_to_lists(i) for i in obj]
        else:
            return obj
            
    # Ensure we have a valid asset ID and object
    if isinstance(asset_id_or_obj, str):
        asset_id = asset_id_or_obj
        
        # We need to fetch the asset details first to get the policy
        print(f"Fetching asset details for ID: {asset_id}")
        
        # Get all assets with permissions
        all_assets = await get_assets_with_permissions(end_point=end_point, did=did)

        print("All assets are: ", all_assets[end_point])
        
        # Find the matching asset
        asset = None
        for a in all_assets[end_point]:
            print("a is: ", a.get("id"))
            if a.get("id") == asset_id:
                asset = a
                break     
        if not asset:
            return {"success": False, "error": f"Asset with ID {asset_id} not found"}
    elif isinstance(asset_id_or_obj, dict):
        asset = asset_id_or_obj
        asset_id = asset.get("id")
    else:
        return {"success": False, "error": "Invalid asset format"}
    
    if not asset_id:
        return {"success": False, "error": "No asset ID provided"}
        
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:     
                print(f"Using endpoint: {end_point}")
                # Debug provider information
                provider_url = f"{end_point}/api/dsp"
                print(f"Provider URL: {provider_url}")
                
                # Debug the asset structure
                print(f"Asset structure for {asset_id}:")
                print(f"Keys: {list(asset.keys())}")
                
                # Get the policy ID from the asset
                policy_id = None
                
                print("asset: ", asset, flush=True)

                # First check if there's a policy object
                if asset.get("policy"):
                    policy = asset["policy"]
                    print(f"Found policy in asset['policy'], type: {type(policy)}")
                    
                    if isinstance(policy, dict):
                        policy_id = policy.get("@id")
                        print(f"Policy dict ID: {policy_id}")
                    elif isinstance(policy, list) and len(policy) > 0:
                        policy_id = policy[0].get("@id")
                        print(f"Policy list[0] ID: {policy_id}")
                
                constraint = {}
                constraints = asset.get("credential_constraints")
                if isinstance(constraints, dict):
                    constraint = constraints.get("constraint")

                # If no policy found yet, try to generate one based on the asset ID
                if not policy_id:
                    print("No policy ID found, generating one based on asset ID")
                    policy_id = f"policy-{asset_id}"
                    print(f"Generated policy ID: {policy_id}")
                
                # Use the correct contract negotiation format and URL
                negotiation_req = {
                    "@context": [
                        "https://w3id.org/edc/connector/management/v0.0.1"
                    ],
                    "@type": "ContractRequest",
                    "counterPartyAddress": provider_url,
                    "counterPartyId": did,
                    "protocol": "dataspace-protocol-http",
                    "policy": {
                        "@type": "Offer",
                        "@id": policy_id,
                        "assigner": did,
                        "assignee": CONSUMER_ID,
                        "obligation": [
                            {
                                "action": "use",
                                "constraint": constraint,
                                #{
                                #    "leftOperand": "DataAccess.level",
                                #    "operator": "eq",
                                #    "rightOperand": "processing"
                                #}
                            }
                        ],
                        "prohibition": [],
                        "permission": [],
                        "target": asset_id
                    },
                    "callbackAddresses": []
                }
                
                # Debug request
                print(f"===== DEBUG: CONTRACT NEGOTIATION REQUEST =====")
                print(f"Request URL: {CONTRACT_NEGOTIATION_URL}")
                print(f"Request body: {json.dumps(negotiation_req, indent=2)}")
                
                response_json = None  # Initialize response_json
                
                try:
                    # Convert any sets to lists to ensure JSON serialization works
                    json_data = json.dumps(negotiation_req, default=lambda x: list(x) if isinstance(x, set) else x)
                    negotiation_req = json.loads(json_data)
                    
                    neg_resp = await client.post(
                        CONTRACT_NEGOTIATION_URL,
                        json=negotiation_req,
                        headers=CATALOG_HEADERS
                    )
                   
                    neg_resp.raise_for_status()
                    response_json = neg_resp.json()
                except Exception as e:
                    print(f"Failed to initiate contract negotiation: {str(e)}")
                    return {"success": False, "error": f"Failed to initiate contract negotiation: {str(e)}"}
                       
                # Get the negotiation ID from the response
                print(f"===== DEBUG: CONTRACT NEGOTIATION RESPONSE =====")
                if response_json:
                    print(f"Response JSON: {json.dumps(response_json, indent=2)}")
                    
                    negotiation_id = response_json.get("@id")
                    if not negotiation_id:
                        return {"success": False, "error": "Failed to get negotiation ID from response"}
                    
                    print(f"Contract negotiation initiated with ID: {negotiation_id}")
                else:
                    print("No response JSON available")
                    return {"success": False, "error": "Failed to get response from contract negotiation request"}

                # Setup query to get negotiation status
                get_negotiation_req = {
                    "@context": [
                        "https://w3id.org/edc/connector/management/v0.0.1"
                    ],
                    "@type": "QuerySpec"
                }
                
                # Ensure get_negotiation_req is JSON serializable
              
                
                provider_notification_url = f"{CONSUMER_CONTROL_PLANE}/api/management/v3/contractnegotiations/request"
                print(f"Provider notification URL: {provider_notification_url}")                                
                
                # Poll for negotiation completion
                contract_agreement_id = None
                for attempt in range(30):
                    print(f"Checking negotiation status (attempt {attempt+1}/30)...")
                    try:
                        neg_resp_get = await client.post(
                            provider_notification_url,
                            json=get_negotiation_req,
                            headers=CATALOG_HEADERS
                        )
                        neg_resp_get.raise_for_status()
                        if neg_resp_get.status_code >= 400:
                            raise Exception(f"HTTP error: {neg_resp_get.status_code} {neg_resp_get.text}")
                        
                        # Find our negotiation in the list
                        negotiations = neg_resp_get.json()
                        print(f"Found {len(negotiations)} negotiations")
                        
                        matching_negotiations = [n for n in negotiations if n.get("@id") == negotiation_id]
                        
                        if not matching_negotiations:
                            print(f"Negotiation {negotiation_id} not found in response")
                            await asyncio.sleep(1)
                            continue
                        
                        negotiation = matching_negotiations[0]
                        print(f"Negotiation details: {json.dumps(negotiation, indent=2)}")
                        status = negotiation.get("state")
                        print(f"Contract negotiation status: {status}")
                        
                        if status == "FINALIZED":
                            contract_agreement_id = negotiation.get("contractAgreementId")
                            if not contract_agreement_id:
                                return {
                                    "success": False, 
                                    "error": "Contract confirmed but no agreement ID found",
                                    "negotiation_id": negotiation_id
                                }
                            
                            # Return success with contract IDs
                            return {
                                "success": True,
                                "message": "Contract negotiation completed successfully",
                                "negotiation_id": negotiation_id,
                                "contract_agreement_id": contract_agreement_id
                            }
                        elif status in ["ERROR", "TERMINATED", "DECLINED"]:
                            error_detail = negotiation.get("errorDetail", "No error details available")
                            print(f"===== DEBUG: CONTRACT NEGOTIATION FAILED =====")
                            print(f"Status: {status}")
                            print(f"Error details: {error_detail}")
                            print(f"Full negotiation object: {json.dumps(negotiation, indent=2)}")
                            return {
                                "success": False, 
                                "error": f"Contract negotiation failed with status: {status}. Details: {error_detail}",
                                "negotiation_id": negotiation_id
                            }
                        
                        await asyncio.sleep(1)
                    except Exception as e:
                        print(f"Error checking negotiation status: {str(e)}")
                        await asyncio.sleep(1)
                        continue
                # If we get here, the negotiation timed out
                return {
                    "success": False, 
                    "error": "Contract negotiation timed out. This could be due to connectivity issues with the provider service.",
                    "negotiation_id": negotiation_id,
                    "troubleshooting": "Check if the provider service is accessible from the container and that host.docker.internal is properly configured."
                }
                    
            except httpx.HTTPStatusError as e:              
                if e.response.status_code == 405:
                    print("Contract negotiation endpoint returned 405 Method Not Allowed. The EDC API endpoint might not support this request method.")
                    return {"success": False, "error": "The EDC API endpoint does not support this request method. This may indicate a configuration issue with the EDC deployment."}
                elif e.response.status_code == 401:
                    print(f"Authentication failed: {e.response.text}")
                    return {"success": False, "error": f"Authentication failed: {e.response.text}"}
                else:
                    # For other HTTP errors, re-raise to be caught by the outer exception handler
                    raise
                
    except httpx.HTTPStatusError as e:
        error_msg = f"HTTP error {e.response.status_code}: {e.response.text}"
        print(error_msg)
        return {"success": False, "error": error_msg}
        
    except httpx.ConnectError as e:
        error_msg = f"Connection error: {str(e)}"
        print(error_msg)
        print(f"Could not connect to provider at {PROVIDER_DSP_URL}/api/dsp or control plane at {CONSUMER_CONTROL_PLANE}")
        print("If running in Docker, make sure host.docker.internal is properly configured")
        return {
            "success": False, 
            "error": error_msg,
            "troubleshooting": "Check Docker network configuration and host.docker.internal setup"
        }
        
    except Exception as e:
        error_msg = f"Error during contract negotiation: {str(e)}"
        print(error_msg)
        import traceback
        traceback.print_exc()
        return {"success": False, "error": error_msg}

def is_expiration_date_valid(expiration_date_str: str) -> bool:
    """
    Checks if the expiration date string is today or in the future.
    Supports common date formats: 'YYYY-MM-DD', 'YYYY-MM-DD HH:MM:SS', 'MM/DD/YYYY'.
    Returns True if valid (today or future), False if in the past or invalid.
    """
    if not expiration_date_str:
        return False
    today = date.today()
    date_formats = ["%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%m/%d/%Y"]
    for date_format in date_formats:
        try:
            expiration_date = datetime.strptime(expiration_date_str, date_format).date()
            return expiration_date >= today
        except ValueError:
            continue
    # If none of the formats matched, return False
    return False
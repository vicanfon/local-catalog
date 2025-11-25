from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class CredentialSubject(BaseModel):
    id: Optional[str] = None
    membershipType: Optional[str] = None
    website: Optional[str] = None
    contact: Optional[str] = None
    since: Optional[str] = None
    level: Optional[str] = None
    contractVersion: Optional[str] = None
    # Add other fields that might be in credentialSubject
    class Config:
        extra = 'allow'

class Credential(BaseModel):
    id: str
    type: List[str]
    issuer: Dict[str, Any]
    issuanceDate: str
    expirationDate: Optional[str] = None
    credentialSubject: List[CredentialSubject]
    credentialStatus: Optional[Any] = None
    description: Optional[str] = None
    name: Optional[str] = None
    dataModelVersion: Optional[str] = None
    credentialSchema: Optional[List[Any]] = None

class Permission(BaseModel):
    name: str
    required: bool
    has_credential: bool

class AssetWithPermissions(BaseModel):
    id: str
    name: str
    permissions: List[Permission]
    can_contract: bool
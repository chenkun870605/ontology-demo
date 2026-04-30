from pydantic import BaseModel
from typing import Optional


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str


class ObjectTypeCreate(BaseModel):
    id: str
    name: str
    name_cn: str
    description: Optional[str] = None
    parent_type: Optional[str] = None
    source_system: Optional[str] = None
    fields: Optional[list[dict]] = None


class ObjectTypeUpdate(BaseModel):
    name: Optional[str] = None
    name_cn: Optional[str] = None
    description: Optional[str] = None
    parent_type: Optional[str] = None
    source_system: Optional[str] = None
    fields: Optional[list[dict]] = None


class RelationTypeCreate(BaseModel):
    id: str
    name: str
    name_cn: str
    description: Optional[str] = None
    valid_paths: Optional[list[dict]] = None
    cardinality: Optional[str] = None
    metadata_fields: Optional[list[str]] = None


class RelationTypeUpdate(BaseModel):
    name: Optional[str] = None
    name_cn: Optional[str] = None
    description: Optional[str] = None
    valid_paths: Optional[list[dict]] = None
    cardinality: Optional[str] = None
    metadata_fields: Optional[list[str]] = None


class ConstraintCreate(BaseModel):
    id: str
    category: str
    severity: str
    name: str
    description: Optional[str] = None
    rule_logic: Optional[str] = None


class ConstraintUpdate(BaseModel):
    category: Optional[str] = None
    severity: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    rule_logic: Optional[str] = None


class ObjectCreate(BaseModel):
    id: Optional[str] = None
    type: str
    name: str
    domain: Optional[str] = None
    value: Optional[str] = None
    source_system: Optional[str] = None
    status: str = "active"
    extra: Optional[dict] = None


class ObjectUpdate(BaseModel):
    name: Optional[str] = None
    domain: Optional[str] = None
    value: Optional[str] = None
    source_system: Optional[str] = None
    status: Optional[str] = None
    extra: Optional[dict] = None


class RelationCreate(BaseModel):
    source_id: str
    target_id: str
    relation_type: str
    created_by: Optional[str] = None
    confidence: str = "manual"
    handshake_status: str = "draft"
    effective_version: Optional[str] = None
    rationale: Optional[str] = None
    skip_reason: Optional[str] = None


class RelationUpdate(BaseModel):
    handshake_status: Optional[str] = None
    confidence: Optional[str] = None
    effective_version: Optional[str] = None
    rationale: Optional[str] = None
    skip_reason: Optional[str] = None

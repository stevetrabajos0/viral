"""
Schemas para skill organizar-info-caotica
SOURCE: plan 1-probar-pipeline-e2e.md Task 2.2
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class Producto(BaseModel):
    """Schema de producto (coincide con catalogo-productos - REFERENCIA)
    SOURCE: plan §Fuera de Scope
    """
    nombre: str
    categoria: Optional[str] = None
    descripcion: Optional[str] = None
    precio: Optional[float] = None
    features: List[str] = Field(default_factory=list)
    target_audience: Optional[str] = None
    beneficios: List[str] = Field(default_factory=list)
    url: Optional[str] = None  # Si viene de URL


class InputData(BaseModel):
    """Input de la skill - puede ser URL o texto libre"""
    source_type: str = Field(description="Tipo de input: url, text, or mixed")
    url: Optional[str] = None
    text: Optional[str] = None
    raw_data: Optional[Dict[str, Any]] = None


class BusinessProfile(BaseModel):
    """Output estructurado - perfil de negocio/producto"""
    producto: Producto
    industria: Optional[str] = None
    nicho: Optional[str] = None
    tono: Optional[str] = None  # Ej. profesional, casual, urgente
    objetivos: List[str] = Field(default_factory=list)  # Ej. ventas, awareness
    angulo: Optional[str] = None  # Ej. before-after, tutorial, testimonio
    unique_value_prop: Optional[str] = None


class ProcessResult(BaseModel):
    """Resultado del procesamiento"""
    success: bool
    profile: Optional[BusinessProfile] = None
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class InferenceRequest(BaseModel):
    """Request para inferir campos faltantes con LLM"""
    partial_data: Dict[str, Any]
    target_fields: List[str]


class InferenceResponse(BaseModel):
    """Response de inferencia"""
    inferred_fields: Dict[str, Any]
    confidence_scores: Dict[str, float]

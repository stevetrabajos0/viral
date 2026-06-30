"""
Schemas para skill aplicar-frameworks-virales
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class Idea(BaseModel):
    """Una idea de guion generada"""
    numero: int
    framework: str  # ID del framework usado
    framework_name: str  # Nombre del framework
    hook: str  # Texto del hook
    hold: Optional[str] = None  # Desarrollo (si se expandió)
    payoff: Optional[str] = None  # Cierre (si se expandió)
    producto: Optional[str] = None  # Nombre del producto
    categoria: Optional[str] = None  # Categoría del producto
    angulo: Optional[str] = None  # Ángulo aplicado

    @property
    def has_complete_structure(self) -> bool:
        """Tiene estructura HOOK-HOLD-PAYOFF completa"""
        return bool(self.hook and self.hold and self.payoff)


class GenerateIdeasRequest(BaseModel):
    """Request para generar ideas"""
    producto: Dict[str, Any]
    request: str  # Request del usuario
    ejemplos_virales: List[Any] = Field(default_factory=list)
    count: int = Field(default=5, ge=3, le=5)


class GenerateIdeasResponse(BaseModel):
    """Response de generación de ideas"""
    ideas: List[Idea]
    producto: str
    timestamp: Optional[str] = None


class RefineIdeaRequest(BaseModel):
    """Request para refinar una idea"""
    idea: Idea
    feedback: str


class ExpandScriptRequest(BaseModel):
    """Request para expandir a guion completo"""
    idea: Idea
    ejemplos_virales: List[Any] = Field(default_factory=list)


class FrameworkInfo(BaseModel):
    """Información de un framework"""
    id: str
    name: str
    description: str
    pattern: str
    example: str
    category: str
    nichos: List[str]

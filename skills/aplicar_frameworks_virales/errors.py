"""
Errores tipados para skill aplicar-frameworks-virales
"""

from typing import Optional, Dict, Any


class Error(Exception):
    """Base error con código y mensaje estructurado"""
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None

    def __init__(self, code: str, message: str, details: Optional[Dict[str, Any]] = None):
        self.code = code
        self.message = message
        self.details = details or {}
        super().__init__(f"[{code}] {message}")

    def to_dict(self) -> Dict[str, Any]:
        """Convierte el error a dict para API responses"""
        return {
            "error": self.code,
            "message": self.message,
            "details": self.details
        }


class FrameworkApplicationError(Error):
    """Error al aplicar framework"""
    code = "FRAMEWORK_APPLICATION_ERROR"

    def __init__(self, reason: str, message: str = "Failed to apply framework", details: Optional[Dict[str, Any]] = None):
        full_details = details or {}
        full_details["reason"] = reason
        super().__init__(self.code, message, full_details)


class UnknownFrameworkError(Error):
    """Framework desconocido"""
    code = "UNKNOWN_FRAMEWORK"

    def __init__(self, framework_id: str, message: str = "Unknown framework"):
        details = {"framework_id": framework_id}
        super().__init__(self.code, message, details)


class GenerationError(Error):
    """Error al generar ideas"""
    code = "GENERATION_ERROR"

    def __init__(self, message: str = "Failed to generate ideas", details: Optional[Dict[str, Any]] = None):
        super().__init__(self.code, message, details)


class RefinementError(Error):
    """Error al refinar idea"""
    code = "REFINEMENT_ERROR"

    def __init__(self, message: str = "Failed to refine idea", details: Optional[Dict[str, Any]] = None):
        super().__init__(self.code, message, details)


class ExpansionError(Error):
    """Error al expandir a guion completo"""
    code = "EXPANSION_ERROR"

    def __init__(self, message: str = "Failed to expand to full script", details: Optional[Dict[str, Any]] = None):
        super().__init__(self.code, message, details)

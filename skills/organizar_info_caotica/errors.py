"""
Errores tipados para skill organizar-info-caotica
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


class ProcessingError(Error):
    """Error al procesar input"""
    code = "PROCESSING_ERROR"

    def __init__(self, reason: str, message: str = "Failed to process input", details: Optional[Dict[str, Any]] = None):
        full_details = details or {}
        full_details["reason"] = reason
        super().__init__(self.code, message, full_details)


class ValidationError(Error):
    """Error de validación de datos"""
    code = "VALIDATION_ERROR"

    def __init__(self, field: str, message: str, details: Optional[Dict[str, Any]] = None):
        full_details = details or {}
        full_details["field"] = field
        super().__init__(self.code, message, full_details)


class InferenceError(Error):
    """Error al inferir campos con LLM"""
    code = "INFERENCE_ERROR"

    def __init__(self, message: str = "LLM inference failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(self.code, message, details)


class CoherenceError(Error):
    """Error de coherencia en el perfil"""
    code = "COHERENCE_ERROR"

    def __init__(self, message: str = "Profile contains contradictions", warnings: Optional[list] = None):
        details = {"warnings": warnings} if warnings else None
        super().__init__(self.code, message, details)

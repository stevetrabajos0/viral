"""
Errores tipados del orquestador
SOURCE: plan 1-probar-pipeline-e2e.md Task 4.4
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


class SessionNotFoundError(Error):
    """Sesión no encontrada o expirada"""
    code = "SESSION_NOT_FOUND"

    def __init__(self, session_id: str, message: str = "Session not found or expired"):
        details = {"session_id": session_id}
        super().__init__(self.code, message, details)


class InvalidStateError(Error):
    """Estado de sesión inválido"""
    code = "INVALID_STATE"

    def __init__(self, message: str = "Invalid session state", details: Optional[Dict[str, Any]] = None):
        super().__init__(self.code, message, details)


class MaxVariantsError(Error):
    """Se excedió el máximo de variantes permitidas"""
    code = "MAX_VARIANTS"

    def __init__(self, max_count: int = 3, message: str = "Exceeded maximum variants"):
        details = {"max_variants": max_count}
        super().__init__(self.code, message, details)


class DetectionError(Error):
    """Error al detectar intención"""
    code = "DETECTION_ERROR"

    def __init__(self, message: str = "Failed to detect intent", details: Optional[Dict[str, Any]] = None):
        super().__init__(self.code, message, details)


class RouterError(Error):
    """Error al routear a skill"""
    code = "ROUTER_ERROR"

    def __init__(self, reason: str, message: str = "Failed to route to skill", details: Optional[Dict[str, Any]] = None):
        full_details = details or {}
        full_details["reason"] = reason
        super().__init__(self.code, message, full_details)


class SkillExecutionError(Error):
    """Error al ejecutar una skill"""
    code = "SKILL_EXECUTION_ERROR"

    def __init__(self, skill: str, message: str = "Skill execution failed", details: Optional[Dict[str, Any]] = None):
        full_details = details or {}
        full_details["skill"] = skill
        super().__init__(self.code, message, full_details)

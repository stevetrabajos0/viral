"""
Errores tipados para base-ejemplos-virales
SOURCE: plan 1-probar-pipeline-e2e.md Task 1.5
"""

from typing import Optional, Dict, Any


class Error(Exception):
    """Base error con código y mensaje estructurado
    SOURCE: code-patterns.md §4 (Errores Tipados)
    """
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


class VideoNotFoundError(Error):
    """Video no encontrado en base"""
    code = "VIDEO_NOT_FOUND"

    def __init__(self, message: str = "Video not found", video_id: Optional[str] = None):
        details = {"video_id": video_id} if video_id else None
        super().__init__(self.code, message, details)


class AnalysisFailedError(Error):
    """El análisis del video falló"""
    code = "ANALYSIS_FAILED"

    def __init__(self, reason: str, message: str = "Video analysis failed", details: Optional[Dict[str, Any]] = None):
        full_details = details or {}
        full_details["reason"] = reason
        super().__init__(self.code, message, full_details)


class QualityFilterError(Error):
    """Video no pasó los filtros de calidad"""
    code = "QUALITY_FILTER_FAILED"

    def __init__(self, message: str = "Video does not meet quality thresholds", metrics: Optional[Dict[str, Any]] = None):
        details = {"metrics": metrics} if metrics else None
        super().__init__(self.code, message, details)


class EmbeddingError(Error):
    """Error al crear o procesar embedding"""
    code = "EMBEDDING_FAILED"

    def __init__(self, reason: str, message: str = "Embedding operation failed", details: Optional[Dict[str, Any]] = None):
        full_details = details or {}
        full_details["reason"] = reason
        super().__init__(self.code, message, full_details)


class DatabaseError(Error):
    """Error de base de datos"""
    code = "DATABASE_ERROR"

    def __init__(self, message: str = "Database operation failed", query: Optional[str] = None):
        details = {"query": query} if query else None
        super().__init__(self.code, message, details)


class ValidationError(Error):
    """Error de validación de datos"""
    code = "VALIDATION_ERROR"

    def __init__(self, field: str, message: str, details: Optional[Dict[str, Any]] = None):
        full_details = details or {}
        full_details["field"] = field
        super().__init__(self.code, message, full_details)


class ConfigurationError(Error):
    """Error de configuración (falta variable de entorno, etc.)"""
    code = "CONFIGURATION_ERROR"

    def __init__(self, config_key: str, message: str = "Configuration error"):
        details = {"config_key": config_key}
        super().__init__(self.code, message, details)


# Función helper para convertir errores genéricos a nuestros tipos
def wrap_error(error: Exception, context: Optional[str] = None) -> Error:
    """
    Convierte errores genéricos a errores tipados del dominio

    Args:
        error: Excepción original
        context: Contexto donde ocurrió el error

    Returns:
        Error tipado del dominio
    """
    context_msg = f" (in {context})" if context else ""

    if isinstance(error, Error):
        return error

    # Mapeo de errores comunes
    error_type = type(error).__name__

    if "not found" in str(error).lower():
        return VideoNotFoundError(f"Resource not found{context_msg}: {error}")

    if "validation" in error_type.lower() or "value" in error_type.lower():
        return ValidationError("unknown", f"Validation failed{context_msg}: {error}")

    if "database" in error_type.lower() or "psycopg" in error_type.lower():
        return DatabaseError(f"Database error{context_msg}: {error}")

    if "connection" in error_type.lower():
        return ConfigurationError("connection", f"Connection error{context_msg}: {error}")

    # Default
    return AnalysisFailedError(
        reason=error_type,
        message=f"Unexpected error{context_msg}: {error}"
    )

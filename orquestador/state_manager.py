"""
State manager del orquestador (PostgreSQL como state store)
SOURCE: plan 1-probar-pipeline-e2e.md Task 4.3
Fork #2 resuelto: PostgreSQL como state store
"""

import os
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from uuid import uuid4
import json

import psycopg2
from psycopg2.extras import RealDictCursor
from pydantic import BaseModel, Field

from .errors import SessionNotFoundError, InvalidStateError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Config
SESSION_TTL = int(os.getenv("SESSION_TTL", "3600"))  # 1 hora default
MAX_VARIANTS = int(os.getenv("MAX_VARIANTS", "3"))  # Max 3 variantes por sesión


def get_db_connection():
    """Obtener conexión a PostgreSQL desde env var"""
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError("DATABASE_URL environment variable not set")
    return psycopg2.connect(db_url)


class SessionState(BaseModel):
    """Estado de una sesión de conversación"""
    session_id: str
    producto_seleccionado: Optional[str] = None
    objetivo: Optional[str] = None
    tono: Optional[str] = None
    angulo: Optional[str] = None
    variante_count: int = 0
    metadata: Dict[str, Any] = Field(default_factory=dict)
    last_generated_ideas: Optional[list] = None

    # Timestamps
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None

    def to_json(self) -> str:
        """Serializa a JSON para almacenar en DB"""
        return self.model_dump_json(exclude={"created_at", "updated_at", "expires_at"})

    @classmethod
    def from_json(cls, json_str: str, session_id: str) -> "SessionState":
        """Deserializa desde JSON"""
        data = json.loads(json_str)
        data["session_id"] = session_id
        return cls(**data)


def create_session(session_id: Optional[str] = None, db_conn=None) -> SessionState:
    """
    Crea una nueva sesión en la DB

    Args:
        session_id: ID de sesión (si no se provee, genera UUID)
        db_conn: Conexión a DB (opcional)

    Returns:
        SessionState creada
    """
    if session_id is None:
        session_id = str(uuid4())

    now = datetime.now()
    expires_at = now + timedelta(seconds=SESSION_TTL)

    state = SessionState(
        session_id=session_id,
        created_at=now,
        updated_at=now,
        expires_at=expires_at
    )

    if db_conn is None:
        db_conn = get_db_connection()
        should_close = True
    else:
        should_close = False

    try:
        cursor = db_conn.cursor()

        insert_query = """
            INSERT INTO orquestador_sessions (session_id, state, created_at, updated_at, expires_at)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING created_at, updated_at, expires_at
        """

        cursor.execute(insert_query, (
            session_id,
            state.to_json(),
            now,
            now,
            expires_at
        ))

        result = cursor.fetchone()
        db_conn.commit()

        state.created_at = result[0]
        state.updated_at = result[1]
        state.expires_at = result[2]

        logger.info(f"Created session: {session_id}")

    finally:
        if should_close:
            db_conn.close()

    return state


def update_session(session_id: str, updates: Dict[str, Any], db_conn=None) -> SessionState:
    """
    Actualiza una sesión

    Args:
        session_id: ID de sesión
        updates: Dict con campos a actualizar
        db_conn: Conexión a DB (opcional)

    Returns:
        SessionState actualizada

    Raises:
        SessionNotFoundError: Si la sesión no existe
    """
    # Primero obtener estado actual
    current_state = get_session(session_id, db_conn)

    # Aplicar updates
    for key, value in updates.items():
        if hasattr(current_state, key):
            setattr(current_state, key, value)
        else:
            current_state.metadata[key] = value

    # Actualizar timestamps
    current_state.updated_at = datetime.now()
    current_state.expires_at = datetime.now() + timedelta(seconds=SESSION_TTL)

    if db_conn is None:
        db_conn = get_db_connection()
        should_close = True
    else:
        should_close = False

    try:
        cursor = db_conn.cursor()

        update_query = """
            UPDATE orquestador_sessions
            SET state = %s, updated_at = %s, expires_at = %s
            WHERE session_id = %s
            RETURNING updated_at, expires_at
        """

        cursor.execute(update_query, (
            current_state.to_json(),
            current_state.updated_at,
            current_state.expires_at,
            session_id
        ))

        if cursor.rowcount == 0:
            raise SessionNotFoundError(session_id)

        result = cursor.fetchone()
        db_conn.commit()

        current_state.updated_at = result[0]
        current_state.expires_at = result[1]

        logger.info(f"Updated session: {session_id}")

    finally:
        if should_close:
            db_conn.close()

    return current_state


def get_session(session_id: str, db_conn=None) -> SessionState:
    """
    Recupera una sesión

    Args:
        session_id: ID de sesión
        db_conn: Conexión a DB (opcional)

    Returns:
        SessionState

    Raises:
        SessionNotFoundError: Si la sesión no existe o expiró
    """
    if db_conn is None:
        db_conn = get_db_connection()
        should_close = True
    else:
        should_close = False

    try:
        cursor = db_conn.cursor(cursor_factory=RealDictCursor)

        query = """
            SELECT state, created_at, updated_at, expires_at
            FROM orquestador_sessions
            WHERE session_id = %s AND expires_at > NOW()
        """

        cursor.execute(query, (session_id,))
        row = cursor.fetchone()

        if not row:
            raise SessionNotFoundError(session_id)

        # Deserializar estado
        state = SessionState.from_json(row["state"], session_id)
        state.created_at = row["created_at"]
        state.updated_at = row["updated_at"]
        state.expires_at = row["expires_at"]

        logger.info(f"Retrieved session: {session_id}")

        return state

    finally:
        if should_close:
            db_conn.close()


def cleanup_expired_sessions(db_conn=None) -> int:
    """
    Cleanup de sesiones expiradas

    Args:
        db_conn: Conexión a DB (opcional)

    Returns:
        Cantidad de sesiones eliminadas
    """
    if db_conn is None:
        db_conn = get_db_connection()
        should_close = True
    else:
        should_close = False

    try:
        cursor = db_conn.cursor()

        delete_query = """
            DELETE FROM orquestador_sessions
            WHERE expires_at <= NOW()
        """

        cursor.execute(delete_query)
        deleted_count = cursor.rowcount
        db_conn.commit()

        logger.info(f"Cleaned up {deleted_count} expired sessions")

        return deleted_count

    finally:
        if should_close:
            db_conn.close()


def validate_variant_count(state: SessionState) -> bool:
    """
    Valida que no se exceda el máximo de variantes

    Args:
        state: Estado de sesión

    Returns:
        True si está OK

    Raises:
        InvalidStateError: Si se excedió el máximo
    """
    if state.variante_count >= MAX_VARIANTS:
        raise InvalidStateError(
            f"Exceeded maximum variants ({MAX_VARIANTS}). Create a new session."
        )

    return True


def extend_session(session_id: str, db_conn=None) -> SessionState:
    """
    Extiende el TTL de una sesión

    Args:
        session_id: ID de sesión
        db_conn: Conexión a DB (opcional)

    Returns:
        SessionState con TTL extendido
    """
    state = get_session(session_id, db_conn)

    updates = {
        "expires_at": datetime.now() + timedelta(seconds=SESSION_TTL)
    }

    return update_session(session_id, updates, db_conn)


def delete_session(session_id: str, db_conn=None) -> None:
    """
    Elimina una sesión

    Args:
        session_id: ID de sesión
        db_conn: Conexión a DB (opcional)
    """
    if db_conn is None:
        db_conn = get_db_connection()
        should_close = True
    else:
        should_close = False

    try:
        cursor = db_conn.cursor()

        delete_query = "DELETE FROM orquestador_sessions WHERE session_id = %s"
        cursor.execute(delete_query, (session_id,))
        db_conn.commit()

        logger.info(f"Deleted session: {session_id}")

    finally:
        if should_close:
            db_conn.close()

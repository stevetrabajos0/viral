"""
Los 24 frameworks de hooks virales codificados
SOURCE: plan 1-probar-pipeline-e2e.md Task 3.1
Mirar shard skill-aplicar-frameworks-virales para documentación completa
"""

from typing import Dict, List

# Los 24 frameworks de hooks virales
# SOURCE: Documentado en shard skill-aplicar-frameworks-virales
# ADR-11: ESTRUCTURAS universales + PRINCIPIOS específicos del nicho

FRAMEWORKS: Dict[str, Dict] = {
    "curiosity_gap": {
        "name": "Curiosity Gap",
        "description": "Creá una brecha entre lo que el usuario sabe y lo que quiere saber",
        "pattern": "Wait for it... / You won't believe... / Until the end...",
        "example": "Esperá hasta el final para ver el truco que nadie te está contando",
        "category": "psychological",
        "nichos": ["general", "ecommerce-retail", "fitness", "food"]
    },

    "pattern_interrupt": {
        "name": "Pattern Interrupt",
        "description": "Rompé el patrón esperado para captar atención",
        "pattern": "Pero entonces... / Sin embargo... / Resulta que...",
        "example": "Pensé que era producto chino, pero resulta que...",
        "category": "psychological",
        "nichos": ["general", "ecommerce-retail"]
    },

    "counterintuitive": {
        "name": "Counterintuitive",
        "description": "Decí algo que va contra la creencia común",
        "pattern": "Todo el mundo dice X, pero en realidad...",
        "example": "Todo el mundo dice que hay que hacer cardio, pero...",
        "category": "psychological",
        "nichos": ["fitness", "ecommerce-retail"]
    },

    "vulnerability_to_victory": {
        "name": "Vulnerability to Victory",
        "description": "Mostrá vulnerabilidad antes de mostrar el resultado",
        "pattern": "Yo solía... / Estaba en tus zapatos... / Hasta que descubrí...",
        "example": "Yo solía tener pies agrietados hasta que descubrí este crema",
        "category": "emotional",
        "nichos": ["general", "beauty", "fitness"]
    },

    "personal_result": {
        "name": "Personal Result",
        "description": "Mostrá un resultado personal (antes/después)",
        "pattern": "Mirá lo que logré en X días... / Este fue mi resultado...",
        "example": "Mirá cómo se ve mi piel después de 7 días",
        "category": "social_proof",
        "nichos": ["general", "beauty", "fitness"]
    },

    "my_system_claim": {
        "name": "My System Claim",
        "description": "Presentá tu método/systema único",
        "pattern": "Este es mi sistema de 3 pasos... / Mi método secreto...",
        "example": "Este es mi sistema de 3 pasos para vender más",
        "category": "authority",
        "nichos": ["ecommerce-retail", "general"]
    },

    "controversial_opinion": {
        "name": "Controversial Opinion",
        "description": "Tomá una postura controversial",
        "pattern": "Va a sonar raro, pero... / Nadie lo dice, pero...",
        "example": "Va a sonar raro, pero no deberías hacer cardio",
        "category": "psychological",
        "nichos": ["fitness", "food"]
    },

    "before_after": {
        "name": "Before/After",
        "description": "Mostrá el antes y después dramático",
        "pattern": "Así era antes / Así es ahora...",
        "example": "Así lucía mi kitchen antes, y así quedó después",
        "category": "visual",
        "nichos": ["general", "beauty", "fitness", "food"]
    },

    "specific_number": {
        "name": "Specific Number",
        "description": "Usá números específicos (no vagos)",
        "pattern": "7 días / 3 trucos / 47% más...",
        "example": "Aumenté mis ventas 47% con este truco",
        "category": "credibility",
        "nichos": ["general", "ecommerce-retail"]
    },

    "story_opening": {
        "name": "Story Opening",
        "description": "Empezá con una historia personal",
        "pattern": "El otro día... / Me pasó algo loco...",
        "example": "El otro día estaba en el super y encontré algo increíble",
        "category": "narrative",
        "nichos": ["general"]
    },

    "question_hook": {
        "name": "Question Hook",
        "description": "Empezá con una pregunta que invita a reflexionar",
        "pattern": "¿Alguna vez te preguntaste...? / ¿Sabías que...?",
        "example": "¿Alguna vez te preguntaste por qué tu crema no funciona?",
        "category": "engagement",
        "nichos": ["general"]
    },

    "myth_busting": {
        "name": "Myth Busting",
        "description": "Desmitificá una creencia común",
        "pattern": "El mito de... / Todos creen que...",
        "example": "El mito de que hay que gastar mucho en skincare",
        "category": "educational",
        "nichos": ["beauty", "fitness", "ecommerce-retail"]
    },

    "urgency_scarcity": {
        "name": "Urgency/Scarcity",
        "description": "Creá urgencia o escasez",
        "pattern": "Solo por hoy... / Últimas 5 unidades...",
        "example": "Solo quedan 5 unidades a este precio",
        "category": "persuasion",
        "nichos": ["ecommerce-retail"]
    },

    "social_proof": {
        "name": "Social Proof",
        "description": "Mostrá que otros lo usan/validan",
        "pattern": "X personas ya... / Todos están comprando...",
        "example": "Ya son 10.000 las personas que probaron este producto",
        "category": "social_proof",
        "nichos": ["general", "ecommerce-retail"]
    },

    "unexpected_twist": {
        "name": "Unexpected Twist",
        "description": "Agregá un twist inesperado",
        "pattern": "Y lo más loco es que... / Resulta que...",
        "example": "Y lo más loco es que era mucho más barato",
        "category": "narrative",
        "nichos": ["general"]
    },

    "authority_borrowing": {
        "name": "Authority Borrowing",
        "description": "Citá expertos o estudios",
        "pattern": "Según un estudio... / Los expertos dicen...",
        "example": "Según un estudio de Harvard, el 80% de las personas...",
        "category": "authority",
        "nichos": ["general"]
    },

    "relatable_struggle": {
        "name": "Relatable Struggle",
        "description": "Mostrá un problema que todos tienen",
        "pattern": "¿Te pasa que...? / A todos nos pasó...",
        "example": "¿Te pasa que tus cremas nunca penetran?",
        "category": "emotional",
        "nichos": ["general"]
    },

    "transformation_reveal": {
        "name": "Transformation Reveal",
        "description": "Revelá una transformación gradual",
        "pattern": "Día 1 / Día 7 / Día 30...",
        "example": "Mirá mi transformación en 30 días usando solo esto",
        "category": "visual",
        "nichos": ["fitness", "beauty"]
    },

    "how_to_secret": {
        "name": "How-To Secret",
        "description": "Enseñá algo que 'nadie sabe'",
        "pattern": "El truco que nadie te cuenta... / Lo que no te dicen...",
        "example": "El truco que los dentistas no te cuentan",
        "category": "educational",
        "nichos": ["general"]
    },

    "comparison": {
        "name": "Comparison",
        "description": "Compará dos opciones/productos",
        "pattern": "Esto vs eso... / La diferencia es...",
        "example": "La diferencia entre esta crema y las otras",
        "category": "educational",
        "nichos": ["general", "ecommerce-retail"]
    },

    "emotional_trigger": {
        "name": "Emotional Trigger",
        "description": "Activá una emoción específica",
        "pattern": "Me rompió el corazón... / Nunca sentí...",
        "example": "Nunca sentí tanta confianza en mi piel",
        "category": "emotional",
        "nichos": ["general"]
    },

    "trend_jack": {
        "name": "Trend Jack",
        "description": "Usá una tendencia/trending topic",
        "pattern": "Como todo el mundo está hablando de... / Aprovechando que...",
        "example": "Aprovechando que todos buscan regalos...",
        "category": "timely",
        "nichos": ["general"]
    },

    "challenger": {
        "name": "Challenger",
        "description": "Lanzá un challenge al usuario",
        "pattern": "Te desafío a... / Probá esto por 7 días...",
        "example": "Te desafío a probar esto 7 días y verás",
        "category": "engagement",
        "nichos": ["fitness", "general"]
    },

    "behind_scenes": {
        "name": "Behind the Scenes",
        "description": "Mostrá lo que nadie ve",
        "pattern": "Lo que nadie ve... / Detrás de cámaras...",
        "example": "Lo que nadie ve de cómo fabricamos este producto",
        "category": "authenticity",
        "nichos": ["general", "ecommerce-retail"]
    }
}


def get_framework(framework_id: str) -> Optional[Dict]:
    """Obtiene un framework por ID"""
    return FRAMEWORKS.get(framework_id)


def get_frameworks_by_nicho(nicho: str) -> List[str]:
    """Obtiene framework IDs relevantes para un nicho"""
    return [
        fw_id for fw_id, fw_data in FRAMEWORKS.items()
        if nicho in fw_data.get("nichos", [])
    ]


def get_frameworks_by_category(category: str) -> List[str]:
    """Obtiene framework IDs por categoría"""
    return [
        fw_id for fw_id, fw_data in FRAMEWORKS.items()
        if fw_data.get("category") == category
    ]


def all_framework_ids() -> List[str]:
    """Retorna todos los IDs de frameworks"""
    return list(FRAMEWORKS.keys())


def framework_count() -> int:
    """Cantidad total de frameworks"""
    return len(FRAMEWORKS)

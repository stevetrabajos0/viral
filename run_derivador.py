"""
Ejecutar el derivador de principios del nicho dental
Lee los videos acumulados → deriva principios → los guarda en DB
"""

import os
from dotenv import load_dotenv

load_dotenv()

print("🧠 DERIVADOR DE PRINCIPIOS DEL NICHO DENTAL")
print("=" * 60)
print("Leyendo videos acumulados y derivando patrones...\n")

from pieces.base_ejemplos_virales.derivador import run_derivador

principios = run_derivador(nicho="dentistas")

print("\n" + "=" * 60)
print(f"✅ {len(principios)} PRINCIPIOS DERIVADOS DEL NICHO DENTAL")
print("=" * 60)

for i, p in enumerate(principios, 1):
    print(f"\n{i}. {p.get('principio', '?')} (strength: {p.get('strength_score', 0)}, "
          f"aparece en {p.get('aparece_en', 0)} videos)")
    print(f"   {p.get('descripcion', '')}")

print("\n" + "=" * 60)
print("💡 Estos principios están guardados en la tabla principios_nicho")
print("   Para verlos:")
print("   docker exec viral-postgres psql -U postgres -d viral \\")
print("     -c 'SELECT principio, strength_score, video_count FROM principios_nicho ORDER BY strength_score DESC;'")

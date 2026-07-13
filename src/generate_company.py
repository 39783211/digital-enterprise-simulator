"""
Punto de entrada sugerido para regenerar todo el simulador.
"""
import subprocess
from pathlib import Path

scripts = [
    "generate_identity.py",
    "generate_documents.py",
    "generate_crm.py",
    "generate_eval_questions.py",
]

for script in scripts:
    subprocess.run(["python", str(Path(__file__).parent / script)], check=True)

print("Digital Enterprise Simulator generado correctamente.")

"""Hook PostToolUse: registra cada uso de un subagente en docs/agentes/registro-uso.md.

Claude Code lo ejecuta automáticamente después de que termina un subagente
(herramienta Task/Agent). Así queda evidencia de: agente, tarea, prompt y resultado.
Nunca debe romper la sesión: ante cualquier error, sale en silencio.
"""
import json
import os
import sys
from datetime import datetime

MAX = 1500  # caracteres máximos guardados de prompt y resultado (ahorra espacio)


def texto_resultado(resp):
    """Extrae el texto del resultado del subagente, sea cual sea su forma."""
    if resp is None:
        return ""
    if isinstance(resp, str):
        return resp
    if isinstance(resp, dict):
        if "content" in resp:
            return texto_resultado(resp["content"])
        if "text" in resp:
            return str(resp["text"])
        return json.dumps(resp, ensure_ascii=False)
    if isinstance(resp, list):
        return "\n".join(texto_resultado(x) for x in resp)
    return str(resp)


def recortar(t):
    t = (t or "").strip()
    return t if len(t) <= MAX else t[:MAX] + "\n[... recortado ...]"


def main():
    datos = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    entrada = datos.get("tool_input") or {}
    agente = entrada.get("subagent_type") or "general"
    tarea = entrada.get("description") or ""
    prompt = entrada.get("prompt") or ""
    resultado = texto_resultado(datos.get("tool_response"))

    raiz = os.environ.get("CLAUDE_PROJECT_DIR") or datos.get("cwd") or os.getcwd()
    ruta = os.path.join(raiz, "docs", "agentes", "registro-uso.md")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)

    nuevo = not os.path.exists(ruta)
    n = 1
    if not nuevo:
        with open(ruta, encoding="utf-8") as f:
            n = f.read().count("\n## USO-") + 1

    ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
    bloque = (
        f"\n## USO-{n:03d} | {ahora} | {agente}\n\n"
        f"- Tarea: {tarea}\n"
        f"- Sesión: {datos.get('session_id', '')}\n\n"
        f"Prompt suministrado:\n\n```text\n{recortar(prompt)}\n```\n\n"
        f"Resultado devuelto:\n\n```text\n{recortar(resultado)}\n```\n"
    )
    with open(ruta, "a", encoding="utf-8") as f:
        if nuevo:
            f.write(
                "# Registro automático de uso de agentes\n\n"
                "Generado por `.claude/hooks/registrar_agente.py` cada vez que se usa un subagente.\n"
                "Las evidencias formales con la validación del estudiante están en `evidencias/`.\n"
            )
        f.write(bloque)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)

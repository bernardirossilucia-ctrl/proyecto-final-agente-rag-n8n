import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MANUAL_PATH = BASE_DIR / "datos_prueba" / "manual_operativo_sla.md"
CASOS_PATH = BASE_DIR / "datos_prueba" / "casos_prueba_rag.json"
WORKFLOW_PATH = BASE_DIR / "workflow-agente-rag.json"
README_PATH = BASE_DIR / "README.md"


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start += chunk_size - overlap
    return chunks


def retrieve_top_k(query: str, chunks: list[str], k: int = 3) -> list[str]:
    terms = set(re.findall(r"\w+", query.lower()))
    scored = []
    for ch in chunks:
        ch_terms = set(re.findall(r"\w+", ch.lower()))
        score = len(terms & ch_terms)
        scored.append((score, ch))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:k]]


def simulate_agent(caso: dict, chunks: list[str]) -> dict:
    wh = caso["entrada_webhook"]
    sh = caso["entrada_sheets_cliente"]

    # Control de Error #1: Validación de payload (nodo IF)
    if not wh.get("wa_id") or not wh.get("mensaje"):
        return {
            "valido": False,
            "accion": "FALLBACK_INVALIDO",
            "usa_rag": False,
            "escala_humano": False,
            "actualiza_sheets": False,
        }

    # Recuperación RAG (simula Supabase pgvector topK)
    context_chunks = retrieve_top_k(wh["mensaje"], chunks, k=3)
    msg_lower = wh["mensaje"].lower()

    if any(w in msg_lower for w in ["urgente", "error 502", "error 5", "caída", "no entran los pedidos"]):
        accion = "DERIVAR_HUMANO"
        escala = True
    elif any(w in msg_lower for w in ["presupuesto", "cuánto", "agregar integración", "erp"]):
        accion = "CREAR_TICKET"
        escala = False
    else:
        accion = "RESPONDER_FAQ"
        escala = False

    return {
        "valido": True,
        "session_id": wh["wa_id"],
        "empresa": sh["empresa"],
        "plan_activo": sh["plan_activo"],
        "chunks_recuperados": len(context_chunks),
        "accion": accion,
        "usa_rag": len(context_chunks) > 0,
        "escala_humano": escala,
        "actualiza_sheets": True,
    }


def main() -> None:
    # 1. Verificar integridad del workflow (0 secretos expuestos)
    wf_raw = WORKFLOW_PATH.read_text(encoding="utf-8")
    wf = json.loads(wf_raw)
    assert len(wf["nodes"]) >= 16, "Faltan nodos en el workflow"
    for secret_pattern in ["sk-", "AIza", "ghp_", "xoxb-"]:
        assert secret_pattern not in wf_raw, f"Posible secreto expuesto: {secret_pattern}"

    # 2. Chunking del manual RAG
    manual = MANUAL_PATH.read_text(encoding="utf-8")
    chunks = chunk_text(manual, chunk_size=800, overlap=120)
    print(f"[OK] Workflow validado ({len(wf['nodes'])} nodos, 0 secretos). Manual chunked en {len(chunks)} fragmentos.")

    # 3. Ejecutar los 3 casos de prueba
    casos = json.loads(CASOS_PATH.read_text(encoding="utf-8"))
    for caso in casos:
        res = simulate_agent(caso, chunks)
        esp = caso["esperado"]
        assert res["valido"] == esp["valido"], f"Fallo valido en {caso['id_caso']}"
        assert res["accion"] == esp["accion"], f"Fallo accion en {caso['id_caso']}: {res['accion']} != {esp['accion']}"
        assert res["usa_rag"] == esp["usa_rag"], f"Fallo usa_rag en {caso['id_caso']}"
        assert res["escala_humano"] == esp["escala_humano"], f"Fallo escala_humano en {caso['id_caso']}"
        print(f"[PASS] {caso['id_caso']} -> session_id={res['session_id']} | accion={res['accion']} | rag_chunks={res['chunks_recuperados']} | escala={res['escala_humano']}")

    print(f"\n=== SMOKE TESTS RAG FINALIZADOS: {len(casos)}/{len(casos)} PASS ===")


if __name__ == "__main__":
    main()

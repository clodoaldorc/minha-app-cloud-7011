import json
import queue
import uuid
import random
from datetime import datetime, timezone

DEVICE_ID = "sensor-7011"


def log(etapa, msg):
    print(f"{datetime.now(timezone.utc).isoformat()} [{etapa}] {msg}")


def evento(temperatura):
    return {"event_id": str(uuid.uuid4()), "device_id": DEVICE_ID, "temperature": temperatura}


# 1) Simulador: 5 eventos validos, 1 duplicado e 1 invalido
validos = [evento(round(random.uniform(40, 90), 1)) for _ in range(5)]
enviados = validos + [dict(validos[1]), evento("corrompido")]

fila = queue.Queue()
for e in enviados:
    fila.put(e)
    log("INGESTAO", json.dumps(e))

# 2) Consumidor idempotente: o ACK so acontece depois de processar
processados, banco, dlq, duplicados = set(), [], [], 0

while not fila.empty():
    e = fila.get()
    eid = e["event_id"]
    if eid in processados:
        duplicados += 1
        log("DUPLICADO", f"{eid} ignorado")
    elif not isinstance(e["temperature"], (int, float)):
        dlq.append(e)
        log("DLQ", f"{eid} invalido, isolado")
    else:
        banco.append(e)
        processados.add(eid)
        log("PROCESSADO", f"{eid} temperatura={e['temperature']}")
    fila.task_done()
    log("ACK", eid)

# 3) Grava a DLQ e o resumo
with open("dlq_events.jsonl", "w") as f:
    for e in dlq:
        f.write(json.dumps(e) + "\n")

resumo = {
    "aluno_id": "aluno-7011",
    "device_id": DEVICE_ID,
    "recebidos": len(enviados),
    "processados_unicos": len(banco),
    "duplicados_ignorados": duplicados,
    "enviados_dlq": len(dlq),
    "temperatura_media": round(sum(e["temperature"] for e in banco) / len(banco), 2),
}
with open("resumo_7011.json", "w") as f:
    json.dump(resumo, f, indent=2)
log("RESUMO", json.dumps(resumo))

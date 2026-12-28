import json
from pathlib import Path
from typing import Iterable


def process_events(events: Iterable[dict], dlq_path: str = "dlq_events.jsonl") -> dict:
    seen_ids: set[str] = set()
    accepted = []
    duplicates = []
    dlq_records = []

    dlq_file = Path(dlq_path)
    dlq_file.parent.mkdir(parents=True, exist_ok=True)

    for event in events:
        if not isinstance(event, dict):
            dlq_records.append({"reason": "not_a_dict", "raw": event})
            continue

        event_id = event.get("event_id")
        device_id = event.get("device_id")
        temp = event.get("temperature")

        if not event_id or not device_id or not isinstance(temp, (int, float)) or isinstance(temp, bool):
            dlq_records.append({"reason": "schema_validation_failed", "event": event})
            continue

        if event_id in seen_ids:
            duplicates.append(event_id)
            continue

        seen_ids.add(event_id)
        accepted.append(event)

    if dlq_records:
        with dlq_file.open("a", encoding="utf-8") as f:
            for item in dlq_records:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")

    return {
        "accepted_count": len(accepted),
        "duplicates_ignored": duplicates,
        "dlq_count": len(dlq_records),
        "dlq_path": str(dlq_file),
    }


if __name__ == "__main__":
    sample = [
        {"event_id": "evt-101", "device_id": "motor-a1", "temperature": 71.2},
        {"event_id": "evt-101", "device_id": "motor-a1", "temperature": 71.2},
        {"event_id": "evt-102", "device_id": "motor-a2", "temperature": "corrupted"},
    ]
    print(json.dumps(process_events(sample), indent=2, ensure_ascii=False))

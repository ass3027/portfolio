"""Synthetic size comparison, not a production performance measurement.

Requires fastavro==1.14.0. Run this script to regenerate local artifacts.
"""

import io
import json
import random
from pathlib import Path

import fastavro
from fastavro import parse_schema, schemaless_reader, schemaless_writer


def main():
    root = Path(__file__).resolve().parent
    schema = parse_schema(json.loads((root / "schema.avsc").read_text(encoding="utf-8")))
    rng = random.Random(20261207)
    results = []
    for count in [0, 1, 10, 50]:
        json_total = avro_total = framed_total = 0
        for i in range(1000):
            observation = {
                "camera_id": f"CCTV-{i % 100:04d}",
                "timestamp_ms": 1796601600000 + i * 100,
                "frame_number": i,
                "image_width": 1920,
                "image_height": 1080,
                "objects": [
                    {
                        "object_id": i * 100 + j,
                        "class_name": rng.choice(["smoke", "fire", "person", "vehicle"]),
                        "confidence": round(rng.uniform(.5, .999), 6),
                        "bbox": {
                            key: round(rng.uniform(low, high), 4)
                            for key, low, high in [
                                ("left", 0, 1500), ("top", 0, 800),
                                ("width", 10, 400), ("height", 10, 250),
                            ]
                        },
                    }
                    for j in range(count)
                ],
            }
            json_bytes = json.dumps(
                observation, ensure_ascii=False, separators=(",", ":")
            ).encode("utf-8")
            buffer = io.BytesIO()
            schemaless_writer(buffer, schema, observation)
            avro_bytes = buffer.getvalue()
            restored = schemaless_reader(io.BytesIO(avro_bytes), schema)
            if restored != observation:
                raise ValueError("Round-trip mismatch")
            json_total += len(json_bytes)
            avro_total += len(avro_bytes)
            framed_total += len(avro_bytes) + 10
            if i == 0 and count == 10:
                (root / "sample-10.json").write_bytes(json_bytes)
        results.append({
            "objects_per_frame": count,
            "frames": 1000,
            "json_bytes_per_frame": json_total / 1000,
            "avro_raw_bytes_per_frame": avro_total / 1000,
            "avro_single_object_bytes_per_frame": framed_total / 1000,
            "reduction_pct": round((1 - framed_total / json_total) * 100, 2),
        })
    report = {
        "library": fastavro.__version__,
        "seed": 20261207,
        "comparison": "compact UTF-8 JSON vs Avro binary plus 10-byte single-object header; no compression; not production data",
        "results": results,
    }
    rendered = json.dumps(report, indent=2)
    (root / "results.json").write_text(rendered, encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()

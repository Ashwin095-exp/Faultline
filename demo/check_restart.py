"""Check a persisted order before and after a Compose restart."""
import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["before", "after"])
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    base = "http://127.0.0.1:8000"

    def create():
        request = Request(
            base + "/api/v1/orders",
            data=json.dumps({"lines": [{"sku": "DEMO-003", "quantity": 1}]}).encode(),
            headers={"Content-Type": "application/json", "Idempotency-Key": "ci-restart-check"},
        )
        with urlopen(request, timeout=25) as response:
            return json.load(response)

    if args.phase == "before":
        result = create()
        assert result["state"] == "completed"
        args.record.write_text(json.dumps(result), encoding="utf-8")
    else:
        expected = json.loads(args.record.read_text(encoding="utf-8"))
        with urlopen(base + "/api/v1/orders/" + expected["order_id"], timeout=25) as response:
            assert json.load(response) == expected
        assert create() == expected


if __name__ == "__main__":
    main()

"""Generate a bounded sequence of normal demo orders."""
import argparse

import httpx


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gateway", default="http://127.0.0.1:8000")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--count", type=int, default=5)
    args = parser.parse_args()
    if not 1 <= args.count <= 100 or not 1 <= len(args.run_id) <= 100:
        parser.error("count must be 1–100 and run-id must be 1–100 characters")
    with httpx.Client(base_url=args.gateway, timeout=25) as client:
        for index in range(args.count):
            response = client.post(
                "/api/v1/orders",
                headers={"Idempotency-Key": f"{args.run_id}-{index}"},
                json={"lines": [{"sku": "DEMO-001", "quantity": 1}], "payment_method": "approved"},
            )
            response.raise_for_status()
            result = response.json()
            print(result)
            if result["state"] != "completed":
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


import json
import time
from pathlib import Path
from datetime import datetime, timezone

import httpx


BASE_URL = "http://127.0.0.1:8000"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
INTENTS_FILE = PROJECT_ROOT / "twiggy_genie_v1" / "intents.json"
REPORT_FILE = Path(__file__).resolve().parent / "evaluation_report.json"

LIMIT = 25


def run_evaluation():
    if not INTENTS_FILE.exists():
        print(f"Dataset not found: {INTENTS_FILE}")
        return

    with open(INTENTS_FILE, "r", encoding="utf-8") as file:
        intents = json.load(file)

    selected_intents = intents[:LIMIT]

    results = []
    total_api_calls = 0
    successful = 0
    total_latency = 0

    with httpx.Client(timeout=30) as client:

        for intent in selected_intents:
            intent_id = intent["id"]
            profile = intent["profile"]
            start_time = time.perf_counter()

            result = {
                "intent_id": intent_id,
                "request": intent["text"],
                "token_success": False,
                "restaurant_api_success": False,
                "api_smoke_success": False,
                "error": None
            }

            try:
                # Generate evaluation token
                token_response = client.post(
                    f"{BASE_URL}/api/eval/token",
                    json={
                        "diet": profile["diet"],
                        "allergens": profile.get("allergens", []),
                        "city": profile["city"],
                        "budget": profile.get("budget", 500)
                    }
                )

                total_api_calls += 1
                token_response.raise_for_status()

                token = token_response.json().get("token")

                if not token:
                    raise ValueError("Evaluation token missing")

                result["token_success"] = True

                # Test authenticated restaurant API
                restaurant_response = client.get(
                    f"{BASE_URL}/restaurants/",
                    params={"city": profile["city"]},
                    headers={
                        "Authorization": f"Bearer {token}"
                    }
                )

                total_api_calls += 1
                restaurant_response.raise_for_status()

                result["restaurant_api_success"] = True
                result["api_smoke_success"] = True
                successful += 1

            except Exception as error:
                result["error"] = str(error)

            result["latency_seconds"] = round(
                time.perf_counter() - start_time, 3
            )

            total_latency += result["latency_seconds"]
            results.append(result)

            print(
                f"Intent {intent_id}: "
                f"{'PASS' if result['api_smoke_success'] else 'FAIL'}"
            )

    total = len(selected_intents)

    report = {
        "project": "Twiggy Genie",
        "evaluation_type": "API smoke evaluation",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "intents_tested": total,
        "api_smoke_successes": successful,
        "api_smoke_failures": total - successful,
        "api_smoke_success_rate_percent": round(
            successful / total * 100, 2
        ) if total else 0,
        "total_api_calls": total_api_calls,
        "average_api_calls_per_intent": round(
            total_api_calls / total, 2
        ) if total else 0,
        "average_latency_seconds": round(
            total_latency / total, 3
        ) if total else 0,
        "constraint_violations": "Not evaluated by this smoke test",
        "llm_task_success": "Not evaluated - LLM agent not integrated",
        "llm_cost": "Not measured",
        "results": results
    }

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print("\nEvaluation completed.")
    print(f"API smoke success: {successful}/{total}")
    print(f"Average latency: {report['average_latency_seconds']} seconds")
    print(f"Report saved to: {REPORT_FILE}")


if __name__ == "__main__":
    run_evaluation()

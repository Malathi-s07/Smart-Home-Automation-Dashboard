"""Rule validation. Run with: python test_fusion.py"""
from fusion import decide

# name, (temperature, humidity, light, motion, smoke), (light, fan, alert)
CASES = [
    ("Normal room", (25, 50, 400, 0, 5), ("OFF", "OFF", "NORMAL")),
    ("Dark room with motion", (25, 50, 50, 1, 5), ("ON", "OFF", "NORMAL")),
    ("Dark room, no motion", (25, 50, 50, 0, 5), ("OFF", "OFF", "NORMAL")),
    ("Bright room with motion", (25, 50, 500, 1, 5), ("OFF", "OFF", "NORMAL")),
    ("Light exactly at threshold", (25, 50, 150, 1, 5), ("OFF", "OFF", "NORMAL")),
    ("Hot and humid", (37, 75, 400, 1, 5), ("OFF", "ON", "NORMAL")),
    ("Moderate smoke", (30, 50, 400, 0, 45), ("OFF", "OFF", "WARNING")),
    ("Heavy smoke", (30, 50, 400, 0, 80), ("ON", "OFF", "EMERGENCY")),
    ("Smoke with high heat", (55, 40, 400, 0, 50), ("ON", "OFF", "EMERGENCY")),
]


def run_tests():
    results = []
    for name, values, expected in CASES:
        keys = ("temperature", "humidity", "light_intensity", "motion", "smoke_level")
        out = decide(dict(zip(keys, values)))
        actual = (out["light_status"], out["fan_status"], out["alert_status"])
        results.append({"scenario": name, "inputs": str(dict(zip(keys, values))),
                        "expected (light, fan, alert)": ", ".join(expected),
                        "actual (light, fan, alert)": ", ".join(actual),
                        "result": "PASS" if actual == expected else "FAIL"})
    return results


if __name__ == "__main__":
    results = run_tests()
    for r in results:
        print(f"{r['result']}  {r['scenario']}: {r['actual (light, fan, alert)']}")
    passed = sum(r["result"] == "PASS" for r in results)
    print(f"\n{passed}/{len(results)} test cases passed ({100 * passed / len(results):.1f}%)")
    raise SystemExit(0 if passed == len(results) else 1)

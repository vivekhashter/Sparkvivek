
from backend.services.evidence_validator import validate_ai_report

build = {
    "total_tests": 100,
    "passed_tests": 85,
    "failed_tests": 15
}

failed_tests = [
    {"test_name": "Checkout API"},
    {"test_name": "Payment Validation"}
]


valid_report = {
    "build_summary": "100 tests, 85 passed, 15 failed.",
    "failure_details": [
        "Checkout API failed with HTTP 500",
        "Payment Validation failed with HTTP 500"
    ],
    "evidence": [
        "Jenkins logs report HTTP 500",
        "MCP returned two detailed failed test cases"
    ]
}

result = validate_ai_report(valid_report, build, failed_tests)

print("\n========== VALID REPORT VALIDATION ==========\n")
print(result)



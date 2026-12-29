
from backend.services.evidence_validator import validate_build_evidence

build = {
    "build_id": 101,
    "job_name": "playwright-api-tests",
    "status": "FAILED",
    "total_tests": 100,
    "passed_tests": 85,
    "failed_tests": 15
}

logs = """
Checkout API test failed.
Expected HTTP status: 200
Actual HTTP status: 500
Error: Internal Server Error
Build finished with FAILURE.
"""

failed_tests = [
    {
        "test_name": "Checkout API",
        "endpoint": "/api/v1/checkout",
        "expected_status": 200,
        "actual_status": 500
    },
    {
        "test_name": "Payment Validation",
        "endpoint": "/api/v1/payment",
        "expected_status": 200,
        "actual_status": 500
    }
]

result = validate_build_evidence(build, failed_tests, logs)

print("\n========== EVIDENCE VALIDATION ==========\n")
print(result)

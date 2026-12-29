
def validate_build_evidence(
    build: dict,
    failed_tests: list,
    logs: str
) -> dict:
    """Validate actual Jenkins evidence."""

    errors = []

    if not isinstance(build, dict):
        return {
            "valid": False,
            "errors": ["Invalid Jenkins build data."],
            "source_summary": {}
        }

    if not isinstance(failed_tests, list):
        errors.append("Failed tests data is not a list.")
        failed_tests = []

    if not isinstance(logs, str):
        errors.append("Jenkins logs must be a string.")
        logs = ""

    build_id = build.get("build_id")

    if not isinstance(build_id, int):
        errors.append("Invalid or missing Jenkins build ID.")

    if build.get("status") not in [
        "SUCCESS",
        "FAILURE",
        "UNSTABLE",
        "ABORTED",
        "IN_PROGRESS"
    ]:
        errors.append("Unknown Jenkins build status.")

    for test in failed_tests:
        if not isinstance(test, dict):
            errors.append("Invalid failed test record.")
            continue

        if not test.get("test_name"):
            errors.append("Failed test is missing its name.")

        if not test.get("class_name"):
            errors.append("Failed test is missing its class name.")

        if not test.get("error_details"):
            errors.append("Failed test is missing error details.")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "source_summary": {
            "build_id": build_id,
            "status": build.get("status"),
            "detailed_failed_test_cases": len(failed_tests),
            "logs_available": bool(logs.strip())
        }
    }


def validate_ai_report(
    report: dict,
    build: dict,
    failed_tests: list
) -> dict:
    """Check AI output against actual Jenkins evidence."""

    errors = []

    if not isinstance(report, dict):
        return {
            "valid": False,
            "errors": ["AI report must be a JSON object."]
        }

    required_fields = [
        "build_summary",
        "failure_details",
        "evidence",
        "probable_root_cause",
        "recommended_next_steps"
    ]

    for field in required_fields:
        if field not in report:
            errors.append(f"Missing AI report field: {field}")

    if not isinstance(report.get("build_summary"), str):
        errors.append("Invalid build summary.")

    for field in [
        "failure_details",
        "evidence",
        "recommended_next_steps"
    ]:
        if not isinstance(report.get(field), list):
            errors.append(f"{field} must be a list.")

    actual_names = {
        test["test_name"]
        for test in failed_tests
        if isinstance(test, dict) and test.get("test_name")
    }

    details = report.get("failure_details", [])

    if isinstance(details, list):
        for item in details:
            if not isinstance(item, str):
                errors.append("Invalid failure detail format.")
                continue

            if not any(name in item for name in actual_names):
                errors.append(
                    f"Unsupported failed test reference: {item}"
                )

    return {
        "valid": len(errors) == 0,
        "errors": errors
    }

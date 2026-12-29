import json

from fastapi import APIRouter, HTTPException

from backend.agents.failure_investigator import investigate_build
from backend.services.evidence_validator import (
    validate_build_evidence,
    validate_ai_report,
)
from backend.mcp_servers.jenkins_server import (
    JENKINS_BUILD,
    JENKINS_LOGS,
    FAILED_TESTS,
)

router = APIRouter()


@router.get("/investigations")
def get_investigations():
    return {
        "total": 1,
        "investigations": [
            {
                "build_id": 101,
                "pipeline": "Playwright API Tests",
                "status": "failed",
                "failure": "Checkout API returned HTTP 500",
                "investigation_status": "pending",
            }
        ],
    }


@router.post("/investigations/{build_id}")
async def run_investigation(build_id: int):

    if build_id != JENKINS_BUILD["build_id"]:
        raise HTTPException(
            status_code=404,
            detail="Jenkins build not found"
        )

    # Step 1: Validate original Jenkins evidence
    source_validation = validate_build_evidence(
        JENKINS_BUILD,
        FAILED_TESTS,
        JENKINS_LOGS
    )

    if not source_validation["valid"]:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Jenkins evidence validation failed",
                "errors": source_validation["errors"]
            }
        )

    try:
        # Step 2: Run AI investigation
        analysis = await investigate_build(build_id)

        # Step 3: Parse AI JSON
        investigation = json.loads(analysis)
        # Step 4: Replace AI-generated facts with actual Jenkins data
        investigation["build_summary"] = (
            f"Build {build_id} executed "
            f"{JENKINS_BUILD['total_tests']} tests, with "
            f"{JENKINS_BUILD['passed_tests']} passed and "
            f"{JENKINS_BUILD['failed_tests']} failed."
        )

        investigation["failure_details"] = [
            (
                f"{test['test_name']} failed on {test['endpoint']}: "
                f"expected HTTP {test['expected_status']}, "
                f"received HTTP {test['actual_status']}."
            )
            for test in FAILED_TESTS
        ]

        investigation["evidence"] = [
            f"Jenkins reported {JENKINS_BUILD['total_tests']} total tests.",
            f"Jenkins reported {JENKINS_BUILD['passed_tests']} passed tests.",
            f"Jenkins reported {JENKINS_BUILD['failed_tests']} failed tests.",
            f"Jenkins returned {len(FAILED_TESTS)} detailed failed test cases.",
            "Jenkins logs: " + JENKINS_LOGS.strip()
        ]

        # Step 5: Validate AI report
        ai_validation = validate_ai_report(
            investigation,
            JENKINS_BUILD,
            FAILED_TESTS
        )

        if not ai_validation["valid"]:
            return {
                "build_id": build_id,
                "status": "validation_failed",
                "investigation": investigation,
                "validation_errors": ai_validation["errors"]
            }

        # Step 5: Return validated report
        return {
            "build_id": build_id,
            "status": "completed",
            "validation": "passed",
            "source_summary": source_validation["source_summary"],
            "investigation": investigation
        }

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=502,
            detail="AI returned invalid JSON"
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Investigation failed: {str(exc)}"
        )
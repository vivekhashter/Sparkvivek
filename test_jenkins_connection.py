
import os
import requests

from dotenv import load_dotenv

# Load Jenkins credentials from .env
load_dotenv()

JENKINS_URL = os.getenv("JENKINS_URL")
JENKINS_USERNAME = os.getenv("JENKINS_USERNAME")
JENKINS_API_TOKEN = os.getenv("JENKINS_API_TOKEN")

JOB_NAME = "AgentOps-Demo-Pipeline"
BUILD_NUMBER = 2


def connect_to_jenkins():

    if not all([JENKINS_URL, JENKINS_USERNAME, JENKINS_API_TOKEN]):
        raise ValueError("Missing Jenkins credentials in .env")

    session = requests.Session()

    session.auth = (JENKINS_USERNAME, JENKINS_API_TOKEN)
    session.headers.update({
        "Accept": "application/json"
    })

    # Retrieve build information
    build_url = (
        f"{JENKINS_URL.rstrip('/')}/job/"
        f"{JOB_NAME}/{BUILD_NUMBER}/api/json"
    )

    print("Connecting to Jenkins...")

    response = session.get(build_url, timeout=15)

    if response.status_code == 401:
        raise Exception("Authentication failed. Check Jenkins username and API token.")

    if response.status_code == 403:
        raise Exception("Access denied. Check Jenkins user permissions.")

    response.raise_for_status()

    build_data = response.json()

    print("\n========== JENKINS BUILD DETAILS ==========")

    print("Job Name:", JOB_NAME)
    print("Build Number:", build_data.get("number"))
    print("Build Result:", build_data.get("result"))
    print("Build Duration:", build_data.get("duration"), "ms")
    print("Build URL:", build_data.get("url"))

    # Retrieve actual Jenkins console logs
    console_url = (
        f"{JENKINS_URL.rstrip('/')}/job/"
        f"{JOB_NAME}/{BUILD_NUMBER}/consoleText"
    )

    console_response = session.get(console_url, timeout=15)
    console_response.raise_for_status()

    logs = console_response.text

    print("\n========== JENKINS CONSOLE LOGS ==========")
    print(logs[-3000:])

    return {
        "build_number": build_data.get("number"),
        "status": build_data.get("result"),
        "logs": logs
    }


if __name__ == "__main__":

    try:
        result = connect_to_jenkins()

        print("\n========== CONNECTION SUCCESSFUL ==========")
        print("AgentOps successfully retrieved Jenkins build data.")

    except requests.RequestException as exc:
        print("\nJenkins API request failed:", exc)

    except Exception as exc:
        print("\nError:", exc)

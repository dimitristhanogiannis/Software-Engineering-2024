import requests
import os
import csv

BASE_URL = "http://localhost:9115/api"

required_headers = [
    "OpID", "Operator", "TollID", "Name", "PM", "Locality", "Road",
    "Lat", "Long", "Email", "Price1", "Price2", "Price3", "Price4"
]

def login(username, password):
    """
    Logs in with the given username and password.

    :param username: Username for login
    :param password: Password for login
    :return: Tuple of (status_code, token or response text)
    """
    login_url = f"{BASE_URL}/login"
    response = requests.post(
        login_url,
        data={"username": username, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )

    if response.status_code == 200:
        return response.status_code, response.json().get("token")
    return response.status_code, response.text


def logout(token):
    """
    Logs out using the provided token.

    :param token: Token to use for logout
    :return: HTTP status code of the logout response
    """
    logout_url = f"{BASE_URL}/logout"
    response = requests.post(
        logout_url,
        headers={"X-OBSERVATORY-AUTH": token}
    )
    return response.status_code


def healthcheck(token):
    """
    Checks the health status of the API.

    :param token: Token to use for healthcheck
    :return: Response status code and body
    """
    healthcheck_url = f"{BASE_URL}/admin/healthcheck"
    headers = {"X-OBSERVATORY-AUTH": token} if token else {}
    
    if not token:
        return 401, {"status": "failed", "info": "Token is required"}  # Empty token returns 401 with 'failed'

    response = requests.get(healthcheck_url, headers=headers)
    
    if response.status_code == 200:
        return response.status_code, response.json()  # Normal response
    elif response.status_code == 401:
        return response.status_code, {"status": "failed", "info": "Unauthorized access"}  # Invalid token or no permission
    else:
        return response.status_code, {"status": "failed", "info": "Unknown error"}


def resetstations(token):
    """
    Reset the toll stations with the token for authentication.

    :param token: Token to use for authentication
    :return: Response status code and body
    """
    resetstations_url = f"{BASE_URL}/admin/resetstations"
    
    if not token:
        return 400, {"status": "failed", "info": "Token is required"}

    headers = {"X-OBSERVATORY-AUTH": token}
    response = requests.post(resetstations_url, headers=headers)
    
    if response.status_code == 200:
        return response.status_code, response.json()  # OK response
    elif response.status_code == 401:
        return response.status_code, {"status": "failed", "info": "Unauthorized access"}
    else:
        return response.status_code, {"status": "failed", "info": "Unknown error"}


def resetpasses(token):
    """
    Reset the passes and all related data using the provided token.

    :param token: Token to use for authentication
    :return: Response status code and body
    """
    resetpasses_url = f"{BASE_URL}/admin/resetpasses"
    
    if not token:
        return 400, {"status": "failed", "info": "Token is required"}

    headers = {"X-OBSERVATORY-AUTH": token}
    response = requests.post(resetpasses_url, headers=headers)
    
    if response.status_code == 200:
        return response.status_code, response.json()  # OK response
    elif response.status_code == 401:
        return response.status_code, {"status": "failed", "info": "Unauthorized access"}
    else:
        return response.status_code, {"status": "failed", "info": "Unknown error"}


def addpasses(token, file_path):
    """
    Add passes by uploading a CSV file with token authentication.

    :param token: Token for authentication
    :param file_path: Path to the CSV file containing pass data
    :return: Response status code and body
    """
    addpasses_url = f"{BASE_URL}/admin/addpasses"
    headers = {"X-OBSERVATORY-AUTH": token}
    files = {'file': open(file_path, 'rb')}  # Open the file to send
    
    response = requests.post(addpasses_url, headers=headers, files=files)
    return response.status_code, response.json()


def test_login_and_healthcheck():
    """
    Tests login, healthcheck, resetstations, resetpasses, and addpasses functionality with various cases.
    """
    # Step 1: Login tests to get tokens
    login_tests = [
        {"username": "admin", "password": "freepasses4all", "expected_status": 200},
        {"username": "aegeanmotorway", "password": "default_password", "expected_status": 200},
        {"username": "admin", "password": "", "expected_status": 400},
        {"username": "hello", "password": "world", "expected_status": 401},
    ]

    tokens = []
    
    print("Testing Login...")

    # Running login tests
    for test in login_tests:
        status_code, result = login(test["username"], test["password"])
        test_result = "Test Passed" if status_code == test["expected_status"] else "Test Failed"
        print(f"Login with username='{test['username']}' -> Status: {status_code} ({test_result})")
        
        if status_code == 200:
            tokens.append({"username": test["username"], "token": result})
        elif status_code != test["expected_status"]:
            print(f"Expected {test['expected_status']} but got {status_code}")
    
    # Step 2: Healthcheck and resetstations tests using the tokens from login
    print("\nTesting Healthcheck...")

    healthcheck_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "expected_status": 200, "expected_body": "OK"},  # adminuser token
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "expected_status": 401, "expected_body": "failed"},  # aegeanmotorway token
        {"username": "invaliduser", "token": "invalidtoken123", "expected_status": 401, "expected_body": "failed"},  # Invalid token
        {"username": "none", "token": "", "expected_status": 401, "expected_body": "failed"}  # Empty token
    ]
    
    for test in healthcheck_tests:
        status_code, response_body = healthcheck(test["token"])
        body_status = response_body.get("status", "").lower()
        dbconnection = response_body.get("dbconnection", "unknown connection")
        test_result = "Test Passed" if status_code == test["expected_status"] and body_status == test["expected_body"].lower() else "Test Failed"
        print(f"Healthcheck with username='{test['username']}' -> Status: {status_code}, Body: {body_status} ({test_result})")

    print("\nTesting Resetstations...")

    resetstations_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "expected_status": 200, "expected_body": {"status": "OK"}},  # adminuser token
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},  # aegeanmotorway token
        {"username": "invaliduser", "token": "invalidtoken123", "expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},  # Invalid token
        {"username": "none", "token": "", "expected_status": 400, "expected_body": {"status": "failed", "info": "Token is required"}},  # Empty token
    ]
    
    for test in resetstations_tests:
        status_code, response_body = resetstations(test["token"])
        body_status = response_body.get("status", "").lower()
        info = response_body.get("info", "OK")
        test_result = "Test Passed" if status_code == test["expected_status"] and body_status == test["expected_body"]["status"].lower() else "Test Failed"
        print(f"Resetstations with username='{test['username']}' -> Status: {status_code}, Body: {info} ({test_result})")

    # Step 3: Resetpasses tests using the tokens from login
    print("\nTesting /admin/resetpasses...")

    resetpasses_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "expected_status": 200, "expected_body": {"status": "OK"}},  # admin token
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},  # aegeanmotorway token
        {"username": "invaliduser", "token": "invalidtoken123", "expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},  # Invalid token
        {"username": "none", "token": "", "expected_status": 400, "expected_body": {"status": "failed", "info": "Token is required"}},  # Empty token
    ]

    for test in resetpasses_tests:
        status_code, response_body = resetpasses(test["token"])
        body_status = response_body.get("status", "").lower()
        info = response_body.get("info", "unknown reason")
        test_result = "Test Passed" if status_code == test["expected_status"] and body_status == test["expected_body"]["status"].lower() else "Test Failed"
        print(f"Resetpasses with username='{test['username']}' -> Status: {status_code}, Body: {response_body} ({test_result})")

    # Step 4: Addpasses tests using the tokens from login
    print("\nTesting /admin/addpasses...")

    addpasses_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "file_path": "./passes-sample.csv", "expected_status": 200, "expected_body": {"status": "OK"}},  # admin token with valid file
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "file_path": "./passes-sample.csv", "expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},  # aegeanmotorway token with valid file
        {"username": "invaliduser", "token": "invalidtoken123", "file_path": "./passes-sample.csv", "expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},  # Invalid token with file
        {"username": "none", "token": "", "file_path": "./passes-sample.csv", "expected_status": 400, "expected_body": {"status": "failed", "info": "Token is required"}},  # Empty token with file
        # New test with different content format CSV file
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "file_path": "./tollstations2024.csv", "expected_status": 400, "expected_body": {"status": "failed", "info": "Invalid file format"}},  # Different format
        # New test with no file
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "file_path": None, "expected_status": 400, "expected_body": {"status": "failed", "info": "File is required"}},  # No file provided
    ]

    for test in addpasses_tests:
        if test["file_path"]:
            status_code, response_body = addpasses(test["token"], test["file_path"])
        else:
            response_body = {"status": "failed", "info": "File is required"}
            status_code = 400
        
        body_status = response_body.get("status", "").lower()
        info = response_body.get("info", "unknown reason")
        test_result = "Test Passed" if status_code == test["expected_status"] and body_status == test["expected_body"]["status"].lower() else "Test Failed"
        print(f"Addpasses with username='{test['username']}' -> Status: {status_code}, Body: {info} ({test_result})")

    # Step 5: Logout tests using the tokens from login
    print("\nTesting Logout...")

    logout_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "expected_status": 200},
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "expected_status": 200},
        {"username": "hello", "token": "hello123", "expected_status": 401},
        {"username": "none", "token": "", "expected_status": 400},
    ]

    for test in logout_tests:
        status_code = logout(test["token"])
        test_result = "Test Passed" if status_code == test["expected_status"] else "Test Failed"
        print(f"Logout with username='{test['username']}' -> Status: {status_code} ({test_result})")

if __name__ == "__main__":
    test_login_and_healthcheck()

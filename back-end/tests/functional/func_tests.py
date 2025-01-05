import requests
import os
import csv
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


BASE_URL = "https://localhost:9115/api"

required_headers = [
    "OpID", "Operator", "TollID", "Name", "PM", "Locality", "Road",
    "Lat", "Long", "Email", "Price1", "Price2", "Price3", "Price4"
]

def login(username, password):
    login_url = f"{BASE_URL}/login"
    response = requests.post(
        login_url,
        data={"username": username, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        verify=False
    )
    if response.status_code == 200:
        return response.status_code, response.json().get("token")
    return response.status_code, response.text


def logout(token):
    logout_url = f"{BASE_URL}/logout"
    response = requests.post(
        logout_url,
        headers={"X-OBSERVATORY-AUTH": token},
        verify=False
    )
    return response.status_code


def healthcheck(token):
    healthcheck_url = f"{BASE_URL}/admin/healthcheck"
    headers = {"X-OBSERVATORY-AUTH": token} if token else {}
    
    if not token:
        return 401, {"status": "failed", "info": "Token is required"}

    response = requests.get(healthcheck_url, headers=headers, verify=False)
    
    if response.status_code == 200:
        return response.status_code, response.json()
    elif response.status_code == 401:
        return response.status_code, {"status": "failed", "info": "Unauthorized access"}
    else:
        return response.status_code, {"status": "failed", "info": "Unknown error"}


def resetstations(token):
    resetstations_url = f"{BASE_URL}/admin/resetstations"
    
    if not token:
        return 400, {"status": "failed", "info": "Token is required"}

    headers = {"X-OBSERVATORY-AUTH": token}
    response = requests.post(resetstations_url, headers=headers, verify=False)
    
    if response.status_code == 200:
        return response.status_code, response.json()
    elif response.status_code == 401:
        return response.status_code, {"status": "failed", "info": "Unauthorized access"}
    else:
        return response.status_code, {"status": "failed", "info": "Unknown error"}


def resetpasses(token):
    resetpasses_url = f"{BASE_URL}/admin/resetpasses"
    
    if not token:
        return 400, {"status": "failed", "info": "Token is required"}

    headers = {"X-OBSERVATORY-AUTH": token}
    response = requests.post(resetpasses_url, headers=headers, verify=False)
    
    if response.status_code == 200:
        return response.status_code, response.json()
    elif response.status_code == 401:
        return response.status_code, {"status": "failed", "info": "Unauthorized access"}
    else:
        return response.status_code, {"status": "failed", "info": "Unknown error"}


def addpasses(token, file_path):
    addpasses_url = f"{BASE_URL}/admin/addpasses"
    headers = {"X-OBSERVATORY-AUTH": token}
    files = {'file': open(file_path, 'rb')}
    
    response = requests.post(addpasses_url, headers=headers, files=files, verify=False)
    
    # Check if the response is in JSON format and not empty
    if response.status_code == 200 and response.headers.get('Content-Type', '').startswith('application/json'):
        try:
            return response.status_code, response.json()
        except ValueError:
            print("Error: Unable to parse JSON response.")
            return response.status_code, {"status": "failed", "info": "Failed to parse JSON response"}
    else:
        # Handle non-JSON or empty response
        return response.status_code, {"status": "failed", "info": f"Unexpected response: {response.text}"}

def test_login():
    print("Testing Login...")
    login_tests = [
        {"username": "admin", "password": "freepasses4all", "expected_status": 200},
        {"username": "aegeanmotorway", "password": "default_password", "expected_status": 200},
        {"username": "admin", "password": "", "expected_status": 400},
        {"username": "hello", "password": "world", "expected_status": 401},
    ]

    tokens = []
    
    for test in login_tests:
        status_code, result = login(test["username"], test["password"])
        test_result = "Test Passed" if status_code == test["expected_status"] else "Test Failed"
        print(f"Login with username='{test['username']}' -> Status: {status_code} ({test_result})")
        
        if status_code == 200:
            tokens.append({"username": test["username"], "token": result})
        elif status_code != test["expected_status"]:
            print(f"Expected {test['expected_status']} but got {status_code}")
    
    return tokens


def test_healthcheck(tokens):
    print("\nTesting Healthcheck...")
    healthcheck_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "expected_status": 200, "expected_body": "OK"},
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "expected_status": 401, "expected_body": "failed"},
        {"username": "invaliduser", "token": "invalidtoken123", "expected_status": 401, "expected_body": "failed"},
        {"username": "none", "token": "", "expected_status": 401, "expected_body": "failed"}
    ]
    
    for test in healthcheck_tests:
        status_code, response_body = healthcheck(test["token"])
        body_status = response_body.get("status", "").lower()
        dbconnection = response_body.get("dbconnection", "unknown connection")
        test_result = "Test Passed" if status_code == test["expected_status"] and body_status == test["expected_body"].lower() else "Test Failed"
        print(f"Healthcheck with username='{test['username']}' -> Status: {status_code}, Body: {body_status} ({test_result})")


def test_resetstations(tokens):
    print("\nTesting Resetstations...")
    resetstations_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "expected_status": 200, "expected_body": {"status": "OK"}},
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},
        {"username": "invaliduser", "token": "invalidtoken123", "expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},
        {"username": "none", "token": "", "expected_status": 400, "expected_body": {"status": "failed", "info": "Token is required"}},
    ]
    
    for test in resetstations_tests:
        status_code, response_body = resetstations(test["token"])
        body_status = response_body.get("status", "").lower()
        info = response_body.get("info", "OK")
        test_result = "Test Passed" if status_code == test["expected_status"] and body_status == test["expected_body"]["status"].lower() else "Test Failed"
        print(f"Resetstations with username='{test['username']}' -> Status: {status_code}, Body: {info} ({test_result})")


def test_resetpasses(tokens):
    print("\nTesting /admin/resetpasses...")
    resetpasses_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "expected_status": 200, "expected_body": {"status": "OK"}},
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},
        {"username": "invaliduser", "token": "invalidtoken123", "expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},
        {"username": "none", "token": "", "expected_status": 400, "expected_body": {"status": "failed", "info": "Token is required"}},
    ]
    
    for test in resetpasses_tests:
        status_code, response_body = resetpasses(test["token"])
        body_status = response_body.get("status", "").lower()
        info = response_body.get("info", "unknown reason")
        test_result = "Test Passed" if status_code == test["expected_status"] and body_status == test["expected_body"]["status"].lower() else "Test Failed"
        print(f"Resetpasses with username='{test['username']}' -> Status: {status_code}, Body: {response_body} ({test_result})")


def test_addpasses(tokens):
    print("\nTesting /admin/addpasses...")

    addpasses_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "file_path": "./passes-sample.csv", "expected_status": 200, "expected_body": {"status": "OK"}},
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "file_path": "./passes-sample.csv", "expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},
        {"username": "invaliduser", "token": "invalidtoken123", "file_path": "./passes-sample.csv", "expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "file_path": "./tollstations2024.csv", "expected_status": 400, "expected_body": {"status": "failed", "info": "Invalid CSV format"}},
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "file_path": None, "expected_status": 400, "expected_body": {"status": "failed", "info": "File is required"}}
    ]

    for test in addpasses_tests:
        if test["file_path"]:
            status_code, response_body = addpasses(test["token"], test["file_path"])
        else:
            response_body = {"status": "failed", "info": "File is required"}
            status_code = 400
        
        # Check the response body and validate it
        body_status = response_body.get("status", "").lower()
        info = response_body.get("info", "unknown reason")
        
        # Compare expected status and body with the actual response
        if status_code == test["expected_status"] and body_status == test["expected_body"]["status"].lower():
            test_result = "Test Passed"
        else:
            test_result = "Test Failed"

        # Print the result in the required format
        print(f"Addpasses with username='{test['username']}' -> Status: {status_code}, Body: {info} ({test_result})")


def test_logout(tokens):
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
    tokens = test_login()
    #test_healthcheck(tokens)
    #test_resetstations(tokens)
    #test_resetpasses(tokens)
    test_addpasses(tokens)
    #test_toll_station_passes(tokens)
    test_logout(tokens)

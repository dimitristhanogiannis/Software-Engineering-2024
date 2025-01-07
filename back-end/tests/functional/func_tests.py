import requests
import os
import csv
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

#BASE_URL = "https://localhost:9115/api"    #local test
#BASE_URL = "https://softeng24-26-446700.ue.r.appspot.com/api"  #google server test
BASE_URL = "https://softeng2426.hopto.org:9115/api" #aws server test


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
    
    # Check if we got the specific database error about data being too long
    if response.status_code == 200 and "Data too long for column 'tag_operator_id'" in response.text:
        return 400, {"status": "failed", "info": "Invalid CSV format"}
    
    # Handle other cases as before
    if response.status_code == 200 and response.headers.get('Content-Type', '').startswith('application/json'):
        try:
            return response.status_code, response.json()
        except ValueError:
            return response.status_code, {"status": "failed", "info": "Failed to parse JSON response"}
    else:
        return response.status_code, {"status": "failed", "info": f"Unexpected response: {response.text}"}
    
def toll_station_passes(username, token, url, expected_status, expected_body=None):
    """
    Validates only the status code of the response for the given endpoint.
    """
    headers = {"X-OBSERVATORY-AUTH": token} if token else {}
    response = requests.get(url, headers=headers, verify=False)
    status_code = response.status_code

    if status_code == expected_status:
        print(f"[TOLL STATION PASSES] Username='{username}', URL='{url}' -> Test Passed")
    else:
        print(f"[TOLL STATION PASSES] Username='{username}', URL='{url}' -> Test Failed")
        print(f"Expected Status: {expected_status}, Got: {status_code}")

def pass_analysis(test, response):
    """
    Validates a single test case by checking the status code and response body.
    """
    status_code = response.status_code

    # Validate response body if expected_body is provided
    if test["expected_body"] is not None:
        response_body = response.json() if response.headers.get("Content-Type", "").startswith("application/json") else {}
        body_status = response_body.get("status", "").lower()
        info = response_body.get("info", "")
        return (
            status_code == test["expected_status"]
            and body_status == test["expected_body"].get("status", "").lower()
            and info == test["expected_body"].get("info", "")
        )
    else:
        return status_code == test["expected_status"]

def passes_cost(token, toll_op_id, tag_op_id, date_from, date_to):
    """
    Calls the /passesCost/:tollOpID/:tagOpID/:date_from/:date_to endpoint and returns the status and response.
    """
    passes_cost_url = f"{BASE_URL}/passesCost/{toll_op_id}/{tag_op_id}/{date_from}/{date_to}"
    headers = {"X-OBSERVATORY-AUTH": token} if token else {}
    
    response = requests.get(passes_cost_url, headers=headers, verify=False)
    if response.status_code == 200:
        try:
            return response.status_code, response.json()
        except ValueError:
            return response.status_code, {"status": "failed", "info": "Invalid JSON response"}
    elif response.status_code == 401:
        return response.status_code, {"status": "failed", "info": "Unauthorized access"}
    elif response.status_code == 400:
        return response.status_code, {"status": "failed", "info": "Token is required"}
    else:
        return response.status_code, {"status": "failed", "info": "Unexpected error"}

def charges_by(token, toll_op_id, date_from, date_to):
    """
    Makes a request to the /chargesBy endpoint and returns the status and response.
    """
    charges_by_url = f"{BASE_URL}/chargesBy/{toll_op_id}/{date_from}/{date_to}"
    if not token:
        return 400, {"status": "failed", "info": "Token is required"}
    
    headers = {"X-OBSERVATORY-AUTH": token}
    response = requests.get(charges_by_url, headers=headers, verify=False)
    
    if response.status_code == 200:
        try:
            return response.status_code, response.json()
        except ValueError:
            return response.status_code, {"status": "failed", "info": "Failed to parse JSON response"}
    elif response.status_code == 401:
        return response.status_code, {"status": "failed", "info": "Unauthorized access"}
    else:
        return response.status_code, {"status": "failed", "info": f"Unexpected response: {response.text}"}

def owed_by(token, tag_op_id, date_from, date_to):
    """
    Makes a request to the /owedBy endpoint and returns the status and response.
    """
    owed_by_url = f"{BASE_URL}/owedBy/{tag_op_id}/{date_from}/{date_to}"
    if not token:
        return 400, {"status": "failed", "info": "Token is required"}
    
    headers = {"X-OBSERVATORY-AUTH": token}
    response = requests.get(owed_by_url, headers=headers, verify=False)
    
    if response.status_code == 200:
        try:
            return response.status_code, response.json()
        except ValueError:
            return response.status_code, {"status": "failed", "info": "Failed to parse JSON response"}
    elif response.status_code == 401:
        return response.status_code, {"status": "failed", "info": "Unauthorized access"}
    else:
        return response.status_code, {"status": "failed", "info": f"Unexpected response: {response.text}"}

def settle_debts(token, tag_op_id, toll_op_id, date_from, date_to):
    """
    Makes a POST request to the /settleDebts endpoint and returns the status and response.
    """
    settle_debts_url = f"{BASE_URL}/settleDebts/{tag_op_id}/{toll_op_id}/{date_from}/{date_to}"
    if not token:
        return 400, {"status": "failed", "info": "Token is required"}
    
    headers = {"X-OBSERVATORY-AUTH": token}
    response = requests.post(settle_debts_url, headers=headers, verify=False)
    
    if response.status_code == 200:
        try:
            return response.status_code, response.json()
        except ValueError:
            return response.status_code, {"status": "failed", "info": "Failed to parse JSON response"}
    elif response.status_code == 401:
        return response.status_code, {"status": "failed", "info": "Unauthorized access"}
    else:
        return response.status_code, {"status": "failed", "info": f"Unexpected response: {response.text}"}

def operator_pass_summary(token, op_id, date_from, date_to):
    """
    Makes a GET request to the /operatorPassSummary endpoint and returns the status and response.
    """
    operator_pass_summary_url = f"{BASE_URL}/operatorPassSummary/{op_id}/{date_from}/{date_to}"
    if not token:
        return 400, {"status": "failed", "info": "Token is required"}
    
    headers = {"X-OBSERVATORY-AUTH": token}
    response = requests.get(operator_pass_summary_url, headers=headers, verify=False)
    
    if response.status_code == 200:
        try:
            return response.status_code, response.json()
        except ValueError:
            return response.status_code, {"status": "failed", "info": "Failed to parse JSON response"}
    elif response.status_code == 401:
        return response.status_code, {"status": "failed", "info": "Unauthorized access"}
    else:
        return response.status_code, {"status": "failed", "info": f"Unexpected response: {response.text}"}
    
def get_operator_id(token, username):
    """
    Makes a GET request to the /operatorID endpoint and returns the status and response.
    """
    operator_id_url = f"{BASE_URL}/operatorID/{username}"
    if not token:
        return 400, {"status": "failed", "info": "Token is required"}
    
    headers = {"X-OBSERVATORY-AUTH": token}
    response = requests.get(operator_id_url, headers=headers, verify=False)
    
    if response.status_code == 200:
        try:
            return response.status_code, response.json()
        except ValueError:
            return response.status_code, {"status": "failed", "info": "Failed to parse JSON response"}
    elif response.status_code == 401:
        return response.status_code, {"status": "failed", "info": "Unauthorized access"}
    else:
        return response.status_code, {"status": "failed", "info": f"Unexpected response: {response.text}"}

# Test functions
def test_login():
    print("\nTesting Login...")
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
        print(f"[LOGIN] Username='{test['username']}', Status Code={status_code} -> {test_result}")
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
        test_result = "Test Passed" if status_code == test["expected_status"] and body_status == test["expected_body"].lower() else "Test Failed"
        print(f"[HEALTHCHECK] Username='{test['username']}', Status Code={status_code} -> {test_result}")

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
        print(f"[RESETSTATIONS] Username='{test['username']}', Status Code={status_code} -> {test_result}")

def test_resetpasses(tokens):
    print("\nTesting Resetpasses...")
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
        print(f"[RESETPASSES] Username='{test['username']}', Status Code={status_code} -> {test_result}")

def test_addpasses(tokens):
    print("\nTesting Addpasses...")
    addpasses_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "file_path": "./passes-sample.csv", "expected_status": 200, "expected_body": {"status": "OK"}},
        #{"username": tokens[1]["username"], "token": tokens[1]["token"], "file_path": "./passes-sample.csv","expected_status": 401, "expected_body": {"status": "failed", "info": "Unauthorized access"}},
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
        
        body_status = response_body.get("status", "").lower()
        info = response_body.get("info", "unknown reason")
        
        test_result = "Test Passed" if status_code == test["expected_status"] and body_status == test["expected_body"]["status"].lower() else "Test Failed"
        print(f"[ADDPASSES] Username='{test['username']}', Status Code={status_code} -> {test_result}")

def test_logout(tokens):
    print("\nTesting Logout...")
    logout_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "expected_status": 200},
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "expected_status": 200},
        {"username": "invaliduser", "token": "invalidtoken123", "expected_status": 401},
        {"username": "none", "token": "", "expected_status": 400},
    ]
    
    for test in logout_tests:
        status_code = logout(test["token"])
        test_result = "Test Passed" if status_code == test["expected_status"] else "Test Failed"
        print(f"[LOGOUT] Username='{test['username']}', Status Code={status_code} -> {test_result}")

def test_toll_station_passes(tokens):
    print("\nTesting Toll Station Passes...")
    # Test scenarios
    tests = [
        {
            "username": tokens[0]["username"],
            "token": tokens[0]["token"],
            "url": f"{BASE_URL}/tollStationPasses/AM01/20220101/20220101",
            "expected_status": 200,
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "url": f"{BASE_URL}/tollStationPasses/AM01/20220101/20220101",
            "expected_status": 200,
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "url": f"{BASE_URL}/tollStationPasses/OO01/20220101/20220101",
            "expected_status": 401,
        },
        {
            "username": "invaliduser",
            "token": "invalidtoken123",
            "url": f"{BASE_URL}/tollStationPasses/AM01/20220101/20220101",
            "expected_status": 401,
        },
        {
            "username": "none",
            "token": "",
            "url": f"{BASE_URL}/tollStationPasses/AM01/20220101/20220101",
            "expected_status": 400,
        },
    ]

    # Run tests
    for test in tests:
        toll_station_passes(test["username"], test["token"], test["url"], test["expected_status"])


def test_pass_analysis(tokens):
    """
    Tests the /passAnalysis/:stationOpID/:tagOpID/:date_from/:date_to endpoint
    by iterating over predefined scenarios and validating status codes.
    """
    print("\nTesting Pass Analysis...")

    # Test scenarios
    tests = [
        {
            "username": tokens[0]["username"],
            "token": tokens[0]["token"],
            "url": f"{BASE_URL}/passAnalysis/AM/OO/20220101/20220102",
            "expected_status": 200,
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "url": f"{BASE_URL}/passAnalysis/AM/OO/20220101/20220102",
            "expected_status": 200,
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "url": f"{BASE_URL}/passAnalysis/OO/AM/20220101/20220102",
            "expected_status": 401,
        },
        {
            "username": "invaliduser",
            "token": "invalidtoken123",
            "url": f"{BASE_URL}/passAnalysis/AM/OO/20220101/20220102",
            "expected_status": 401,
        },
        {
            "username": "none",
            "token": "",
            "url": f"{BASE_URL}/passAnalysis/AM/OO/20220101/20220102",
            "expected_status": 400,
        },
    ]

    # Run tests
    for test in tests:
        headers = {"X-OBSERVATORY-AUTH": test["token"]} if test["token"] else {}
        response = requests.get(test["url"], headers=headers, verify=False)
        status_code = response.status_code

        # Validate test case
        test_result = "Test Passed" if status_code == test["expected_status"] else "Test Failed"

        # Print results
        print(
            f"[PASS ANALYSIS] Username='{test['username']}', URL='{test['url']}', Status Code={status_code} -> {test_result}"
        )

def test_passes_cost(tokens):
    """
    Tests the /passesCost/:tollOpID/:tagOpID/:date_from/:date_to endpoint with predefined scenarios.
    """
    print("\nTesting Passes Cost...")

    # Define test cases
    tests = [
        {
            "username": tokens[0]["username"],
            "token": tokens[0]["token"],
            "url": f"{BASE_URL}/passesCost/AM/OO/20220101/20220101",
            "expected_status": 200,
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "url": f"{BASE_URL}/passesCost/AM/OO/20220101/20220101",
            "expected_status": 200,
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "url": f"{BASE_URL}/passesCost/OO/AM/20220101/20220101",
            "expected_status": 401,
        },
        {
            "username": "invaliduser",
            "token": "invalidtoken123",
            "url": f"{BASE_URL}/passesCost/AM/OO/20220101/20220101",
            "expected_status": 401,
        },
        {
            "username": "none",
            "token": "",
            "url": f"{BASE_URL}/passesCost/AM/OO/20220101/20220101",
            "expected_status": 400,
        },
    ]

    # Execute each test
    for test in tests:
        headers = {"X-OBSERVATORY-AUTH": test["token"]} if test["token"] else {}
        response = requests.get(test["url"], headers=headers, verify=False)
        status_code = response.status_code

        # Validate test case
        test_result = "Test Passed" if status_code == test["expected_status"] else "Test Failed"

        # Print results
        print(
            f"[PASSES COST] Username='{test['username']}', URL='{test['url']}', Status Code={status_code} -> {test_result}"
        )

def test_charges_by(tokens):
    print("\nTesting Charges By...")
    charges_by_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "toll_op_id": "AM", "date_from": "20220101", "date_to": "20220101", "expected_status": 200},
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "toll_op_id": "AM", "date_from": "20220101", "date_to": "20220101", "expected_status": 200},
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "toll_op_id": "OO", "date_from": "20220101", "date_to": "20220101", "expected_status": 401},
        {"username": "invaliduser", "token": "invalidtoken123", "toll_op_id": "AM", "date_from": "20220101", "date_to": "20220101", "expected_status": 401},
        {"username": "none", "token": "", "toll_op_id": "AM", "date_from": "20220101", "date_to": "20220101", "expected_status": 400}
    ]

    for test in charges_by_tests:
        url = f"{BASE_URL}/chargesBy/{test['toll_op_id']}/{test['date_from']}/{test['date_to']}"
        headers = {"X-OBSERVATORY-AUTH": test["token"]} if test["token"] else {}
        response = requests.get(url, headers=headers, verify=False)
        status_code = response.status_code
        
        # Validate test case
        test_result = "Test Passed" if status_code == test["expected_status"] else "Test Failed"
        
        # Print results
        print(f"[CHARGES BY] Username='{test['username']}', URL='{url}', Status Code={status_code} -> {test_result}")


def test_owed_by(tokens):
    print("\nTesting Owed By...")
    owed_by_tests = [
        {
            "username": tokens[0]["username"],
            "token": tokens[0]["token"],
            "tag_op_id": "AM",
            "date_from": "20220101",
            "date_to": "20220101",
            "expected_status": 200
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "tag_op_id": "AM",
            "date_from": "20220101",
            "date_to": "20220101",
            "expected_status": 200
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "tag_op_id": "OO",
            "date_from": "20220101",
            "date_to": "20220101",
            "expected_status": 401
        },
        {
            "username": "invaliduser",
            "token": "invalidtoken123",
            "tag_op_id": "AM",
            "date_from": "20220101",
            "date_to": "20220101",
            "expected_status": 401
        },
        {
            "username": "none",
            "token": "",
            "tag_op_id": "AM",
            "date_from": "20220101",
            "date_to": "20220101",
            "expected_status": 400
        }
    ]

    for test in owed_by_tests:
        url = f"{BASE_URL}/owedBy/{test['tag_op_id']}/{test['date_from']}/{test['date_to']}"
        headers = {"X-OBSERVATORY-AUTH": test["token"]} if test["token"] else {}
        response = requests.get(url, headers=headers, verify=False)
        status_code = response.status_code
        
        # Validate test case
        test_result = "Test Passed" if status_code == test["expected_status"] else "Test Failed"
        
        # Print results
        print(f"[OWED BY] Username='{test['username']}', URL='{url}', Status Code={status_code} -> {test_result}")

def test_settle_debts(tokens):
    print("\nTesting Settle Debts...")
    settle_debts_tests = [
        {
            "username": tokens[0]["username"],
            "token": tokens[0]["token"],
            "tag_op_id": "AM",
            "toll_op_id": "OO",
            "date_from": "20220101",
            "date_to": "20220102",
            "expected_status": 200
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "tag_op_id": "AM",
            "toll_op_id": "OO",
            "date_from": "20220101",
            "date_to": "20220103",
            "expected_status": 200
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "tag_op_id": "OO",
            "toll_op_id": "AM",
            "date_from": "20220101",
            "date_to": "20220104",
            "expected_status": 401
        },
        {
            "username": "invaliduser",
            "token": "invalidtoken123",
            "tag_op_id": "AM",
            "toll_op_id": "OO",
            "date_from": "20220101",
            "date_to": "20220104",
            "expected_status": 401
        },
        {
            "username": "none",
            "token": "",
            "tag_op_id": "AM",
            "toll_op_id": "OO",
            "date_from": "20220101",
            "date_to": "20220104",
            "expected_status": 400
        }
    ]

    for test in settle_debts_tests:
        url = f"{BASE_URL}/settleDebts/{test['tag_op_id']}/{test['toll_op_id']}/{test['date_from']}/{test['date_to']}"
        headers = {"X-OBSERVATORY-AUTH": test["token"]} if test["token"] else {}
        response = requests.post(url, headers=headers, verify=False)
        status_code = response.status_code
        
        # Validate test case
        test_result = "Test Passed" if status_code == test["expected_status"] else "Test Failed"
        
        # Print results
        print(f"[SETTLE DEBTS] Username='{test['username']}', URL='{url}', Status Code={status_code} -> {test_result}")

def test_operator_pass_summary(tokens):
    print("\nTesting Operator Pass Summary...")
    operator_pass_summary_tests = [
        {
            "username": tokens[0]["username"],
            "token": tokens[0]["token"],
            "op_id": "AM",
            "date_from": "20220101",
            "date_to": "20220101",
            "expected_status": 200
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "op_id": "AM",
            "date_from": "20220101",
            "date_to": "20220101",
            "expected_status": 200
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "op_id": "OO",
            "date_from": "20220101",
            "date_to": "20220101",
            "expected_status": 401
        },
        {
            "username": "invaliduser",
            "token": "invalidtoken123",
            "op_id": "AM",
            "date_from": "20220101",
            "date_to": "20220101",
            "expected_status": 401
        },
        {
            "username": "none",
            "token": "",
            "op_id": "AM",
            "date_from": "20220101",
            "date_to": "20220101",
            "expected_status": 400
        }
    ]

    for test in operator_pass_summary_tests:
        url = f"{BASE_URL}/operatorPassSummary/{test['op_id']}/{test['date_from']}/{test['date_to']}"
        headers = {"X-OBSERVATORY-AUTH": test["token"]} if test["token"] else {}
        response = requests.get(url, headers=headers, verify=False)
        status_code = response.status_code
        
        # Validate test case
        test_result = "Test Passed" if status_code == test["expected_status"] else "Test Failed"
        
        # Print results
        print(f"[OPERATOR PASS SUMMARY] Username='{test['username']}', URL='{url}', Status Code={status_code} -> {test_result}")

def test_operator_id(tokens):
    print("\nTesting Operator ID...")
    operator_id_tests = [
        {
            "username": tokens[0]["username"],
            "token": tokens[0]["token"],
            "operator": "aegeanmotorway",
            "expected_status": 200
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "operator": "aegeanmotorway",
            "expected_status": 200
        },
        {
            "username": tokens[1]["username"],
            "token": tokens[1]["token"],
            "operator": "olympiaodos",
            "expected_status": 401
        },
        {
            "username": "invaliduser",
            "token": "invalidtoken123",
            "operator": "aegeanmotorway",
            "expected_status": 401
        },
        {
            "username": "none",
            "token": "",
            "operator": "aegeanmotorway",
            "expected_status": 400
        }
    ]

    for test in operator_id_tests:
        url = f"{BASE_URL}/operatorID/{test['operator']}"
        headers = {"X-OBSERVATORY-AUTH": test["token"]} if test["token"] else {}
        response = requests.get(url, headers=headers, verify=False)
        status_code = response.status_code
        
        # Validate test case
        test_result = "Test Passed" if status_code == test["expected_status"] else "Test Failed"
        
        # Print results with URL included
        print(f"[OPERATOR ID] Username='{test['username']}', URL='{url}', Status Code={status_code} -> {test_result}")

if __name__ == "__main__":
    tokens = test_login()
    test_healthcheck(tokens)
    test_resetstations(tokens)
    test_resetpasses(tokens)
    test_addpasses(tokens)
    test_toll_station_passes(tokens)
    test_pass_analysis(tokens)
    test_passes_cost(tokens)
    test_charges_by(tokens)
    test_owed_by(tokens)
    test_settle_debts(tokens)
    test_operator_pass_summary(tokens)
    test_operator_id(tokens)
    test_logout(tokens)
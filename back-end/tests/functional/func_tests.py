import requests

BASE_URL = "http://localhost:9115/api"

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
    response = requests.get(healthcheck_url, headers=headers)
    return response.status_code, response.json()


def test_login_and_healthcheck():
    """
    Tests login, healthcheck, and logout functionality with various cases.
    """
    # Step 1: Login tests to get tokens
    login_tests = [
        {"username": "adminuser", "password": "adminpassword", "expected_status": 200},
        {"username": "aegeanmotorway", "password": "default_password", "expected_status": 200},
        {"username": "adminuser", "password": "", "expected_status": 400},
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
    
    print("\nTesting Healthcheck...")

    # Step 2: Healthcheck tests using the tokens from login
    healthcheck_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "expected_status": 200, "expected_body": "OK"},  # adminuser token
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "expected_status": 401, "expected_body": "failed"},  # aegeanmotorway token
        {"username": "invaliduser", "token": "invalidtoken123", "expected_status": 401, "expected_body": "failed"},  # Invalid token
        {"username": "none", "token": "", "expected_status": 401, "expected_body": "failed"}  # Empty token
    ]
    
    # Running healthcheck tests
    for test in healthcheck_tests:
        status_code, response_body = healthcheck(test["token"])
        body_status = response_body.get("status", "").lower()
        dbconnection = response_body.get("dbconnection", "unknown connection")
        test_result = "Test Passed" if status_code == test["expected_status"] and body_status == test["expected_body"].lower() else "Test Failed"
        print(f"Healthcheck with username='{test['username']}' -> Status: {status_code}, Body: {body_status} (Test Passed)" if test_result == "Test Passed" else f"Healthcheck with username='{test['username']}' -> Status: {status_code}, Body: {body_status} (Test Failed), Expected Body: {test['expected_body']}")
        
        if status_code != test["expected_status"] or body_status != test["expected_body"].lower():
            print(f"Expected Status: {test['expected_status']}, Expected Body: {test['expected_body']}")

    print("\nTesting Logout...")

    # Step 3: Logout tests using the tokens from login
    logout_tests = [
        {"username": tokens[0]["username"], "token": tokens[0]["token"], "expected_status": 200},
        {"username": tokens[1]["username"], "token": tokens[1]["token"], "expected_status": 200},
        {"username": "hello", "token": "hello123", "expected_status": 401},
        {"username": "none", "token": "", "expected_status": 400},
    ]
    
    # Running logout tests
    for test in logout_tests:
        status_code = logout(test["token"])
        test_result = "Test Passed" if status_code == test["expected_status"] else "Test Failed"
        print(f"Logout with username='{test['username']}' -> Status: {status_code} ({test_result})")
        
        if status_code != test["expected_status"]:
            print(f"Expected {test['expected_status']} but got {status_code}")


if __name__ == "__main__":
    test_login_and_healthcheck()

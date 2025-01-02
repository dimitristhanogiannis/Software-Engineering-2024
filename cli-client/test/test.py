import pytest
from click.testing import CliRunner
from your_module import cli  # Replace 'your_module' with the actual module name

# Use the CliRunner to simulate the CLI
@pytest.fixture
def runner():
    """Fixture to provide CliRunner"""
    return CliRunner()

def test_login(runner):
    """Test the login functionality"""
    # Simulate a login command
    result = runner.invoke(cli, ['login', '--username', 'adminuser', '--password', 'adminpassword'])

    # Check if the command was successful (check for 'Login successful' message)
    assert result.exit_code == 0
    assert "Login successful" in result.output

def test_logout(runner):
    """Test the logout functionality"""
    # First, login
    runner.invoke(cli, ['login', '--username', 'adminuser', '--password', 'adminpassword'])
    
    # Now, test the logout functionality
    result = runner.invoke(cli, ['logout'])

    # Check if the command was successful (check for 'Logout successful' message)
    assert result.exit_code == 0
    assert "Logout successful" in result.output

def test_healthcheck(runner):
    """Test the healthcheck functionality"""
    # Simulate a healthcheck command (assuming login is required)
    runner.invoke(cli, ['login', '--username', 'adminuser', '--password', 'adminpassword'])
    
    result = runner.invoke(cli, ['healthcheck'])

    # Check for success status code in the output
    assert result.exit_code == 0
    assert "Healthcheck" in result.output  # Check if healthcheck text is part of output

def test_tollstationpasses(runner):
    """Test the tollstationpasses functionality"""
    # Simulate a login
    runner.invoke(cli, ['login', '--username', 'adminuser', '--password', 'adminpassword'])

    # Test tollstationpasses command with valid parameters
    result = runner.invoke(cli, ['tollstationpasses', '--station', '1', '--from_date', '20240101', '--to_date', '20240102', '--format', 'json'])

    # Check if the command executed successfully
    assert result.exit_code == 0
    assert "{" in result.output  # If JSON is returned, check if output contains '{' (start of JSON)

def test_addpasses(runner):
    """Test the addpasses functionality"""
    # Simulate a login
    runner.invoke(cli, ['login', '--username', 'adminuser', '--password', 'adminpassword'])

    # Test addpasses command with a valid CSV file
    result = runner.invoke(cli, ['addpasses', '--source', 'path/to/your/file.csv'])

    # Check if the file upload was successful
    assert result.exit_code == 0
    assert "Passes uploaded successfully" in result.output

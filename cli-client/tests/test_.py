import sys
import pytest
from click.testing import CliRunner
# Add the cli-client directory to sys.path
sys.path.append('../cli-client')  # Adjust path as needed

from se2426 import cli

# Use the CliRunner to simulate the CLI
@pytest.fixture
def runner():
    """Fixture to provide CliRunner"""
    return CliRunner()

def test_login(runner):
    """Test the login functionality"""
    # Simulate a login command
    result = runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])

    runner.invoke(cli, ['logout']) 
    # Check if the command was successful (check for 'Login successful' message)
    assert result.exit_code == 0
    assert "Login successful" in result.output


def test_logout(runner):
    """Test the logout functionality"""
    # First, login
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])
    
    # Now, test the logout functionality
    result = runner.invoke(cli, ['logout'])

    # Check if the command was successful (check for 'Logout successful' message)
    assert result.exit_code == 0
    assert "Logout successful" in result.output

def test_healthcheck(runner):
    """Test the healthcheck functionality"""
    # Simulate a healthcheck command (assuming login is required)
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])
    
    result = runner.invoke(cli, ['healthcheck'])
    runner.invoke(cli, ['logout'])

    # Check for success status code in the output
    assert result.exit_code == 0
    assert "OK" in result.output  # Check if healthcheck text is part of output

def test_tollstationpasses_1(runner):
    """Test the tollstationpasses functionality"""
    # Simulate a login
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])

    # Test tollstationpasses command with valid parameters
    result = runner.invoke(cli, ['tollstationpasses', '--station', 'NAO38', '--from_date', '20220101', '--to_date', '20220114', '--format', 'csv'])
    runner.invoke(cli, ['logout'])

    # Check if the command executed successfully
    assert result.exit_code == 0
    assert 'stationID,' in result.output  # If JSON is returned, check if output contains '{' (start of JSON)



def test_chargesby_1(runner):
    """Test the chargesby command."""
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])

    result = runner.invoke(cli, ['chargesby', '--opid', 'NO', '--from_date', '20220101', '--to_date', '20220114', '--format', 'csv'])
    runner.invoke(cli, ['logout'])

    assert result.exit_code == 0
    assert 'tollOpID,' in result.output  


def test_passanalysis_1(runner):
    """Test the passanalysis command."""
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])

    result = runner.invoke(cli, ['passanalysis', '--stationop', 'NAO', '--tagop', 'NO', '--from_date', '20220101', '--to_date', '20220114', '--format', 'csv'])
    runner.invoke(cli, ['logout'])

    assert result.exit_code == 0
    assert 'stationOpID,' in result.output 

def test_passescost_1(runner):
    """Test the passescost command."""
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])

    result = runner.invoke(cli, ['passescost', '--stationop', 'NO', '--tagop', 'NAO', '--from_date', '20220101', '--to_date', '20220114', '--format', 'csv'])
    runner.invoke(cli, ['logout'])

    assert result.exit_code == 0
    assert 'tollOpID,' in result.output  



def test_tollstationpasses_2(runner):
    """Test the tollstationpasses functionality"""
    # Simulate a login
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])

    # Test tollstationpasses command with valid parameters
    result = runner.invoke(cli, ['tollstationpasses', '--station', 'NAO38', '--from_date', '20220101', '--to_date', '20220114', '--format', 'json'])
    runner.invoke(cli, ['logout'])

    # Check if the command executed successfully
    assert result.exit_code == 0
    assert '{' in result.output  # If JSON is returned, check if output contains '{' (start of JSON)



def test_chargesby_2(runner):
    """Test the chargesby command."""
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])

    result = runner.invoke(cli, ['chargesby', '--opid', 'NO', '--from_date', '20220101', '--to_date', '20220114', '--format', 'json'])
    runner.invoke(cli, ['logout'])

    assert result.exit_code == 0
    assert '{' in result.output  


def test_passanalysis_2(runner):
    """Test the passanalysis command."""
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])

    result = runner.invoke(cli, ['passanalysis', '--stationop', 'NAO', '--tagop', 'NO', '--from_date', '20220101', '--to_date', '20220114', '--format', 'json'])
    runner.invoke(cli, ['logout'])

    assert result.exit_code == 0
    assert '{' in result.output 


def test_passescost_2(runner):
    """Test the passescost command."""
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])

    result = runner.invoke(cli, ['passescost', '--stationop', 'NO', '--tagop', 'NAO', '--from_date', '20220101', '--to_date', '20220114', '--format', 'json'])
    runner.invoke(cli, ['logout'])

    assert result.exit_code == 0
    assert '{' in result.output  


def test_resetpasses(runner):
    """Test the resetpasses command."""
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])

    result = runner.invoke(cli, ['resetpasses'])
    runner.invoke(cli, ['logout'])
    
    assert result.exit_code == 0
    assert 'Pass data reset successfully' in result.output


def test_addpasses(runner):
    """Test the addpasses functionality"""
    # Simulate a login
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])

    # Test addpasses command with a valid CSV file
    result = runner.invoke(cli, ['addpasses', '--source', 'C:/Users/sotir/Desktop/github repos/softeng24-26/cli-client/passes-sample.csv'])
    runner.invoke(cli, ['logout'])
    # Check if the file upload was successful
    assert result.exit_code == 0
    assert "Passes uploaded successfully" in result.output


def test_resetstations(runner):
    """Test the resetstations command."""
    runner.invoke(cli, ['login', '--username', 'admin', '--password', 'freepasses4all'])

    result = runner.invoke(cli, ['resetstations'])
    runner.invoke(cli, ['logout'])
    assert result.exit_code == 0
    assert 'Toll station data reset successfully' in result.output
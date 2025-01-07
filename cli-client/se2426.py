#!/usr/bin/env python3


import click
import requests
import json
import os
from requests_toolbelt.multipart.encoder import MultipartEncoder
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

#BASE_URL = "https://softeng2426.hopto.org:9115/api"
BASE_URL = "https://localhost:9115/api"
TOKEN_FILE = os.path.join(os.path.expanduser("~"), ".toll_cli_token")

class Session:
    def __init__(self):
        self.token = self._load_token()

    def _load_token(self):
        """Load token from file if it exists"""
        try:
            if os.path.exists(TOKEN_FILE):
                with open(TOKEN_FILE, 'r') as f:
                    token = f.read().strip()
                    return token
        except Exception as e:
            pass
        return None

    def set_token(self, token):
        """Save token to file"""
        self.token = token
        try:
            if token is None:
                if os.path.exists(TOKEN_FILE):
                    os.remove(TOKEN_FILE)
            else:
                with open(TOKEN_FILE, 'w') as f:
                    f.write(token)
        except Exception as e:
            pass

    def get_token(self):
        return self.token


# Create a global session object
session = Session()


@click.group()
@click.pass_context
def cli(ctx):
    """CLI for Toll Interoperability System."""
    if ctx.obj is None:
        ctx.obj = session

@click.group(invoke_without_command=True)
@click.option("--addpasses", is_flag=True, help="Upload new passes from a CSV file.")
@click.option("--source", type=click.Path(exists=True), help="Path to CSV file (required if using --addpasses).")
@click.pass_context
def admin(ctx, addpasses, source):
    """Admin commands."""
    if ctx.obj is None:
        ctx.obj = session  # Ensure session is available for commands under 'admin'

    # Handle the --addpasses flag
    if addpasses:
        if not source:
            click.echo("Error: --source must be specified when using --addpasses.")
            ctx.exit(1)
        # Call the addpasses logic
        endpoint = "admin/addpasses"
        try:
            with open(source, "rb") as csv_file:
                m = MultipartEncoder(
                    fields={
                        'file': ('passes-sample.csv', csv_file, 'text/csv')
                    }
                )
                headers = {
                    "X-OBSERVATORY-AUTH": ctx.obj.get_token(),
                    "Content-Type": m.content_type  # Correct Content-Type for multipart form data
                }
                click.echo(f"Uploading file: {source}")
                response = requests.post(f"{BASE_URL}/{endpoint}", headers=headers, data=m, verify=False)

                if response.status_code == 200:
                    click.echo("Passes uploaded successfully.")
                else:
                    click.echo(f"Upload failed: {response.status_code}, {response.text}")
        except Exception as e:
            click.echo(f"Error: {str(e)}")
        ctx.exit(0)

    # Show help if no command is provided
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


"""@click.group()
@click.pass_context
def admin(ctx):
    
    if ctx.obj is None:
        ctx.obj = session  # Ensure session is available for commands under 'admin'
"""
def authenticated_request(endpoint, method="GET", data=None, files=None, ctx=None):
    
    if ctx is None:
        click.echo("Error: Context not provided")
        return None
        
    token = ctx.obj.get_token()
    if not token:
        click.echo("Error: You are not logged in. Please log in first.")
        return None
        
    headers = {"X-OBSERVATORY-AUTH": token}
    url = f"{BASE_URL}/{endpoint}"
    try:
        response = requests.request(method, url, headers=headers, json=data, files=files, verify=False)
        return response
    except requests.RequestException as e:
        click.echo(f"Request failed: {str(e)}")
        return None


@click.command()
@click.option("--username", required=True, help="Username")
@click.option("--passw", required=True, help="Password")
@click.pass_context
def login(ctx, username, passw):
    """Login to the system."""
    url = f"{BASE_URL}/login"
    data = {"username": username, "password": passw}
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    
    try:
        response = requests.post(url, data=data, headers=headers, verify=False)
        
        if response.status_code == 200:
            token = response.json().get("token")
            ctx.obj.set_token(token)
            click.echo("Login successful. Token saved.")
        else:
            click.echo(f"Login failed: {response.status_code}, {response.text}")
    except requests.RequestException as e:
        click.echo(f"Login request failed: {str(e)}")


@click.command()
@click.pass_context
def logout(ctx):
    """Logout from the system."""
    token = ctx.obj.get_token()
    if not token:
        click.echo("You are not logged in.")
        return

    url = f"{BASE_URL}/logout"
    headers = {"X-OBSERVATORY-AUTH": token}
    response = requests.post(url, headers=headers, verify=False)

    if response.status_code == 200:
        ctx.obj.set_token(None)
        click.echo("Logout successful.")
    else:
        click.echo(f"Logout failed: {response.status_code}, {response.text}")

import csv
import io

@click.command()
@click.pass_context
def healthcheck(ctx):
    response = authenticated_request("admin/healthcheck?format=csv", ctx=ctx)
    
    if response and response.status_code == 200:
        # Try to parse as CSV if the response is a valid CSV string
        try:
            # Attempt to parse the CSV response text
            csv_file = io.StringIO(response.text)
            reader = csv.reader(csv_file)
            for row in reader:
                click.echo(','.join(row))  # Print each row as CSV
        except Exception as e:
            # If CSV parsing fails, print the raw response (this could happen if the server doesn't return CSV)
            click.echo(f"Failed to parse CSV: {str(e)}")
            click.echo(response.text)  # If it's not CSV, print it raw
    elif response:
        click.echo(f"Healthcheck failed: {response.status_code}, {response.text}")

"""@click.command()
@click.pass_context
def healthcheck(ctx):
    response = authenticated_request("admin/healthcheck", ctx=ctx)
    if response and response.status_code == 200:
        click.echo(response.text) 
    elif response:
        click.echo(f"Healthcheck failed: {response.status_code}, {response.text}")

"""

@click.command()
@click.option("--station", required=True, help="Station ID")
@click.option("--from", "from_date", required=True, help="Start date (YYYYMMDD)")
@click.option("--to", "to_date", required=True, help="End date (YYYYMMDD)")
@click.option("--format", default="csv", type=click.Choice(["csv", "json"]), help="Output format")
@click.pass_context
def tollstationpasses(ctx, station, from_date, to_date, format):
    """Retrieve toll station passes."""
    endpoint = f"tollStationPasses/{station}/{from_date}/{to_date}?format={format}"
    response = authenticated_request(endpoint, ctx=ctx)
    if response and response.status_code == 200:
        if format == "json":
            click.echo(json.dumps(response.json(), indent=4))
        else:
            click.echo(response.text)
    elif response:
        click.echo(f"Error: {response.status_code}, {response.text}")


@click.command()
@click.option("--stationop", required=True, help="Station operator ID")
@click.option("--tagop", required=True, help="Tag operator ID")
@click.option("--from", "from_date", required=True, help="Start date (YYYYMMDD)")
@click.option("--to", "to_date", required=True, help="End date (YYYYMMDD)")
@click.option("--format", default="csv", type=click.Choice(["csv", "json"]), help="Output format")
@click.pass_context
def passanalysis(ctx, stationop, tagop, from_date, to_date, format):
    """Analyze passes between station and tag operators."""
    endpoint = f"passAnalysis/{stationop}/{tagop}/{from_date}/{to_date}?format={format}"
    response = authenticated_request(endpoint, ctx=ctx)
    if response and response.status_code == 200:
        if format == "json":
            click.echo(json.dumps(response.json(), indent=4))
        else:
            click.echo(response.text)
    elif response:
        click.echo(f"Error: {response.status_code}, {response.text}")


@click.command()
@click.option("--stationop", required=True, help="Station operator ID")
@click.option("--tagop", required=True, help="Tag operator ID")
@click.option("--from", "from_date", required=True, help="Start date (YYYYMMDD)")
@click.option("--to", "to_date", required=True, help="End date (YYYYMMDD)")
@click.option("--format", default="csv", type=click.Choice(["csv", "json"]), help="Output format")
@click.pass_context
def passescost(ctx, stationop, tagop, from_date, to_date, format):
    """Retrieve pass cost between operators."""
    endpoint = f"passesCost/{stationop}/{tagop}/{from_date}/{to_date}?format={format}"
    response = authenticated_request(endpoint, ctx=ctx)
    if response and response.status_code == 200:
        if format == "json":
            click.echo(json.dumps(response.json(), indent=4))
        else:
            click.echo(response.text)
    elif response:
        click.echo(f"Error: {response.status_code}, {response.text}")


@click.command()
@click.option("--opid", required=True, help="Operator ID")
@click.option("--from", "from_date", required=True, help="Start date (YYYYMMDD)")
@click.option("--to", "to_date", required=True, help="End date (YYYYMMDD)")
@click.option("--format", default="csv", type=click.Choice(["csv", "json"]), help="Output format")
@click.pass_context
def chargesby(ctx, opid, from_date, to_date, format):
    """Retrieve charges by operator."""
    endpoint = f"chargesBy/{opid}/{from_date}/{to_date}?format={format}"
    response = authenticated_request(endpoint, ctx=ctx)
    if response and response.status_code == 200:
        if format == "json":
            click.echo(json.dumps(response.json(), indent=4))
        else:
            click.echo(response.text)
    elif response:
        click.echo(f"Error: {response.status_code}, {response.text}")


@click.pass_context
def addpasses(ctx, source):
    """Upload new passes from a CSV file."""
    endpoint = "admin/addpasses"
    try:
        with open(source, "rb") as csv_file:
            m = MultipartEncoder(
                fields={
                    'file': ('passes-sample.csv', csv_file, 'text/csv')
                }
            )
            headers = {
                "X-OBSERVATORY-AUTH": ctx.obj.get_token(),
                "Content-Type": m.content_type  # Correct Content-Type for multipart form data
            }
            click.echo(f"Uploading file: {source}")
            response = requests.post(f"{BASE_URL}/{endpoint}", headers=headers, data=m, verify=False)

            if response.status_code == 200:
                click.echo("Passes uploaded successfully.")
            else:
                click.echo(f"Upload failed: {response.status_code}, {response.text}")
    except Exception as e:
        click.echo(f"Error: {str(e)}")



"""@click.command()
@click.option("--source", required=True, type=click.Path(exists=True), help="Path to CSV file")
@click.pass_context
def addpasses(ctx, source):
    
    endpoint = "admin/addpasses"
    try:
        with open(source, "rb") as csv_file:
            m = MultipartEncoder(
                fields={
                    'file': ('passes-sample.csv', csv_file, 'text/csv')
                }
            )
            headers = {
                "X-OBSERVATORY-AUTH": ctx.obj.get_token(),
                "Content-Type": m.content_type  # Correct Content-Type for multipart form data
            }
            click.echo(f"Uploading file: {source}")
            response = requests.post(f"{BASE_URL}/{endpoint}", headers=headers, data=m, verify=False)

            if response.status_code == 200:
                click.echo("Passes uploaded successfully.")
            else:
                click.echo(f"Upload failed: {response.status_code}, {response.text}")
    except Exception as e:
        click.echo(f"Error: {str(e)}")"""


@click.command()
@click.pass_context
def resetpasses(ctx):
    """Reset all pass data in the system."""
    response = authenticated_request("admin/resetpasses", method="POST", ctx=ctx)
    if response and response.status_code == 200:
        click.echo("Pass data reset successfully.")
    elif response:
        click.echo(f"Reset failed: {response.status_code}, {response.text}")


@click.command()
@click.pass_context
def resetstations(ctx):
    """Reset all toll station data in the system."""
    response = authenticated_request("admin/resetstations", method="POST", ctx=ctx)
    if response and response.status_code == 200:
        click.echo("Toll station data reset successfully.")
    elif response:
        click.echo(f"Reset failed: {response.status_code}, {response.text}")


@click.command()
@click.option("--username", required=True, help="Username")
@click.option("--passw", required=True, help="New password")
@click.pass_context
def usermod(ctx, username, passw):
    """Create new user or change password."""
    data = {"username": username, "password": passw}
    response = authenticated_request("admin/usermod", method="POST", data=data, ctx=ctx)
    
    if response and response.status_code == 200:
        click.echo("success")
    elif response:
        click.echo(f"error: {response.status_code}, {response.text}")


@click.command()
@click.pass_context
def users(ctx):
    """List all users."""
    response = authenticated_request("admin/users", ctx=ctx)
    
    if response and response.status_code == 200:
        users_list = response.json()
        for user in users_list:
            click.echo(user['username'])
    elif response:
        click.echo(f"Error fetching users: {response.status_code}, {response.text}")

# Add the 'addpasses' command under the 'admin' group
"""admin.add_command(addpasses)"""

# Register the 'admin' group in the main CLI group
cli.add_command(admin)
# Register all commands
cli.add_command(login)
cli.add_command(logout)
cli.add_command(healthcheck)
cli.add_command(tollstationpasses)
cli.add_command(passanalysis)
cli.add_command(passescost)
cli.add_command(chargesby)
"""cli.add_command(addpasses)"""
cli.add_command(resetstations)
cli.add_command(resetpasses)
cli.add_command(usermod)
cli.add_command(users)


if __name__ == "__main__":
    cli()

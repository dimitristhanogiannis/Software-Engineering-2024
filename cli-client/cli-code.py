import click
import requests
import json

BASE_URL = "http://localhost:9115/api"


class Session:
    def __init__(self):
        self.token = None

    def set_token(self, token):
        self.token = token

    def get_token(self):
        return self.token


# Create a global session object
session = Session()


@click.group()
@click.pass_context
def cli(ctx):
    """CLI for Toll Interoperability System."""
    ctx.obj = session  # Pass session object to all commands


def authenticated_request(endpoint, method="GET", data=None, files=None, ctx=None):
    """Send an authenticated HTTP request."""
    token = ctx.obj.get_token()  # Get the token from the session object
    if not token:
        click.echo("Error: You are not logged in. Please log in first.")
        return None
    headers = {"X-OBSERVATORY-AUTH": token}
    url = f"{BASE_URL}/{endpoint}"
    response = requests.request(method, url, headers=headers, json=data, files=files)
    return response


# Authentication Commands
@click.command()
@click.option("--username", required=True, help="Username")
@click.option("--password", required=True, help="Password")
@click.pass_obj
def login(session, username, password):
    """Login to the system."""
    url = f"{BASE_URL}/login"
    data = {"username": username, "password": password}
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    response = requests.post(url, data=data, headers=headers)

    if response.status_code == 200:
        token = response.json().get("token")
        session.set_token(token)  # Save the token in the session
        click.echo(f"Login successful. Token: {token}")
    else:
        click.echo(f"Login failed: {response.status_code}, {response.text}")


@click.command()
def logout(ctx):
    """Logout from the system."""
    token = ctx.obj.get_token()
    if not token:
        click.echo("You are not logged in.")
        return

    url = f"{BASE_URL}/logout"
    headers = {"X-OBSERVATORY-AUTH": token}
    response = requests.post(url, headers=headers)

    if response.status_code == 200:
        ctx.obj.set_token(None)  # Clear the token in the session
        click.echo("Logout successful.")
    else:
        click.echo(f"Logout failed: {response.status_code}, {response.text}")


# Endpoint Commands
@click.command()
@click.pass_context
def healthcheck(ctx):
    """Perform system health check."""
    click.echo(f"Debug: Current TOKEN = {ctx.obj.get_token()}")  # Debugging output
    response = authenticated_request("admin/healthcheck", ctx=ctx)
    if response is None:
        return  # Stop execution if no response
    if response.status_code == 200:
        click.echo(json.dumps(response.json(), indent=4))
    else:
        click.echo(f"Healthcheck failed: {response.status_code}, {response.text}")


@click.command()
@click.option("--station", required=True, help="Station ID")
@click.option("--from_date", required=True, help="Start date (YYYYMMDD)")
@click.option("--to_date", required=True, help="End date (YYYYMMDD)")
@click.option("--format", default="csv", type=click.Choice(["csv", "json"]), help="Output format")
@click.pass_context
def tollstationpasses(ctx, station, from_date, to_date, format):
    """Retrieve toll station passes."""
    endpoint = f"tollStationPasses/{station}/{from_date}/{to_date}?format={format}"
    response = authenticated_request(endpoint, ctx=ctx)
    if response.status_code == 200:
        if format == "json":
            click.echo(json.dumps(response.json(), indent=4))
        else:
            click.echo(response.text)
    else:
        click.echo(f"Error: {response.status_code}, {response.text}")


@click.command()
@click.option("--stationop", required=True, help="Station operator ID")
@click.option("--tagop", required=True, help="Tag operator ID")
@click.option("--from_date", required=True, help="Start date (YYYYMMDD)")
@click.option("--to_date", required=True, help="End date (YYYYMMDD)")
@click.option("--format", default="csv", type=click.Choice(["csv", "json"]), help="Output format")
@click.pass_context
def passanalysis(ctx, stationop, tagop, from_date, to_date, format):
    """Analyze passes between station and tag operators."""
    endpoint = f"passAnalysis/{stationop}/{tagop}/{from_date}/{to_date}?format={format}"
    response = authenticated_request(endpoint, ctx=ctx)
    if response.status_code == 200:
        if format == "json":
            click.echo(json.dumps(response.json(), indent=4))
        else:
            click.echo(response.text)
    else:
        click.echo(f"Error: {response.status_code}, {response.text}")


@click.command()
@click.option("--stationop", required=True, help="Station operator ID")
@click.option("--tagop", required=True, help="Tag operator ID")
@click.option("--from_date", required=True, help="Start date (YYYYMMDD)")
@click.option("--to_date", required=True, help="End date (YYYYMMDD)")
@click.option("--format", default="csv", type=click.Choice(["csv", "json"]), help="Output format")
@click.pass_context
def passescost(ctx, stationop, tagop, from_date, to_date, format):
    """Retrieve pass cost between operators."""
    endpoint = f"passesCost/{stationop}/{tagop}/{from_date}/{to_date}?format={format}"
    response = authenticated_request(endpoint, ctx=ctx)
    if response.status_code == 200:
        if format == "json":
            click.echo(json.dumps(response.json(), indent=4))
        else:
            click.echo(response.text)
    else:
        click.echo(f"Error: {response.status_code}, {response.text}")


@click.command()
@click.option("--opid", required=True, help="Operator ID")
@click.option("--from_date", required=True, help="Start date (YYYYMMDD)")
@click.option("--to_date", required=True, help="End date (YYYYMMDD)")
@click.option("--format", default="csv", type=click.Choice(["csv", "json"]), help="Output format")
@click.pass_context
def chargesby(ctx, opid, from_date, to_date, format):
    """Retrieve charges by operator."""
    endpoint = f"chargesBy/{opid}/{from_date}/{to_date}?format={format}"
    response = authenticated_request(endpoint, ctx=ctx)
    if response.status_code == 200:
        if format == "json":
            click.echo(json.dumps(response.json(), indent=4))
        else:
            click.echo(response.text)
    else:
        click.echo(f"Error: {response.status_code}, {response.text}")


@click.command()
@click.option("--source", required=True, type=click.Path(exists=True), help="Path to CSV file")
@click.pass_context
def addpasses(ctx, source):
    """Upload new passes from a CSV file."""
    endpoint = "admin/addpasses"
    headers = {"X-OBSERVATORY-AUTH": ctx.obj.get_token()}
    with open(source, "rb") as csv_file:
        files = {"file": ("passes.csv", csv_file, "text/csv")}
        response = requests.post(f"{BASE_URL}/{endpoint}", headers=headers, files=files)
    if response.status_code == 200:
        click.echo("Passes uploaded successfully.")
    else:
        click.echo(f"Upload failed: {response.status_code}, {response.text}")


@click.command()
def resetpasses(ctx):
    """Reset all pass data in the system."""
    endpoint = "admin/resetpasses"
    response = authenticated_request(endpoint, method="POST", ctx=ctx)
    if response.status_code == 200:
        click.echo("Pass data reset successfully.")
    else:
        click.echo(f"Reset failed: {response.status_code}, {response.text}")


@click.command()
def resetstations(ctx):
    """Reset all toll station data in the system."""
    endpoint = "admin/resetstations"
    response = authenticated_request(endpoint, method="POST", ctx=ctx)
    if response.status_code == 200:
        click.echo("Toll station data reset successfully.")
    else:
        click.echo(f"Reset failed: {response.status_code}, {response.text}")


@click.command()
@click.option("--username", required=True, help="Username")
@click.option("--passw", required=True, help="New password")
@click.pass_context
def usermod(ctx, username, passw):
    """Create new user or change password."""
    url = f"{BASE_URL}/admin/usermod"
    data = {"username": username, "password": passw}
    headers = {"X-OBSERVATORY-AUTH": ctx.obj.get_token()}
    response = requests.post(url, json=data, headers=headers)

    if response.status_code == 200:
        click.echo("success")
    else:
        click.echo(f"error: {response.status_code}, {response.text}")


@click.command()
@click.pass_context
def users(ctx):
    """List all users."""
    url = f"{BASE_URL}/admin/users"
    headers = {"X-OBSERVATORY-AUTH": ctx.obj.get_token()}
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        users_list = response.json()
        for user in users_list:
            click.echo(user['username'])
    else:
        click.echo(f"Error fetching users: {response.status_code}, {response.text}")


cli.add_command(login)
cli.add_command(logout)
cli.add_command(healthcheck)
cli.add_command(tollstationpasses)
cli.add_command(passanalysis)
cli.add_command(passescost)
cli.add_command(chargesby)
cli.add_command(addpasses)
cli.add_command(resetstations)
cli.add_command(resetpasses)
cli.add_command(usermod)
cli.add_command(users)

if __name__ == "__main__":
    cli()

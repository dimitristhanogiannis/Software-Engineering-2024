import click
import requests
import json

BASE_URL = "http://localhost:9115/api"
TOKEN = None  # Global token for authentication


def authenticated_request(endpoint, method="GET", data=None, files=None):
    """Send an authenticated HTTP request."""
    global TOKEN
    if not TOKEN:
        click.echo("Error: You are not logged in. Please log in first.")
        return None
    headers = {"X-OBSERVATORY-AUTH": TOKEN}
    url = f"{BASE_URL}/{endpoint}"
    response = requests.request(method, url, headers=headers, json=data, files=files)
    return response



@click.group()
def cli():
    """CLI for Toll Interoperability System."""
    pass


# Authentication Commands
@click.command()
@click.option("--username", required=True, help="Username")
@click.option("--password", required=True, help="Password")
def login(username, password):
    """Login to the system."""
    global TOKEN
    url = f"{BASE_URL}/login"
    data = {"username": username, "password": password}
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    response = requests.post(url, data=data, headers=headers)

    if response.status_code == 200:
        TOKEN = response.json().get("token")
        click.echo(f"Login successful. Token: {TOKEN}")
    else:
        click.echo(f"Login failed: {response.status_code}, {response.text}")


@click.command()
def logout():
    """Logout from the system."""
    global TOKEN
    if not TOKEN:
        click.echo("You are not logged in.")
        return

    url = f"{BASE_URL}/logout"
    headers = {"X-OBSERVATORY-AUTH": TOKEN}
    response = requests.post(url, headers=headers)

    if response.status_code == 200:
        TOKEN = None
        click.echo("Logout successful.")
    else:
        click.echo(f"Logout failed: {response.status_code}, {response.text}")


# Endpoint Commands
@click.command()
def healthcheck():
    """Perform system health check."""
    response = authenticated_request("admin/healthcheck")
    if response.status_code == 200:
        click.echo(json.dumps(response.json(), indent=4))
    else:
        click.echo(f"Healthcheck failed: {response.status_code}, {response.text}")


@click.command()
@click.option("--station", required=True, help="Station ID")
@click.option("--from_date", required=True, help="Start date (YYYYMMDD)")
@click.option("--to_date", required=True, help="End date (YYYYMMDD)")
@click.option("--format", default="csv", type=click.Choice(["csv", "json"]), help="Output format")
def tollstationpasses(station, from_date, to_date, format):
    """Retrieve toll station passes."""
    endpoint = f"tollStationPasses/{station}/{from_date}/{to_date}?format={format}"
    response = authenticated_request(endpoint)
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
def passanalysis(stationop, tagop, from_date, to_date, format):
    """Analyze passes between station and tag operators."""
    endpoint = f"passAnalysis/{stationop}/{tagop}/{from_date}/{to_date}?format={format}"
    response = authenticated_request(endpoint)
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
def passescost(stationop, tagop, from_date, to_date, format):
    """Retrieve pass cost between operators."""
    endpoint = f"passesCost/{stationop}/{tagop}/{from_date}/{to_date}?format={format}"
    response = authenticated_request(endpoint)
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
def chargesby(opid, from_date, to_date, format):
    """Retrieve charges by operator."""
    endpoint = f"chargesBy/{opid}/{from_date}/{to_date}?format={format}"
    response = authenticated_request(endpoint)
    if response.status_code == 200:
        if format == "json":
            click.echo(json.dumps(response.json(), indent=4))
        else:
            click.echo(response.text)
    else:
        click.echo(f"Error: {response.status_code}, {response.text}")


@click.command()
@click.option("--source", required=True, type=click.Path(exists=True), help="Path to CSV file")
def addpasses(source):
    """Upload new passes from a CSV file."""
    endpoint = "admin/addpasses"
    headers = {"X-OBSERVATORY-AUTH": TOKEN}
    with open(source, "rb") as csv_file:
        files = {"file": ("passes.csv", csv_file, "text/csv")}
        response = requests.post(f"{BASE_URL}/{endpoint}", headers=headers, files=files)
    if response.status_code == 200:
        click.echo("Passes uploaded successfully.")
    else:
        click.echo(f"Upload failed: {response.status_code}, {response.text}")


@click.command()
def resetpasses():
    """Reset all pass data in the system."""
    endpoint = "admin/resetpasses"
    response = authenticated_request(endpoint, method="POST")
    if response.status_code == 200:
        click.echo("Pass data reset successfully.")
    else:
        click.echo(f"Reset failed: {response.status_code}, {response.text}")

@click.command()
def resetstations():
    """Reset all toll station data in the system."""
    endpoint = "admin/resetstations"
    response = authenticated_request(endpoint, method="POST")
    if response.status_code == 200:
        click.echo("Toll station data reset successfully.")
    else:
        click.echo(f"Reset failed: {response.status_code}, {response.text}")

@click.command()
@click.option("--username", required=True, help="Όνομα χρήστη")
@click.option("--passw", required=True, help="Νέος κωδικός πρόσβασης")
def usermod(username, passw):
    """Δημιουργία νέου χρήστη ή αλλαγή του κωδικού πρόσβασης."""
    url = f"{BASE_URL}/admin/usermod"
    data = {"username": username, "password": passw}
    headers = {"X-OBSERVATORY-AUTH": TOKEN}
    response = requests.post(url, json=data, headers=headers)

    if response.status_code == 200:
        click.echo("success")
    else:
        click.echo(f"error: {response.status_code}, {response.text}")


@click.command()
def users():
    """Εμφάνιση λίστας χρηστών."""
    url = f"{BASE_URL}/admin/users"
    headers = {"X-OBSERVATORY-AUTH": TOKEN}
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        users_list = response.json()
        for user in users_list:
            click.echo(user['username'])  # Εμφανίζει κάθε όνομα χρήστη
    else:
        click.echo(f"Error fetching users: {response.status_code}, {response.text}")


@click.command()
@click.option("--source", required=True, type=click.Path(exists=True), help="Διαδρομή προς το αρχείο CSV")
def addpasses(source):
    """Προσθήκη νέων διελεύσεων από αρχείο CSV."""
    endpoint = "admin/addpasses"
    headers = {"X-OBSERVATORY-AUTH": TOKEN}
    with open(source, "rb") as csv_file:
        files = {"file": ("passes.csv", csv_file, "text/csv")}
        response = requests.post(f"{BASE_URL}/{endpoint}", headers=headers, files=files)

    if response.status_code == 200:
        click.echo("Passes uploaded successfully.")
    else:
        click.echo(f"Upload failed: {response.status_code}, {response.text}")


cli.add_command(usermod)
cli.add_command(users)
cli.add_command(addpasses)


# Add resetstations to the CLI group
cli.add_command(resetstations)

# Add resetpasses to the CLI group
cli.add_command(resetpasses)


# Add commands to the CLI group
cli.add_command(login)
cli.add_command(logout)
cli.add_command(healthcheck)
cli.add_command(tollstationpasses)
cli.add_command(passanalysis)
cli.add_command(passescost)
cli.add_command(chargesby)
cli.add_command(addpasses)

if __name__ == "__main__":
    cli()

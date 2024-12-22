import csv
import pymysql

# Database connection details
db_user = 'root'
db_password = 'dimitris1234'
db_host = 'localhost'
db_name = 'testdb'

# Connect to the MySQL database
connection = pymysql.connect(
    host=db_host,
    user=db_user,
    password=db_password,
    database=db_name
)

cursor = connection.cursor()

# Path to your CSV file
csv_file = "path/to/your/file.csv"

# Read the CSV file and insert data into the table
with open(csv_file, 'r') as file:
    csv_data = csv.reader(file)
    next(csv_data)  # Skip the header row

    for row in csv_data:
        cursor.execute(
            "INSERT INTO users (id, username, email) VALUES (%s, %s, %s)",
            row
        )

# Commit the changes and close the connection
connection.commit()
cursor.close()
connection.close()

print("Data imported successfully!")

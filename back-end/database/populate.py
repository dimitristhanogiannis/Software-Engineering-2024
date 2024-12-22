import csv
import pymysql

# Database connection details
db_user = 'root'
db_password = 'dimitris1234'
db_host = 'localhost'
db_name = 'soft_eng_tolls'

# Connect to the MySQL database
connection = pymysql.connect(
    host=db_host,
    user=db_user,
    password=db_password,
    database=db_name
)

cursor = connection.cursor()

try:
    # === Load Toll Data ===
    toll_csv_file = "./tollstations2024.csv"  # Replace with the actual path to your Toll CSV file
    with open(toll_csv_file, 'r', encoding='utf-8') as toll_file:
        csv_data = csv.reader(toll_file)
        next(csv_data)  # Skip the header row

        for row in csv_data:
            try:
                cursor.execute("""
                    INSERT INTO toll (
                        toll_operator_id, operator_name, toll_id, toll_name, PM, locality, road, lat, longitude, toll_email,
                        Price1, Price2, Price3, Price4
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8],
                    row[9], row[10], row[11], row[12], row[13]
                ))
            except pymysql.err.IntegrityError as e:
                print(f"Skipped duplicate entry in Toll table: {row[3]} - {e}")

    # === Load Pass Data ===
    pass_csv_file = "./passes-sample.csv"  # Replace with the actual path to your Pass CSV file
    with open(pass_csv_file, 'r', encoding='utf-8') as pass_file:
        csv_data = csv.reader(pass_file)
        next(csv_data)  # Skip the header row

        for row in csv_data:
            try:
                cursor.execute("""
                    INSERT INTO pass (
                        timestmp, toll_id, tag_ref, tag_operator_id, charge
                    ) VALUES (%s, %s, %s, %s, %s)
                """, (row[0], row[1], row[2], row[3], row[4]))
            except pymysql.err.IntegrityError as e:
                print(f"Skipped duplicate entry in Pass table: {row[1]} - {e}")

    # Commit the changes
    connection.commit()
finally:
    # Close the cursor and connection at the end
    cursor.close()
    connection.close()

print("Data imported successfully!")

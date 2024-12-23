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

def insert_tag(cursor, tag_ref, tag_operator_id):
    """Insert a tag if it doesn't exist"""
    try:
        cursor.execute("""
            INSERT IGNORE INTO tag (tag_ref, balance, tag_operator_id)
            VALUES (%s, %s, %s)
        """, (tag_ref, 0.00, tag_operator_id))
    except pymysql.err.IntegrityError as e:
        print(f"Error inserting tag {tag_ref}: {e}")

try:
    # === First Pass: Create Tags ===
    print("Creating tags...")
    pass_csv_file = "./passes-sample.csv"
    with open(pass_csv_file, 'r', encoding='utf-8') as pass_file:
        csv_data = csv.reader(pass_file)
        next(csv_data)  # Skip the header row
        
        # Collect unique tags
        for row in csv_data:
            tag_ref = row[2]
            tag_operator_id = row[3]
            insert_tag(cursor, tag_ref, tag_operator_id)
    
    connection.commit()
    
    # === Load Toll Data ===
    print("Importing toll data...")
    toll_csv_file = "./tollstations2024.csv"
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

    connection.commit()

    # === Load Pass Data ===
    print("Importing pass data...")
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
                print(f"Error inserting pass: {e}")

    # Commit the changes
    connection.commit()
    print("Data imported successfully!")

except Exception as e:
    print(f"An error occurred: {e}")
    connection.rollback()

finally:
    # Close the cursor and connection at the end
    cursor.close()
    connection.close()

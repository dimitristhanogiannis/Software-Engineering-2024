#Εδω θα υλοποιήσουμε όλες τις συναρτήσεις που χρειάζονται τα endpoints για να λειτουργήσουν
from flask import jsonify, request
from app import db
from app.models import User, Toll, Tag, Pass, Admin, TollBelongsToOperator, Operator, OperatorDelinquency
import traceback
import jwt
import datetime
from sqlalchemy.exc import SQLAlchemyError
import sqlalchemy
import csv
from sqlalchemy import and_, or_, func
from sqlalchemy import text
import pymysql
import re



# Secret key for encoding/decoding JWT tokens
SECRET_KEY = "softeng2426"

# Token blacklist for invalidation
token_blacklist = set()

def invalidate_token(token):
    """
    Add the given token to the blacklist.
    """
    token_blacklist.add(token)

def is_token_invalidated(token):
    """
    Check if the token is in the blacklist.
    """
    return token in token_blacklist

def generate_token(user_id):
    """
    Generates a JWT token for the given user_id.
    """
    try:
        payload = {
            "user_id": user_id,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=24)  # Token expires in 24 hours
        }
        token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
        return token
    except Exception as e:
        traceback.print_exc()
        raise

def decode_token(token):
    """
    Decodes the JWT token and returns the user_id.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload["user_id"]
    except jwt.ExpiredSignatureError:
        return {"message": "Token has expired"}, 401
    except jwt.InvalidTokenError:
        return {"message": "Invalid token"}, 401
    



def authenticate():
    """
    Authenticates requests using JWT tokens from the X-OBSERVATORY-AUTH header.
    Returns the authenticated user's ID on success, or an error response tuple on failure.
    """
    try:
        # Get token from the custom header
        token = request.headers.get("X-OBSERVATORY-AUTH")
        
        # Check if token exists
        if not token:
            return {"message": "X-OBSERVATORY-AUTH header is missing"}, 401
        
        # Check if the token is blacklisted
        if is_token_invalidated(token):
            return {"message": "Token has been invalidated"}, 401
        
        # Verify and decode the token
        user_id = decode_token(token)
        
        # If decode_token returned an error response
        if isinstance(user_id, tuple):
            return user_id
        
        # Success case - return user info
        return {
            "user_id": user_id,
            "status": "authenticated"
        }

    except Exception as e:
        return {"message": f"Authentication error: {str(e)}"}, 500
    


def get_operator_user_id(op_id):
    """
    Maps the operator ID (OpID) from the CSV file to the corresponding user ID in the database.

    Args:
        op_id (str): The operator ID from the CSV file.

    Returns:
        int: The user ID associated with the operator, or raises an exception if not found.
    """
    try:
        operator = Operator.query.filter_by(operator_id=op_id).first()
        if operator:
            return operator.user_id
        else:
            raise ValueError(f"No user found for OpID: {op_id}")
    except Exception as e:
        raise ValueError(f"Error retrieving user ID for OpID {op_id}: {str(e)}")

def login_service(posted_data):
    try:
        # Extract username and password
        username = posted_data.get('username')
        password = posted_data.get('password')

        # Validate input parameters
        if not username or not password:
            return {'message': 'Username and password are required'}, 400

        # Query user using SQLAlchemy model
        print(str(User.query.filter_by(username=username).statement))
        user = User.query.filter_by(username=username).first()

        if user and user.password == password:
            # Generate JWT token
            token = generate_token(user.user_id)
            return {"token": token}, 200
        else:
            return {'message': 'Invalid credentials'}, 401

    except Exception as e:
        traceback.print_exc()
        return {
            'message': 'An internal server error occurred',
            'error': str(e)
        }, 500


def logout_service(auth_header):
    try:
        if not auth_header:
            return {"message": "Missing authentication header"}, 401

        # Check if the token is empty
        token = auth_header.strip()  # Strip any surrounding whitespaces
        if not token:
            return {"message": "Empty token provided"}, 400  # Return 400 for empty token

        # Proceed with the usual processing if token is present
         # Check if the token is empty
        token = auth_header.strip()  # Strip any surrounding whitespaces
        if not token:
            return {"message": "Empty token provided"}, 400  # Return 400 for empty token
        # Proceed with the usual processing if token is present
        token = token.replace("Bearer ", "")
        decoded_data = decode_token(token)

        if isinstance(decoded_data, tuple):  # If decoding failed, it will return a tuple with an error message and code
            return decoded_data

        user_id = decoded_data  # If decoding is successful, decoded_data is the user_id

        # Query user to validate token matches an existing user
        user = User.query.get(user_id)
        if user:
            # Invalidate the token
            invalidate_token(token)

            # Successfully authenticated, no need to return anything
            return 
        else:
            return {"message": "Invalid token"}, 401

    except Exception as e:
        # Log the error
        traceback.print_exc()

        # Return 500 error
        return {
            "message": "An internal server error occurred",
            "error": str(e)
        }, 500



def healthcheck_service():
    """
    This function performs the actual healthcheck logic, querying the database 
    to count the number of toll stations, tags, and passes.
    """
    try:
        # Query the database to get the counts of toll stations, tags, and passes
        n_stations = db.session.query(Toll).count()
        n_tags = db.session.query(Tag).count()
        n_passes = db.session.query(Pass).count()

        # If everything is successful, return status OK along with dbconnection and counts
        return {
            "status": "OK",
            "dbconnection": "avnadmin:AVNS_OJ4RJ24YF3BvqX6-ZxR@mysql-22581c37-softeng2426.g.aivencloud.com:11653",
            "n_stations": n_stations,
            "n_tags": n_tags,
            "n_passes": n_passes
        }

    except SQLAlchemyError as e:
        # In case of a database error, return failed status and dbconnection, with error message
        return {
            "status": "failed",
            "dbconnection": "avnadmin:AVNS_OJ4RJ24YF3BvqX6-ZxR@mysql-22581c37-softeng2426.g.aivencloud.com:11653",
            "error": f"Database error: {str(e)}"
        }
    except Exception as e:
        # In case of an unexpected error, return failed status and dbconnection, with error message
        return {
            "status": "failed",
            "dbconnection": "avnadmin:AVNS_OJ4RJ24YF3BvqX6-ZxR@mysql-22581c37-softeng2426.g.aivencloud.com:11653",
            "error": f"Unexpected error: {str(e)}"
        }


def reset_stations():
    """
    Resets the toll stations data by clearing the Toll table and reloading data
    from the CSV file located at './app/tollstations2024.csv'.
    
    Handles duplicate entries by using `INSERT IGNORE` during insertion.

    Returns:
        dict: A status object indicating success or failure.
    """
    try:
        csv_file_path = './app/tollstations2024.csv'

        # Load CSV data, handling BOM if present
        with open(csv_file_path, mode='r', encoding='utf-8-sig') as file:
            csv_data = csv.DictReader(file)
            
            # Normalize headers by stripping whitespace
            csv_data.fieldnames = [header.strip() for header in csv_data.fieldnames]
            
            # Debug: Print out the headers
            print(f"Normalized Headers: {csv_data.fieldnames}")

            # Validate required headers
            required_headers = [
                "OpID", "Operator", "TollID", "Name", "PM", "Locality", "Road",
                "Lat", "Long", "Email", "Price1", "Price2", "Price3", "Price4"
            ]
            missing_headers = [header for header in required_headers if header not in csv_data.fieldnames]
            if missing_headers:
                raise KeyError(f"Missing headers: {', '.join(missing_headers)}")

            # Parse the data into a list
            toll_data = [dict((k.strip(), v.strip()) for k, v in row.items()) for row in csv_data]

        # Clear the Toll table
        db.session.query(Toll).delete()

        # Insert data using INSERT IGNORE for duplicate entries
        for row in toll_data:
            try:
                # Prepare the SQL statement with INSERT IGNORE
                sql = text("""
                    INSERT IGNORE INTO toll (
                        toll_operator_id, operator_name, toll_id, toll_name, PM, locality, road, lat, longitude, toll_email,
                        Price1, Price2, Price3, Price4
                    ) VALUES (
                        :toll_operator_id, :operator_name, :toll_id, :toll_name, :PM, :locality, :road, :lat, :longitude, :toll_email,
                        :Price1, :Price2, :Price3, :Price4
                    )
                """)

                # Execute the query with the values
                db.session.execute(sql, {
                    'toll_operator_id': row["OpID"],
                    'operator_name': row["Operator"],
                    'toll_id': row["TollID"],
                    'toll_name': row["Name"],
                    'PM': row["PM"],
                    'locality': row["Locality"],
                    'road': row["Road"],
                    'lat': float(row["Lat"]),
                    'longitude': float(row["Long"]),
                    'toll_email': row["Email"],
                    'Price1': float(row["Price1"]),
                    'Price2': float(row["Price2"]),
                    'Price3': float(row["Price3"]),
                    'Price4': float(row["Price4"]),
                })
            except Exception as e:
                # Log any other errors encountered
                db.session.rollback()
                print(f"Error inserting toll station: {e}")

        # Commit the transaction if successful
        db.session.commit()
        return {"status": "OK"}

    except FileNotFoundError:
        db.session.rollback()
        return {"status": "failed", "info": "CSV file not found"}
    except KeyError as e:
        db.session.rollback()
        return {"status": "failed", "info": f"Missing CSV column: {str(e)}"}
    except ValueError as e:
        db.session.rollback()
        return {"status": "failed", "info": f"Invalid data: {str(e)}"}
    except Exception as e:
        db.session.rollback()
        return {"status": "failed", "info": f"Unexpected error: {str(e)}"}
    finally:
        db.session.close()
    
def reset_passes(session=None):
    """
    Resets all pass-related data, deletes dependent collections,
    clears operator delinquency table, and resets the admin account to default credentials.

    Args:
        session (sqlalchemy.orm.Session): An optional session object to use.

    Returns:
        dict: A status object indicating success or failure.
    """
    try:
        session = session or db.session

        # Delete all passes
        session.query(Pass).delete()

        # Delete dependent data
        session.query(Tag).delete()

        # Clear Operator Delinquency table
        session.query(OperatorDelinquency).delete()

        # Reset admin user credentials
        admin_user = session.query(User).join(Admin).first()
        if admin_user:
            admin_user.username = 'admin'
            admin_user.password = 'freepasses4all'  # Ensure hashed passwords if implemented

        session.commit()
        return {"status": "OK"}
    except sqlalchemy.exc.SQLAlchemyError as e:
        session.rollback()
        return {"status": "failed", "info": f"Database error: {str(e)}"}
    except Exception as e:
        session.rollback()
        return {"status": "failed", "info": f"Unexpected error: {str(e)}"}
    

def add_passes(file):
    """
    Adds pass data from a CSV file, strictly validating the exact required format.
    
    Required Format:
    - Header: timestamp,tollID,tagRef,tagHomeID,charge
    - Timestamp: YYYY-MM-DD HH:mm
    - TollID: 2-6 chars (letters + numbers)
    - TagRef: 8-10 chars (letters + numbers)
    - TagHomeID: 2-3 chars (letters)
    - Charge: Positive decimal number
    
    Args:
        file (FileStorage): The uploaded CSV file.
        
    Returns:
        dict: Status object indicating success or failure.
    """
    try:
        # Validate file type
        if not file.filename.lower().endswith('.csv'):
            return {
                "status": "failed",
                "info": "Invalid file type. Please upload a CSV file.",
                "code": 400
            }

        # Read and decode the CSV data
        try:
            file_content = file.stream.read().decode("utf-8")
        except UnicodeDecodeError:
            return {
                "status": "failed",
                "info": "Invalid file encoding. Please provide a UTF-8 encoded CSV file.",
                "code": 400
            }

        # Split lines and validate
        lines = file_content.splitlines()
        if not lines:
            return {
                "status": "failed",
                "info": "Empty file provided.",
                "code": 400
            }

        # Validate header
        expected_header = ["timestamp", "tollID", "tagRef", "tagHomeID", "charge"]
        header = [h.strip() for h in lines[0].split(',')]
        
        if header != expected_header:
            return {
                "status": "failed",
                "info": f"Invalid header format. Expected: {','.join(expected_header)}",
                "code": 400
            }

        # Parse and validate each row
        data_rows = [line.split(',') for line in lines[1:]]
        
        # Validate number of columns in each row
        if any(len(row) != 5 for row in data_rows):
            return {
                "status": "failed",
                "info": "Invalid number of columns in data rows. Expected 5 columns.",
                "code": 400
            }

        # Compile regex patterns
        timestamp_pattern = re.compile(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$')
        toll_id_pattern = re.compile(r'^[A-Z]{2,3}\d{2,3}$')
        tag_ref_pattern = re.compile(r'^[A-Z]{2,3}[A-Z0-9]{6,7}$')
        tag_home_pattern = re.compile(r'^[A-Z]{2,3}$')
        charge_pattern = re.compile(r'^\d+(\.\d{1,2})?$')

        for row_num, row in enumerate(data_rows, 2):  # Start from 2 to account for header
            timestamp, toll_id, tag_ref, tag_home_id, charge = [r.strip() for r in row]

            # Validate timestamp format
            if not timestamp_pattern.match(timestamp):
                return {
                    "status": "failed",
                    "info": f"Invalid timestamp format in row {row_num}. Expected: YYYY-MM-DD HH:mm",
                    "code": 400
                }
            try:
                datetime.strptime(timestamp, '%Y-%m-%d %H:%M')
            except ValueError:
                return {
                    "status": "failed",
                    "info": f"Invalid timestamp value in row {row_num}",
                    "code": 400
                }

            # Validate tollID format
            if not toll_id_pattern.match(toll_id):
                return {
                    "status": "failed",
                    "info": f"Invalid tollID format in row {row_num}. Expected: 2-3 letters followed by 2-3 digits",
                    "code": 400
                }

            # Validate tagRef format
            if not tag_ref_pattern.match(tag_ref):
                return {
                    "status": "failed",
                    "info": f"Invalid tagRef format in row {row_num}. Expected: 2-3 letters followed by 6-7 alphanumeric characters",
                    "code": 400
                }

            # Validate tagHomeID format
            if not tag_home_pattern.match(tag_home_id):
                return {
                    "status": "failed",
                    "info": f"Invalid tagHomeID format in row {row_num}. Expected: 2-3 letters",
                    "code": 400
                }

            # Validate charge format and value
            if not charge_pattern.match(charge):
                return {
                    "status": "failed",
                    "info": f"Invalid charge format in row {row_num}. Expected: positive number with up to 2 decimal places",
                    "code": 400
                }
            
            charge_value = float(charge)
            if charge_value <= 0:
                return {
                    "status": "failed",
                    "info": f"Invalid charge value in row {row_num}. Must be greater than 0",
                    "code": 400
                }

        # If validation passes, process the data
        # Reset file pointer for data processing
        file.stream.seek(0)
        csv_data = csv.DictReader(file.stream.read().decode("utf-8").splitlines())

        try:
            # First Pass: Create Tags
            tags_to_add = []
            for row in csv_data:
                tag_ref = row['tagRef']
                tag_operator_id = row['tagHomeID']

                existing_tag = Tag.query.filter_by(tag_ref=tag_ref, tag_operator_id=tag_operator_id).first()
                if not existing_tag:
                    tag = Tag(tag_ref=tag_ref, balance=0.00, tag_operator_id=tag_operator_id)
                    tags_to_add.append(tag)
            
            # Bulk insert tags
            if tags_to_add:
                db.session.bulk_save_objects(tags_to_add)
                db.session.flush()

            # Reset file pointer and re-read data
            file.stream.seek(0)
            csv_data = csv.DictReader(file.stream.read().decode("utf-8").splitlines())

            # Second Pass: Insert Passes
            passes_to_add = []
            for row in csv_data:
                pass_entry = Pass(
                    timestmp=row['timestamp'],
                    toll_id=row['tollID'],
                    tag_ref=row['tagRef'],
                    tag_operator_id=row['tagHomeID'],
                    charge=row['charge']
                )
                passes_to_add.append(pass_entry)
            
            # Bulk insert passes
            if passes_to_add:
                db.session.bulk_save_objects(passes_to_add)

            return {"status": "OK", "info": "Pass data imported successfully!", "code": 200}

        except pymysql.err.DataError as e:
            db.session.rollback()
            return {
                "status": "failed",
                "info": "Invalid data format: Data too long or invalid format for database columns.",
                "code": 400
            }

    except sqlalchemy.exc.SQLAlchemyError as e:
        db.session.rollback()
        return {"status": "failed", "info": f"Database error: {str(e)}", "code": 500}
    except Exception as e:
        db.session.rollback()
        return {"status": "failed", "info": f"Unexpected error: {str(e)}", "code": 500}

def toll_station_passes(toll_station_id, date_from, date_to, user_id=None, is_admin=False):
    """
    Service function to get passes for a specific toll station within a date range.
    Handles authorization and data retrieval.
    """
    try:
        # Validate date format
        try:
            start_date = datetime.datetime.strptime(date_from, '%Y%m%d')
            end_date = datetime.datetime.strptime(date_to, '%Y%m%d')
            end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=99)
        except ValueError:
            return {"message": "Invalid date format. Use YYYYMMDD"}, 400

        # Check if toll exists
        toll = Toll.query.get(toll_station_id)
        if not toll:
            return {"message": "Toll station not found"}, 404

        # Check authorization if not admin
        if not is_admin:
            operator_toll = TollBelongsToOperator.query.filter_by(
                toll_id=toll_station_id,
                user_id=user_id
            ).first()
            if not operator_toll:
                return {"message": "Unauthorized access to this toll station"}, 401

        # Query passes for the toll station
        passes = Pass.query.filter(
            and_(
                Pass.toll_id == toll_station_id,
                Pass.timestmp >= start_date,
                Pass.timestmp <= end_date
            )
        ).order_by(Pass.timestmp).all()

        # Format response data
        pass_list = []
        for idx, pass_entry in enumerate(passes, 1):
            pass_data = {
                "passIndex": idx,
                "passID": str(pass_entry.pass_id),
                "timestamp": pass_entry.timestmp.strftime("%Y-%m-%d %H:%M"),
                "tagID": pass_entry.tag_ref,
                "tagProvider": pass_entry.tag_operator_id,
                "passType": "home" if pass_entry.tag_operator_id == toll.toll_operator_id else "visitor",
                "passCharge": float(pass_entry.charge) if pass_entry.charge else 0.0
            }
            pass_list.append(pass_data)

        response_data = {
            "stationID": toll_station_id,
            "stationOperator": toll.operator_name,
            "requestTimestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "periodFrom": start_date.strftime("%Y-%m-%d %H:%M"),
            "periodTo": end_date.strftime("%Y-%m-%d %H:%M"),
            "nPasses": len(pass_list),
            "passList": pass_list
        }

        return response_data, 200 if pass_list else 204

    except Exception as e:
        return {"message": f"Internal server error: {str(e)}"}, 500
    

def pass_analysis(stationOpID, tagOpID, date_from, date_to, user_id=None, is_admin=False):
    """
    Service function to get pass analysis data between two operators.
    Handles authorization and data retrieval.
    """
    try:
        # Validate date format
        try:
            start_date = datetime.datetime.strptime(date_from, '%Y%m%d')
            end_date = datetime.datetime.strptime(date_to, '%Y%m%d')
            end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=99)
        except ValueError:
            return {"message": "Invalid date format. Use YYYYMMDD"}, 400

        # Check authorization if not admin
        if not is_admin:
            # Check if the user has access to either stationOpID or tagOpID
            has_station_access = TollBelongsToOperator.query.filter_by(
                user_id=user_id
            ).join(Toll).filter(Toll.toll_operator_id == stationOpID).first()
            # Assuming you have a TagHasOperator model for user-tagOp relationships
            #has_tag_access = TagHasOperator.query.filter_by(
            #    user_id=user_id
            #).join(Tag).filter(Tag.tag_operator_id == tagOpID).first()

            #if not has_station_access and not has_tag_access:
            if not has_station_access:
                return {"message": "Unauthorized access to this data"}, 401

        # Query passes for the given operators and date range
        passes = Pass.query.filter(
            and_(
                Pass.tag_operator_id == tagOpID,
                Pass.timestmp >= start_date,
                Pass.timestmp <= end_date
            )
        ).join(Toll).filter(Toll.toll_operator_id == stationOpID).order_by(Pass.timestmp).all()

        # Format response data
        pass_list = []
        for idx, pass_entry in enumerate(passes, 1):
            pass_data = {
                "passIndex": idx,
                "passID": str(pass_entry.pass_id),
                "stationID": pass_entry.toll_id,  # Include stationID
                "timestamp": pass_entry.timestmp.strftime("%Y-%m-%d %H:%M"),
                "tagID": pass_entry.tag_ref,
                "passCharge": float(pass_entry.charge) if pass_entry.charge else 0.0
            }
            pass_list.append(pass_data)

        response_data = {
            "stationOpID": stationOpID,
            "tagOpID": tagOpID,
            "requestTimestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "periodFrom": start_date.strftime("%Y-%m-%d %H:%M"),
            "periodTo": end_date.strftime("%Y-%m-%d %H:%M"),
            "nPasses": len(pass_list),
            "passList": pass_list
        }

        return response_data, 200 if pass_list else 204

    except Exception as e:
        return {"message": f"Internal server error: {str(e)}"}, 500    


def passes_cost(tollOpID, tagOpID, date_from, date_to, user_id=None, is_admin=False):
    """
    Service function to calculate the cost of passes between two operators.
    Handles authorization and data retrieval.
    """
    try:
        # Validate date format
        try:
            start_date = datetime.datetime.strptime(date_from, '%Y%m%d')
            end_date = datetime.datetime.strptime(date_to, '%Y%m%d')
            end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=99)
        except ValueError:
            return {"message": "Invalid date format. Use YYYYMMDD"}, 400

        # Check authorization if not admin
        if not is_admin:
            # Check if the user has access to the toll operator's data
            operator_toll = TollBelongsToOperator.query.filter_by(
                user_id=user_id
            ).join(Toll).filter(Toll.toll_operator_id == tollOpID).first()
            if not operator_toll:
                return {"message": "Unauthorized access to this toll operator's data"}, 401

        # Calculate the total cost of passes for the given operators and date range
        total_cost = db.session.query(
            func.sum(Pass.charge).label('total_cost')
        ).filter(
            and_(
                Pass.tag_operator_id == tagOpID,
                Pass.timestmp >= start_date,
                Pass.timestmp <= end_date
            )
        ).join(Toll).filter(Toll.toll_operator_id == tollOpID).scalar()

        # If no passes found, total_cost will be None, set it to 0.0
        total_cost = total_cost or 0.0

        # Count the number of passes
        n_passes = Pass.query.filter(
            and_(
                Pass.tag_operator_id == tagOpID,
                Pass.timestmp >= start_date,
                Pass.timestmp <= end_date
            )
        ).join(Toll).filter(Toll.toll_operator_id == tollOpID).count()

        response_data = {
            "tollOpID": tollOpID,
            "tagOpID": tagOpID,
            "requestTimestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "periodFrom": start_date.strftime("%Y-%m-%d %H:%M"),
            "periodTo": end_date.strftime("%Y-%m-%d %H:%M"),
            "nPasses": n_passes,
            "passesCost": float(total_cost)  # Convert Decimal to float
        }

        return response_data, 200

    except Exception as e:
        return {"message": f"Internal server error: {str(e)}"}, 500


def charges_by(tollOpID, date_from, date_to, user_id=None, is_admin=False):
    """
    Service function to calculate charges by other operators to a specific operator.
    Handles authorization and data retrieval.
    """
    try:
        # Validate date format
        try:
            start_date = datetime.datetime.strptime(date_from, '%Y%m%d')
            end_date = datetime.datetime.strptime(date_to, '%Y%m%d')
            end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=99)
        except ValueError:
            return {"message": "Invalid date format. Use YYYYMMDD"}, 400

        # Check authorization if not admin
        if not is_admin:
            # Check if the user has access to the toll operator's data
            operator_toll = TollBelongsToOperator.query.filter_by(
                user_id=user_id
            ).join(Toll).filter(Toll.toll_operator_id == tollOpID).first()
            if not operator_toll:
                return {"message": "Unauthorized access to this toll operator's data"}, 401

        # Get distinct visiting operators for the given tollOpID and date range
        visiting_operators = (
            db.session.query(Pass.tag_operator_id)
            .filter(
                and_(
                    Pass.tag_operator_id != tollOpID, # Προκειμένου ο operator να μην βλέπει τις δικες του διλεύσεις από σταθμούς του
                    Pass.timestmp >= start_date,
                    Pass.timestmp <= end_date
                )
            )
            .join(Toll)
            .filter(Toll.toll_operator_id == tollOpID)
            .distinct()
            .all()
        )

        vop_list = []
        for operator in visiting_operators:
            visitingOpID = operator[0]  # Extract operator ID from tuple

            # Calculate total cost and number of passes for each visiting operator
            total_cost, n_passes = (
                db.session.query(
                    func.sum(Pass.charge).label('total_cost'),
                    func.count(Pass.pass_id).label('n_passes')
                )
                .filter(
                    and_(
                        Pass.tag_operator_id == visitingOpID,
                        Pass.timestmp >= start_date,
                        Pass.timestmp <= end_date
                    )
                )
                .join(Toll)
                .filter(Toll.toll_operator_id == tollOpID)
                .first()
            )

            # If no passes found, set total_cost and n_passes to 0
            total_cost = total_cost or 0.0
            n_passes = n_passes or 0

            vop_list.append({
                "visitingOpID": visitingOpID,
                "nPasses": n_passes,
                "passesCost": float(total_cost)
            })

        response_data = {
            "tollOpID": tollOpID,
            "requestTimestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "periodFrom": start_date.strftime("%Y-%m-%d %H:%M"),
            "periodTo": end_date.strftime("%Y-%m-%d %H:%M"),
            "vOpList": vop_list
        }

        return response_data, 200

    except Exception as e:

        return {"message": f"Internal server error: {str(e)}"}, 500
    

def owedby_service(tagOpID, date_from, date_to, user_id=None, is_admin=False):
    """
    Service function to calculate what an operator owes to other operators using the operator_delinquency table.
    """
    try:
        # Validate date format
        try:
            start_date = datetime.datetime.strptime(date_from, '%Y%m%d')
            end_date = datetime.datetime.strptime(date_to, '%Y%m%d')
            end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=99)
        except ValueError:
            return {"message": "Invalid date format. Use YYYYMMDD"}, 400

        # Get the user_id for the tagOpID
        debtor_operator = Operator.query.filter_by(operator_id=tagOpID).first()
        if not debtor_operator:
            return {"message": "Tag operator not found"}, 404
        
        debtor_user_id = debtor_operator.user_id

        # Check authorization if not admin
        if not is_admin and user_id != debtor_user_id:
            return {"message": "Unauthorized access to this tag operator's data"}, 401

        # Query the operator_delinquency table for debts
        delinquencies = (
            db.session.query(
                Operator.operator_id.label('tollOpID'),
                func.sum(OperatorDelinquency.debt).label('total_debt')
            )
            .join(
                Operator,
                Operator.operator_id == OperatorDelinquency.creditor_id  # Use creditor_id
            )
            .filter(
                and_(
                    OperatorDelinquency.debtor_id == tagOpID,  # Use debtor_id
                    OperatorDelinquency.day >= start_date,
                    OperatorDelinquency.day <= end_date
                )
            )
            .group_by(Operator.operator_id)
            .having(func.sum(OperatorDelinquency.debt) > 0)  # Only include operators with debt > 0
            .order_by(func.sum(OperatorDelinquency.debt).desc())  # Sort by total_debt in descending order
            .all()
        )

        top_list = []
        for delinquency in delinquencies:
            tollOpID, total_debt = delinquency
            
            top_list.append({
                "tollOpID": tollOpID,
                "passesCost": float(total_debt)
            })

        response_data = {
            "tagOpID": tagOpID,
            "requestTimestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "periodFrom": start_date.strftime("%Y-%m-%d %H:%M"),
            "periodTo": end_date.strftime("%Y-%m-%d %H:%M"),
            "tOpList": top_list
        }

        return response_data, 200 if top_list else 204

    except Exception as e:
        traceback.print_exc()
        return {"message": f"Internal server error: {str(e)}"}, 500
    


def settledebts_service(TagOpID, tollOpID, date_from, date_to, user_id=None, is_admin=False):
    """
    Service function to settle debts for a specific tag operator and toll operator within a date range.
    """
    try:
        # Validate date format
        try:
            start_date = datetime.datetime.strptime(date_from, '%Y%m%d')
            end_date = datetime.datetime.strptime(date_to, '%Y%m%d')
            end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=99)
        except ValueError:
            return {"message": "Invalid date format. Use YYYYMMDD"}, 400

        # Get the user_id for the TagOpID
        debtor_operator = Operator.query.filter_by(operator_id=TagOpID).first()
        if not debtor_operator:
            return {"message": "Tag operator not found"}, 404
        
        debtor_user_id = debtor_operator.user_id

        # Check authorization if not admin
        if not is_admin and user_id != debtor_user_id:
            return {"message": "Unauthorized access to this tag operator's data"}, 401

        # Delete debts from the operator_delinquency table
        deleted_rows = (
            db.session.query(OperatorDelinquency)
            .filter(
                OperatorDelinquency.debtor_id == TagOpID,
                OperatorDelinquency.creditor_id == tollOpID,  # Use tollOpID directly
                OperatorDelinquency.day >= start_date,
                OperatorDelinquency.day <= end_date
            )
            .delete(synchronize_session=False)
        )

        db.session.commit()

        return {
            "message": "Debts successfully settled",
            "tagOpID": TagOpID,
            "tollOpID": tollOpID,  # Return the single tollOpID
            "date_from": date_from,
            "date_to": date_to,
            "deleted_rows": deleted_rows
        }, 200 if deleted_rows > 0 else 204

    except Exception as e:
        traceback.print_exc()
        return {"message": f"Internal server error: {str(e)}"}, 500
    
def operator_pass_summary_service(OpID, start_date, end_date):
    """
    Service function to summarize toll station passes for a given operator.
    """
    try:
        # Query for toll stations and passes
        toll_stations = (
            db.session.query(
                Toll.toll_name.label("stationName"),
                Toll.lat,
                Toll.longitude.label("lng"),
                Toll.operator_name.label("stationOperator"),
                Toll.Price1,
                Toll.Price2,
                Toll.Price3,
                Toll.Price4,
                func.count(Pass.pass_id).label("nPasses"),
                func.sum(Pass.charge).label("totalPassCharge"),
                (Toll.toll_operator_id == OpID).label("is_own_station")
            )
            .join(Pass, Toll.toll_id == Pass.toll_id)
            .filter(
                and_(
                    Pass.timestmp >= start_date,
                    Pass.timestmp <= end_date,
                    or_(
                        Toll.toll_operator_id == OpID,
                        Pass.tag_operator_id == OpID
                    )
                )
            )
            .group_by(
                Toll.toll_name, Toll.lat, Toll.longitude, Toll.operator_name,
                Toll.Price1, Toll.Price2, Toll.Price3, Toll.Price4, Toll.toll_operator_id
            )
            .order_by(func.sum(Pass.charge).desc())
            .all()
        )

        toll_station_list = []
        for station in toll_stations:
            nPasses = station.nPasses if station.is_own_station else (
                db.session.query(func.count(Pass.pass_id))
                .filter(
                    and_(
                        Pass.timestmp >= start_date,
                        Pass.timestmp <= end_date,
                        Pass.tag_operator_id == OpID,
                        Pass.toll_id == Toll.query.filter_by(toll_name=station.stationName).first().toll_id
                    )
                )
                .scalar()
            )

            toll_station_list.append({
                "stationName": station.stationName,
                "lat": station.lat,
                "long": station.lng,
                "stationOperator": station.stationOperator,
                "Price1": float(station.Price1),
                "Price2": float(station.Price2),
                "Price3": float(station.Price3),
                "Price4": float(station.Price4),
                "nPasses": nPasses or 0,  # Ensure nPasses is 0 if none found
                "totalPassCharge": float(station.totalPassCharge) if station.totalPassCharge else 0.0
            })

        response_data = {
            "requestTimestamp": datetime.datetime.now().isoformat() + "Z",
            "operatorID": OpID,
            "periodFrom": start_date.strftime("%Y-%m-%d"),
            "periodTo": end_date.strftime("%Y-%m-%d"),
            "tollStations": toll_station_list
        }

        return response_data, 200 if toll_station_list else 204

    except Exception as e:
        traceback.print_exc()
        return {"message": f"Internal server error: {str(e)}"}, 500
    
def get_operator_by_username(username, auth_response):
    """
    Service function to retrieve the OpID based on the username.
    Returns:
    - For operators: their OpID
    - For admins: "admin"
    - For other users: unauthorized access error
    
    Args:
        username (str): Username to look up
        auth_response (dict): Authentication response containing user_id
        
    Returns:
        tuple: (response_dict, status_code)
    """
    try:
        # Get authenticated user info from auth_response
        auth_user_id = auth_response.get("user_id")
        auth_user = User.query.get(auth_user_id)
        if not auth_user:
            return {"message": "Authenticated user not found"}, 401

        # Find the requested user by username
        requested_user = User.query.filter_by(username=username).first()
        if not requested_user:
            return {"message": "Requested user not found"}, 404

        # Check if the authenticated user is authorized to access this data
        if auth_user.user_id != requested_user.user_id and not auth_user.admin:
            return {"message": "Unauthorized access"}, 401

        # Check user type and return appropriate response
        if requested_user.admin:
            return {"OpID": "admin"}, 200
        elif requested_user.operator:
            return {"OpID": requested_user.operator.operator_id}, 200
        else:
            return {"message": "User is neither an operator nor an admin"}, 401

    except Exception as e:
        traceback.print_exc()
        return {"message": f"Unexpected error: {str(e)}"}, 500

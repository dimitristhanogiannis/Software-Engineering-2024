#Εδω θα υλοποιήσουμε όλες τις συναρτήσεις που χρειάζονται τα endpoints για να λειτουργήσουν
from flask import jsonify, request
from app import db
from app.models import User, Toll, Tag, Pass, Admin, TollBelongsToOperator
import traceback
import jwt
from datetime import datetime
from sqlalchemy.exc import SQLAlchemyError
import sqlalchemy
import csv
from sqlalchemy import and_


# Secret key for encoding/decoding JWT tokens
SECRET_KEY = "your_secret_key_here"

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

        # Extract token from header
        token = auth_header.replace("Bearer ", "")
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
        n_stations = db.session.query(Toll).count()
        n_tags = db.session.query(Tag).count()
        n_passes = db.session.query(Pass).count()

        return {
            "status": "OK",
            "dbconnection": "mysql://root@localhost/soft_eng_tolls",
            "n_stations": n_stations,
            "n_tags": n_tags,
            "n_passes": n_passes
        }

    except SQLAlchemyError as e:
        return {
            "status": "failed",
            "dbconnection": "mysql://root@localhost/soft_eng_tolls",
            "error": f"Database error: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "failed",
            "dbconnection": "mysql://root@localhost/soft_eng_tolls",
            "error": f"Unexpected error: {str(e)}"
        }
    


def reset_stations():
    """
    Resets toll stations in the database from the tollstations2024.csv file.
    Handles duplicate entries by updating existing ones.
    """
    try:
        # Import new toll stations from CSV
        with open("./app/tollstations2024.csv", 'r', encoding='utf-8') as file:  # Adjust the file path if needed
            reader = csv.reader(file)
            next(reader)  # Skip the header row

            for row in reader:
                try:
                    toll = Toll(
                        toll_operator_id=row[0],
                        operator_name=row[1],
                        toll_id=row[2],
                        toll_name=row[3],
                        PM=row[4],
                        locality=row[5],
                        road=row[6],
                        lat=float(row[7]),
                        longitude=float(row[8]),
                        toll_email=row[9],
                        Price1=float(row[10]),
                        Price2=float(row[11]),
                        Price3=float(row[12]),
                        Price4=float(row[13])
                    )
                    db.session.add(toll)
                    db.session.commit()
                except sqlalchemy.exc.IntegrityError as e:
                    db.session.rollback()
                    if "Duplicate entry" in str(e):
                        toll_name = row[3]
                        existing_toll = Toll.query.filter_by(toll_name=toll_name).first()
                        if existing_toll:
                            # Update existing_toll attributes with data from row
                            existing_toll.toll_operator_id = row[0]
                            # ... update other attributes as needed ...
                            db.session.commit()
                            print(f"Updated existing toll station: {toll_name}")
                    else:
                        print(f"Error inserting toll station: {row} - {e}")

        return {"status": "OK"}

    except Exception as e:
        db.session.rollback()
        return {"status": "failed", "error": str(e)}
    

    
def reset_passes(session=None):
    """
    Resets all pass-related data, deletes dependent collections, 
    and resets the admin account to default credentials.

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
    

def add_passes():
    """
    Processes and inserts pass data from an uploaded CSV file.
    Updates dependent collections and tables, such as tags.
    """
    try:
        # Check if a file is included in the request
        if 'file' not in request.files:
            return {"status": "failed", "message": "No file part in the request"}

        file = request.files['file']
        if file.filename == '':
            return {"status": "failed", "message": "No selected file"}

        # Check if the file is a valid CSV
        if not file.filename.endswith('.csv'):
            return {"status": "failed", "message": "Invalid file type. Please upload a .csv file"}

        # Read the file contents
        stream = io.StringIO(file.stream.read().decode('utf-8'))
        reader = csv.DictReader(stream)

        # Validate column names
        expected_columns = {'timestamp', 'tollID', 'tagRef', 'tagHomeID', 'charge'}
        if set(reader.fieldnames) != expected_columns:
            return {"status": "failed", "message": "Invalid CSV format. Columns must match: timestamp, tollID, tagRef, tagHomeID, charge"}

        # Insert data into the database
        for row in reader:
            try:
                # Process each row of the CSV
                pass_data = Pass(
                    timestamp=row['timestamp'],
                    toll_id=row['tollID'],
                    tag_ref=row['tagRef'],
                    tag_home_id=row['tagHomeID'],
                    charge=float(row['charge'])
                )
                db.session.add(pass_data)

                # Update dependent collections (e.g., Tag)
                tag = Tag.query.filter_by(tag_ref=row['tagRef']).first()
                if not tag:
                    tag = Tag(
                        tag_ref=row['tagRef'],
                        tag_home_id=row['tagHomeID']
                    )
                    db.session.add(tag)

            except sqlalchemy.exc.SQLAlchemyError as e:
                db.session.rollback()
                print(f"Database error processing row {row}: {str(e)}")
            except Exception as e:
                print(f"Unexpected error processing row {row}: {str(e)}")

        # Commit all changes
        db.session.commit()
        return {"status": "OK", "message": "Passes data successfully updated"}

    except Exception as e:
        traceback.print_exc()
        return {"status": "failed", "error": str(e)}


def toll_station_passes(station_id, date_from, date_to, operator_id=None, is_admin=False):
    """
    Get passes for a specific toll station within a date range.
    
    Args:
        station_id (str): The ID of the toll station
        date_from (str): Start date in format YYYYMMDD
        date_to (str): End date in format YYYYMMDD
        operator_id (Operator): The operator object of the requesting user (None if admin)
        is_admin (bool): Whether the requesting user is an admin
        
    Returns:
        dict: Pass information including station details and list of passes
        tuple: Error message and status code in case of failure
    """
    try:
        # Validate date format
        try:
            start_date = datetime.strptime(date_from, '%Y%m%d')
            end_date = datetime.strptime(date_to, '%Y%m%d').replace(hour=23, minute=59, second=59)
        except ValueError:
            return {"message": "Invalid date format. Use YYYYMMDD"}, 400
            
        # Get toll station details
        station = Toll.query.filter_by(toll_id=station_id).first()
        if not station:
            return {"message": "Toll station not found"}, 400
            
        # Authorization check
        if not is_admin:
            if not operator_id:
                return {"message": "Unauthorized access"}, 401
            
            # Check if operator owns this station
            if operator_id.operator_id != station.toll_operator_id:
                return {"message": "Unauthorized access to this station's data"}, 401

        # Query passes for the station within date range
        query = db.session.query(Pass, Tag)\
            .join(Tag, Pass.tag_ref == Tag.tag_ref)\
            .filter(
                and_(
                    Pass.toll_id == station_id,
                    Pass.timestmp >= start_date,
                    Pass.timestmp <= end_date
                )
            ).order_by(Pass.timestmp.asc())

        passes = query.all()
        
        if not passes:
            return None  # Will be handled as 204 No Content by the route

        # Build response
        pass_list = []
        for idx, (pass_record, tag) in enumerate(passes, 1):
            # Determine if it's a home or visitor pass
            pass_type = "home" if pass_record.tag_operator_id == station.toll_operator_id else "visitor"
            
            pass_list.append({
                "passIndex": idx,
                "passID": str(pass_record.pass_id),
                "timestamp": pass_record.timestmp.strftime("%Y-%m-%d %H:%M"),
                "tagID": pass_record.tag_ref,
                "tagProvider": pass_record.tag_operator_id,
                "passType": pass_type,
                "passCharge": float(pass_record.charge) if pass_record.charge else 0.0
            })

        response = {
            "stationID": station_id,
            "stationOperator": station.toll_operator_id,
            "requestTimestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "periodFrom": start_date.strftime("%Y-%m-%d %H:%M"),
            "periodTo": end_date.strftime("%Y-%m-%d %H:%M"),
            "nPasses": len(pass_list),
            "passList": pass_list
        }
        
        return response

    except Exception as e:
        return {"message": f"An error occurred: {str(e)}"}, 500

    



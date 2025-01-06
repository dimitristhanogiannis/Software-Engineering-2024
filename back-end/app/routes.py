from flask import jsonify, request, Response
from flask_restful import Resource, reqparse
from app.models import User, Toll, Tag, Pass
from app import api
from app import db
from app.models import Admin, User , Operator
from app.services import login_service, logout_service, healthcheck_service, authenticate, reset_stations, reset_passes, toll_station_passes, pass_analysis, passes_cost, add_passes, charges_by, owedby_service, settledebts_service, operator_pass_summary_service, get_operator_by_username
import traceback
from werkzeug.datastructures import FileStorage
import csv
import io
import os
from flask import request
from io import StringIO
import datetime
import logging
from sqlalchemy import insert
import tempfile


def convert_to_csv(data, extra_data=None):
    """
    Converts data to CSV, including extra information.
    Handles cases where 'data' is an empty list.
    """
    output = StringIO()
    writer = csv.writer(output)

    if extra_data:
        # If vOpList exists, it's a nested list
        if 'vOpList' in extra_data:
            # Write the header with extra fields + vOpList fields
            header = list(extra_data.keys())[:-1] + list(extra_data['vOpList'][0].keys()) if extra_data['vOpList'] else list(extra_data.keys())[:-1]
            writer.writerow(header)

            # Write the data with extra fields + vOpList fields
            for item in extra_data['vOpList']:
                row = list(extra_data.values())[:-1] + list(item.values())
                writer.writerow(row)
        elif 'passList' in extra_data:
            header = list(extra_data.keys())[:-1] + list(extra_data['passList'][0].keys()) if extra_data['passList'] else list(extra_data.keys())[:-1]
            writer.writerow(header)

            # Write the data with extra fields + vOpList fields
            for item in extra_data['passList']:
                row = list(extra_data.values())[:-1] + list(item.values())
                writer.writerow(row)
        else:
            # If not vOpList, treat it as a regular list of dictionaries
            header = list(extra_data.keys()) 
            writer.writerow(header)

            if data:
                for item in data:
                    row = list(extra_data.values()) + list(item.values())
                    writer.writerow(row)
            else:
                writer.writerow(list(extra_data.values()))  # Write extra_data as a single row
    else:
        # Write the header only for the list
        header = list(data[0].keys()) if data else []
        writer.writerow(header)

        # Write the data only for the list
        for item in data:
            writer.writerow(list(item.values()))

    output.seek(0)
    return output.getvalue().encode('utf-8')

def return_in_format(response_data, status_code, filename):
    """
    Helper function to return the response in either JSON or CSV format.

    Args:
        response_data: The data to be returned in the response.
        status_code: The HTTP status code for the response.
        filename: The name of the file to be used for CSV download.

    Returns:
        Response: The formatted response, either JSON or CSV.
    """
    # If response_data is a tuple, unpack it to get the actual data and the status code
    if isinstance(response_data, tuple):
        response_data, status_code = response_data

    # If the status code is 405, handle it specifically for CSV format
    if status_code == 405:
        format_type = request.args.get('format', 'json').lower()
        if format_type == 'csv':
            # Generate CSV data for Method Not Allowed error
            csv_data = "Error,Method Not Allowed\nMessage,This method is not allowed for the requested resource."
            return Response(
                csv_data,
                mimetype='text/csv',
                status=status_code,
                headers={'Content-Disposition': f'attachment;filename={filename}.csv'}
            )
    
    # Check format query parameter (default to JSON)
    format_type = request.args.get('format', 'json').lower()

    if format_type == 'csv':
        # Convert the response data to CSV (assuming response_data is a list of dictionaries)
        if isinstance(response_data, list):
            csv_data = convert_to_csv(response_data)  # Convert list of dicts to CSV
        else:
            # If the response data is not a list, put it in a list for CSV conversion
            csv_data = convert_to_csv([response_data])  # Wrap response in a list for CSV conversion
        return Response(
            csv_data,
            mimetype='text/csv',
            status=status_code,
            headers={'Content-Disposition': f'attachment;filename={filename}.csv'}
        )
    else:
        # Default response in JSON format
        return response_data, status_code

    
# Base URL: https://localhost:9115/api

class Login(Resource):
    def post(self):
        try:
            # Check Content-Type header
            if request.content_type != 'application/x-www-form-urlencoded':
                return return_in_format({'message': 'Content-Type must be application/x-www-form-urlencoded'}, 400, 'login_response')

            # Extract parameters from form data
            username = request.form.get('username')
            password = request.form.get('password')

            if not username or not password:
                return return_in_format({'message': 'Username and password are required'}, 400, 'login_response')

            # Pass the data to the login service
            posted_data = {'username': username, 'password': password}
            login_result = login_service(posted_data)

            # Ensure the response is in the correct format
            return return_in_format(login_result, 200, 'login_response')
        except Exception as e:
            traceback.print_exc()
            return return_in_format({
                'message': 'An error occurred',
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500, 'login_response')

class Logout(Resource):
    def post(self):
        try:
            token = request.headers.get('X-OBSERVATORY-AUTH')
            if not token:
                return return_in_format({"message": "Missing token"}, 400, "logout_response")

            # Call logout_service and check its response
            logout_response = logout_service(token)

            # If logout_service returns an error response, return that
            if isinstance(logout_response, tuple):
                return return_in_format(logout_response[0], logout_response[1], "logout_response")

            # Return 200 OK with empty response body
            return return_in_format({}, 200, "logout_response")

        except Exception as e:
            traceback.print_exc()
            return return_in_format({
                'message': 'An error occurred',
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500, "logout_response")

class Healthcheck(Resource):
    def get(self):
        try:
            # Authenticate first
            auth_response = authenticate()

            # Check if authenticate() returns an error response
            if isinstance(auth_response, tuple):
                return return_in_format(auth_response[0], auth_response[1], "healthcheck_response")

            # Check if the authenticated user is an admin
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user or not user.admin:
                return return_in_format({"message": "Unauthorized"}, 401, "healthcheck_response")

            # Proceed with healthcheck
            status = healthcheck_service()

            # Return the response with appropriate status code
            return return_in_format(status, 200, "healthcheck_response")

        except Exception as e:
            return return_in_format({"message": f"Unexpected error: {str(e)}"}, 500, "healthcheck_response")


class ResetStations(Resource):
    def post(self):
        try:
            # Authenticate and check if the user is an admin
            auth_response = authenticate()
            
            # If authentication fails, return the error response in the desired format
            if isinstance(auth_response, tuple):
                return return_in_format(auth_response[0], auth_response[1], "resetstations_response")

            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user or not user.admin:
                return return_in_format({"status": "failed", "info": "Unauthorized access"}, 401, "resetstations_response")

            # Proceed to reset toll stations
            reset_result = reset_stations()

            # Check result and return appropriate response
            if reset_result.get("status") == "OK":
                return return_in_format(reset_result, 200, "resetstations_response")
            else:
                return return_in_format(reset_result, 500, "resetstations_response")

        except Exception as e:
            return return_in_format({"status": "failed", "info": f"Unexpected error: {str(e)}"}, 500, "resetstations_response")

        finally:
            db.session.close()

class ResetPasses(Resource):
    def post(self):
        try:
            # Authenticate and check admin
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return return_in_format(auth_response[0], auth_response[1], "resetpasses_response")

            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user or not user.admin:
                return return_in_format({"status": "failed", "info": "Unauthorized access"}, 401, "resetpasses_response")

            # Reset passes
            try:
                result = reset_passes()  # Ensure this function handles DB commits/rollbacks
                db.session.commit()
                return return_in_format(result, 200, "resetpasses_response")
            except Exception as e:
                db.session.rollback()  # Rollback transaction on error
                return return_in_format({"status": "failed", "info": str(e)}, 500, "resetpasses_response")
        except Exception as e:
            return return_in_format({"status": "failed", "info": f"Unexpected error: {str(e)}"}, 500, "resetpasses_response")
        finally:
            db.session.close()  # Close the session

class AddPasses(Resource):
    def post(self):
        try:
            # Authentication check
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return return_in_format({"status": "failed", "info": "Authentication failed"}, 401, "add_passes_response")
            
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user or not user.admin:
                return return_in_format({"status": "failed", "info": "Unauthorized access"}, 401, "add_passes_response")

            # File handling
            parser = reqparse.RequestParser()
            parser.add_argument("file", type=FileStorage, location="files", required=True)
            args = parser.parse_args()
            file = args["file"]

            if not file:
                return return_in_format({"status": "failed", "info": "No file uploaded"}, 400, "add_passes_response")

            # Create a temporary file to handle the upload
            with tempfile.NamedTemporaryFile(mode='w+', encoding='utf-8', newline='') as temp_file:
                file_content = file.stream.read().decode('utf-8')
                temp_file.write(file_content)
                temp_file.seek(0)
                
                result = add_passes(temp_file)
                
                if result["status"] == "OK":
                    db.session.commit()
                    return return_in_format(result, 200, "add_passes_response")
                else:
                    db.session.rollback()
                    return return_in_format(result, 500, "add_passes_response")

        except Exception as e:
            db.session.rollback()
            return return_in_format({"status": "failed", "info": f"Unexpected error: {str(e)}"}, 500, "add_passes_response")
        finally:
            db.session.close()

def add_passes(file):
    try:
        csv_data = list(csv.reader(file))
        headers = csv_data[0]
        rows = csv_data[1:]

        unique_tags = {(row[2], row[3]) for row in rows}
        
        existing_tags = {
            (tag.tag_ref, tag.tag_operator_id)
            for tag in Tag.query.filter(
                Tag.tag_ref.in_([ref for ref, _ in unique_tags]),
                Tag.tag_operator_id.in_([op_id for _, op_id in unique_tags])
            ).all()
        }

        new_tags = [
            {"tag_ref": ref, "tag_operator_id": op_id, "balance": 0.00}
            for ref, op_id in unique_tags if (ref, op_id) not in existing_tags
        ]

        if new_tags:
            db.session.execute(insert(Tag), new_tags)

        passes = [
            {
                "timestmp": row[0],
                "toll_id": row[1],
                "tag_ref": row[2],
                "tag_operator_id": row[3],
                "charge": row[4]
            }
            for row in rows
        ]

        if passes:
            db.session.execute(insert(Pass), passes)

        return {"status": "OK", "info": f"Successfully imported {len(passes)} passes and {len(new_tags)} new tags"}

    except Exception as e:
        return {"status": "failed", "info": f"Error processing file: {str(e)}"}


# Διαχείριση διελεύσεων για συγκεκριμένο σταθμό
class TollStationPasses(Resource):
    def get(self, tollStationID, date_from, date_to):
        try:
            # Authenticate request
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return auth_response

            # Get user info
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            
            if not user:
                return {"message": "User not found"}, 401

            # Get data from service
            response_data, status_code = toll_station_passes(
                tollStationID,
                date_from,
                date_to,
                user_id=user_id,
                is_admin=bool(user.admin)
            )

            # If error response, return it
            if status_code >= 400:
                return response_data, status_code

            # Check format parameter (default to JSON)
            format_type = request.args.get('format', 'json').lower()

            if format_type == 'csv':
                # Convert to CSV
                if status_code == 204:
                    return '', 204
                    
                csv_data = convert_to_csv(response_data['passList'], response_data)
                return Response(
                    csv_data,
                    mimetype='text/csv',
                    headers={'Content-Disposition': f'attachment;filename=passes_{tollStationID}.csv'}
                )
            else:
                return response_data, status_code

        except Exception as e:
            return {"message": f"Unexpected error: {str(e)}"}, 500



# Ανάλυση διελεύσεων μεταξύ operators
class PassAnalysis(Resource):
    def get(self, stationOpID, tagOpID, date_from, date_to):
        try:
            # Authenticate request
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return auth_response

            # Get user info
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user:
                return {"message": "User not found"}, 401

            # Get data from service
            response_data, status_code = pass_analysis(
                stationOpID,
                tagOpID,
                date_from,
                date_to,
                user_id=user_id,
                is_admin=bool(user.admin)
            )

            # If error response, return it
            if status_code >= 400:
                return response_data, status_code

            # Check format parameter (default to JSON)
            format_type = request.args.get('format', 'json').lower()

            if format_type == 'csv':
                # Convert to CSV
                if status_code == 204:
                    return '', 204

                csv_data = convert_to_csv(response_data['passList'], response_data)
                return Response(
                    csv_data,
                    mimetype='text/csv',
                    headers={'Content-Disposition': f'attachment;filename=passanalysis_{stationOpID}_{tagOpID}.csv'}
                )
            else:
                return response_data, status_code

        except Exception as e:
            return {"message": f"Unexpected error: {str(e)}"}, 500

# Κόστος διελεύσεων για συγκεκριμένο operator
class PassesCost(Resource):
    def get(self, tollOpID, tagOpID, date_from, date_to):
        try:
            # Authenticate request
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return auth_response

            # Get user info
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user:
                return {"message": "User not found"}, 401

            # Get data from service
            response_data, status_code = passes_cost(
                tollOpID,
                tagOpID,
                date_from,
                date_to,
                user_id=user_id,
                is_admin=bool(user.admin)
            )

            # If error response, return it
            if status_code >= 400:
                return response_data, status_code

            # Check format parameter (default to JSON)
            format_type = request.args.get('format', 'json').lower()

            if format_type == 'csv':
                # Convert to CSV (adjust for single-item response)
                csv_data = f"tollOpID,tagOpID,requestTimestamp,periodFrom,periodTo,nPasses,passesCost\n"
                csv_data += f"{response_data['tollOpID']},{response_data['tagOpID']},{response_data['requestTimestamp']},"
                csv_data += f"{response_data['periodFrom']},{response_data['periodTo']},{response_data['nPasses']},{response_data['passesCost']}"
                return Response(
                    csv_data,
                    mimetype='text/csv',
                    headers={'Content-Disposition': f'attachment;filename=passescost_{tollOpID}_{tagOpID}.csv'}
                )
            else:
                return response_data, status_code

        except Exception as e:
            return {"message": f"Unexpected error: {str(e)}"}, 500

# Χρεώσεις από άλλους λειτουργούς για συγκεκριμένο operator
class ChargesBy(Resource):
    def get(self, tollOpID, date_from, date_to):
        try:
            # Authenticate request
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return auth_response

            # Get user info
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user:
                return {"message": "User not found"}, 401

            # Get data from service
            response_data, status_code = charges_by(
                tollOpID,
                date_from,
                date_to,
                user_id=user_id,
                is_admin=bool(user.admin)
            )

            # If error response, return it
            if status_code >= 400:
                return response_data, status_code

            # Check format parameter (default to JSON)
            format_type = request.args.get('format', 'json').lower()

            if format_type == 'csv':
                # Convert to CSV
                if not response_data.get('vOpList'):
                    return '', 204

                csv_data = convert_to_csv(response_data['vOpList'], response_data)
                return Response(
                    csv_data,
                    mimetype='text/csv',
                    headers={'Content-Disposition': f'attachment;filename=chargesby_{tollOpID}.csv'}
                )
            else:
                return response_data, status_code

        except Exception as e:
            return {"message": f"Unexpected error: {str(e)}"}, 500


class OwedBy(Resource):
    def get(self, tagOpID, date_from, date_to):
        """
        GET endpoint to retrieve amounts owed by a tag operator to other operators.
        """
        try:
            # Authenticate request
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return auth_response

            # Get user info
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user:
                return {"message": "User not found"}, 401

            # Get data from service
            response_data, status_code = owedby_service(
                tagOpID,
                date_from,
                date_to,
                user_id=user_id,
                is_admin=bool(user.admin)
            )

            # If error response, return it
            if status_code >= 400:
                return response_data, status_code

            # Check format parameter (default to JSON)
            format_type = request.args.get('format', 'json').lower()

            if format_type == 'csv':
                # Convert to CSV
                if not response_data.get('tOpList'):  # Check if tOpList is empty
                    return '', 204

                # Use your provided convert_to_csv function
                csv_data = convert_to_csv(
                    response_data['tOpList'],  # Data list (tOpList)
                    extra_data={
                        "tagOpID": response_data["tagOpID"],
                        "requestTimestamp": response_data["requestTimestamp"],
                        "periodFrom": response_data["periodFrom"],
                        "periodTo": response_data["periodTo"]
                    }  # Additional metadata
                )
                return Response(
                    csv_data,
                    mimetype='text/csv',
                    headers={'Content-Disposition': f'attachment;filename=owedby_{tagOpID}.csv'}
                )
            else:
                return response_data, status_code

        except Exception as e:
            return {"message": f"Unexpected error: {str(e)}"}, 500


class SettleDebts(Resource):
    def post(self, TagOpID, tollOpID, date_from, date_to):
        """
        POST endpoint to settle debts between a tag operator and a 
        specific toll operator in a date range.
        """
        try:
            # Authenticate request
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return auth_response

            # Get user info
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user:
                return {"message": "User not found"}, 401

            # Call the service function to settle debts
            response_data, status_code = settledebts_service(
                TagOpID,
                tollOpID,
                date_from,
                date_to,
                user_id=user_id,
                is_admin=bool(user.admin)
            )

            if status_code >= 400:
                return response_data, status_code

            # Handle the optional format parameter (CSV or JSON)
            format_type = request.args.get('format', 'json').lower()

            # Check if there are deleted rows
            if response_data['deleted_rows'] == 0:
                # If no rows were deleted, return 204 No Content
                return '', 204

            if format_type == 'csv':
                # Prepare the CSV data for response (with headers)
                csv_data = convert_to_csv(
                    data=[],  # Empty list since we're just confirming the debt settlement
                    extra_data={
                        "tagOpID": response_data['tagOpID'],
                        "tollOpID": response_data['tollOpID'],
                        "date_from": response_data['date_from'],
                        "date_to": response_data['date_to'],
                        "deleted_rows": response_data['deleted_rows']
                    }
                )
                return Response(
                    csv_data,
                    mimetype='text/csv',
                    headers={'Content-Disposition': f'attachment;filename=settle_debts_{TagOpID}_{tollOpID}.csv'}
                )
            else:
                # Return the response data in JSON format
                return response_data, status_code

        except Exception as e:
            # Log the error for debugging purposes
            logging.error(f"Error occurred: {str(e)}", exc_info=True)

            # Return a more descriptive error message
            return {"message": f"Unexpected error: {str(e)}"}, 500
        
class OperatorPassSummary(Resource):
    def get(self, OpID, date_from, date_to):
        """
        GET endpoint to retrieve a summary of toll station passes for a given operator.
        Supports both JSON and CSV formats via the 'format' query parameter.
        """
        try:
            # Authenticate request
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return auth_response

            # Get user info
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user:
                return {"message": "User not found"}, 401

            # Validate operator ID
            operator = Operator.query.filter_by(operator_id=OpID).first()
            if not operator:
                return {"message": "Operator not found"}, 404

            # Check authorization if not admin
            if not user.admin and user_id != operator.user_id:
                return {"message": "Unauthorized access to this operator's data"}, 401

            # Validate date format
            try:
                start_date = datetime.datetime.strptime(date_from, '%Y%m%d')
                end_date = datetime.datetime.strptime(date_to, '%Y%m%d')
                end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=999999)
            except ValueError:
                return {"message": "Invalid date format. Use YYYYMMDD"}, 400

            # Fetch pass summary data
            response_data, status_code = operator_pass_summary_service(OpID, start_date, end_date)

            # If error response, return it
            if status_code >= 400:
                return response_data, status_code

            # Check format parameter (default to JSON)
            format_type = request.args.get('format', 'json').lower()

            if format_type == 'csv':
                # Convert to CSV using tollStations as the main data list
                csv_data = convert_to_csv(
                    response_data.get('tollStations', []),  # Main data list
                    extra_data={
                        "operatorID": response_data["operatorID"],
                        "requestTimestamp": response_data["requestTimestamp"],
                        "periodFrom": response_data["periodFrom"],
                        "periodTo": response_data["periodTo"]
                    }
                )

                # Return CSV response with appropriate headers
                return Response(
                    csv_data,
                    mimetype='text/csv',
                    headers={'Content-Disposition': f'attachment;filename=operator_passes_{OpID}.csv'}
                )
            else:
                return response_data, status_code

        except Exception as e:
            traceback.print_exc()
            return {"message": f"Unexpected error: {str(e)}"}, 500
        
class OperatorByUsername(Resource):
    def get(self, username):
        """
        GET endpoint to retrieve the OpID of the operator based on the provided username in the URL.
        Requires a valid authentication token in the header. Returns data in JSON or CSV format.
        """
        try:
            # Authenticate request
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return auth_response

            # Call the service function to get the operator's OpID
            response_data, status_code = get_operator_by_username(username, auth_response)
            
            # Check the format query parameter (default to 'json')
            format_type = request.args.get('format', 'json').lower()

            if format_type == 'csv':
                # Remove 'OpID' from the response data to avoid duplication
                operator_data = {"OpID": response_data["OpID"]}  # The 'OpID' is added in extra_data
                csv_data = convert_to_csv([operator_data], extra_data=None)

                # Return the CSV data as a response with appropriate headers
                return Response(
                    csv_data,
                    mimetype='text/csv',
                    headers={'Content-Disposition': f'attachment;filename=operator_{username}_OpID.csv'}
                )
            else:
                # Return JSON by default
                return response_data, status_code

        except Exception as e:
            traceback.print_exc()
            return {"message": f"Unexpected error: {str(e)}"}, 500

# Προσθήκη των νέων endpoints στην εφαρμογή Flask

api.add_resource(Login, "/api/login")
api.add_resource(Logout, "/api/logout")
api.add_resource(Healthcheck, "/api/admin/healthcheck")
api.add_resource(ResetStations, "/api/admin/resetstations")
api.add_resource(ResetPasses, "/api/admin/resetpasses")
api.add_resource(AddPasses, "/api/admin/addpasses")
api.add_resource(TollStationPasses, "/api/tollStationPasses/<string:tollStationID>/<string:date_from>/<string:date_to>")
api.add_resource(PassAnalysis, "/api/passAnalysis/<string:stationOpID>/<string:tagOpID>/<string:date_from>/<string:date_to>")
api.add_resource(PassesCost, "/api/passesCost/<string:tollOpID>/<string:tagOpID>/<string:date_from>/<string:date_to>")
api.add_resource(ChargesBy, "/api/chargesBy/<string:tollOpID>/<string:date_from>/<string:date_to>")
api.add_resource(OwedBy, "/api/owedBy/<string:tagOpID>/<string:date_from>/<string:date_to>")
api.add_resource(SettleDebts, "/api/settleDebts/<string:TagOpID>/<string:tollOpID>/<string:date_from>/<string:date_to>")
api.add_resource(OperatorPassSummary, "/api/operatorPassSummary/<string:OpID>/<string:date_from>/<string:date_to>")
api.add_resource(OperatorByUsername, "/api/operatorID/<string:username>")
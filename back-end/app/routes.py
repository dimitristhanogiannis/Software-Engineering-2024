#Εδω θα ορίζουμε όλα τα endpoints

from flask import jsonify, request, Response
from flask_restful import Resource
from app import api
from app import db
from app.models import Admin, User 
from app.services import login_service, logout_service, healthcheck_service, authenticate, reset_stations, reset_passes, toll_station_passes #, add_passes, toll_station_passes, pass_analysis, passes_cost, charges_by
import traceback
import csv
import io
from flask import request



# Συνάρτηση για τη μετατροπή σε CSV
def convert_to_csv(data):
    if isinstance(data, list) and len(data) > 0:
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=data[0].keys(), delimiter=',')
        writer.writeheader()
        writer.writerows(data)
        output.seek(0)
        return output.getvalue()
    return ""

# Base URL: https://localhost:9115/api



class Login(Resource):
    def post(self):
        try:
            # Check Content-Type header
            if request.content_type != 'application/x-www-form-urlencoded':
                return {'message': 'Content-Type must be application/x-www-form-urlencoded'}, 400

            # Extract parameters from form data
            username = request.form.get('username')
            password = request.form.get('password')

            if not username or not password:
                return {'message': 'Username and password are required'}, 400

            # Pass the data to the login service
            posted_data = {'username': username, 'password': password}
            return login_service(posted_data)
        except Exception as e:
            traceback.print_exc()
            return {
                'message': 'An error occurred',
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Endpoint για Logout
class Logout(Resource):
    def post(self):
        try:
            token = request.headers.get('X-OBSERVATORY-AUTH')
            if not token:
                return {"message": "Missing token"}, 401
            
            # Call logout_service and check its response
            logout_response = logout_service(token)
            
            # If logout_service returns an error response, return that
            if isinstance(logout_response, tuple):
                return logout_response
            
            # Otherwise, return 200 OK with empty response body
            return {}, 200  
        
        except Exception as e:
            traceback.print_exc()
            return {
                'message': 'An error occurred',
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500



class Healthcheck(Resource):
    def get(self):
        try:
            # Authenticate first
            auth_response = authenticate()

            # Check if authenticate() returns an error response
            if isinstance(auth_response, tuple):
                return auth_response  # authenticate() already returns a proper response

            # Check if the authenticated user is an admin
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user or not user.admin:  # Assuming you have a relationship to an Admin model
                return {"message": "Unauthorized"}, 401

            # Now proceed with healthcheck 
            status = healthcheck_service()

            # Return the response with appropriate status code
            if status.get("status") == "OK":
                return status, 200
            else:
                return status, 500

        except Exception as e:
            return {"message": f"Unexpected error: {str(e)}"}, 500



        
# Endpoint για επαναφορά των σταθμών διοδίων
class ResetStations(Resource):
    def post(self):
        try:
            # Authenticate the request first, only allow admin access
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return auth_response

            # Check if the user is admin
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user or not user.admin:
                return {"message": "Unauthorized"}, 401

            status = reset_stations()

            if status['status'] == 'OK':
                return jsonify(status), 200
            else:
                return jsonify(status), 500  # Return the status dictionary directly with 500 status code
        except Exception as e:
            traceback.print_exc()
            return {
                'message': 'An error occurred',
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

class ResetPasses(Resource):
    def post(self):
        try:
            # Authenticate and check admin
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return auth_response
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user or not user.admin:
                return {"status": "failed", "info": "Unauthorized access"}, 401

            # Reset passes
            try:
                result = reset_passes()  # Ensure this function handles DB commits/rollbacks
                db.session.commit()
                return result, 200
            except Exception as e:
                db.session.rollback()  # Rollback transaction on error
                return {"status": "failed", "info": str(e)}, 500
        except Exception as e:
            return {"status": "failed", "info": f"Unexpected error: {str(e)}"}, 500
        finally:
            db.session.close()  # Close the session

# Endpoint για προσθήκη διελεύσεων
class AddPasses(Resource):
    def post(self):
        try:
            status = add_passes()

            if status['status'] == 'OK':
                return jsonify(status), 200
            else:
                return jsonify(status), 400
        except Exception as e:
            traceback.print_exc()
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Διαχείριση διελεύσεων για συγκεκριμένο σταθμό
class TollStationPasses(Resource):
    def get(self, tollStationID, date_from, date_to):
        """
        GET endpoint for retrieving passes for a specific toll station.
        Requires authentication and proper authorization.
        
        Args:
            tollStationID (str): ID of the toll station
            date_from (str): Start date in YYYYMMDD format
            date_to (str): End date in YYYYMMDD format
            
        Returns:
            Response object with pass data in requested format (JSON/CSV)
        """
        try:
            # Step 1: Authenticate the user
            auth_response = authenticate()
            if isinstance(auth_response, tuple):
                return auth_response
            
            # Step 2: Retrieve user and verify permissions
            user_id = auth_response.get("user_id")
            user = User.query.get(user_id)
            if not user:
                return {"message": "User not found"}, 401
            
            # Check if user is admin or operator
            is_admin = bool(user.admin)
            operator = user.operator  # Get operator relationship

            # Step 3: Validate input parameters
            if not all([tollStationID, date_from, date_to]):
                return {"message": "Missing required parameters"}, 400

            # Step 4: Get the pass data
            result = toll_station_passes(
                station_id=tollStationID,
                date_from=date_from,
                date_to=date_to,
                operator_id=operator,
                is_admin=is_admin
            )
            
            # Handle error responses from service
            if isinstance(result, tuple):
                return result
            
            # Handle no content case
            if result is None:
                return {}, 204
            
            # Step 5: Format response according to request
            format_param = request.args.get('format', default='json')
            
            if format_param.lower() == 'csv':
                if not result.get('passList'):
                    return "", 204
                csv_data = convert_to_csv(result['passList'])
                return Response(
                    csv_data,
                    mimetype='text/csv',
                    headers={
                        "Content-Disposition": f"attachment; filename=passes_{tollStationID}_{date_from}_{date_to}.csv"
                    }
                )
            
            return jsonify(result), 200

        except Exception as e:
            traceback.print_exc()
            return {
                "message": "An internal server error occurred",
                "error": str(e)
            }, 500



# Ανάλυση διελεύσεων μεταξύ operators
class PassAnalysis(Resource):
    def get(self, stationOpID, tagOpID, date_from, date_to):
        try:
            format_param = request.args.get('format', default='json')
            result = pass_analysis(stationOpID, tagOpID, date_from, date_to)

            if format_param == 'csv':
                csv_data = convert_to_csv(result)
                return Response(csv_data, mimetype='text/csv')
            else:
                return jsonify(result), 200
        except Exception as e:
            traceback.print_exc()
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Κόστος διελεύσεων για συγκεκριμένο operator
class PassesCost(Resource):
    def get(self, tollOpID, tagOpID, date_from, date_to):
        try:
            format_param = request.args.get('format', default='json')
            result = passes_cost(tollOpID, tagOpID, date_from, date_to)

            if format_param == 'csv':
                csv_data = convert_to_csv(result)
                return Response(csv_data, mimetype='text/csv')
            else:
                return jsonify(result), 200
        except Exception as e:
            traceback.print_exc()
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

# Χρεώσεις από άλλους λειτουργούς για συγκεκριμένο operator
class ChargesBy(Resource):
    def get(self, tollOpID, date_from, date_to):
        try:
            format_param = request.args.get('format', default='json')
            result = charges_by(tollOpID, date_from, date_to)

            if format_param == 'csv':
                csv_data = convert_to_csv(result)
                return Response(csv_data, mimetype='text/csv')
            else:
                return jsonify(result), 200
        except Exception as e:
            traceback.print_exc()
            return {
                'message': 'An error occurred', 
                'error': str(e),
                'detailed_error': traceback.format_exc()
            }, 500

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
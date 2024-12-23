#Εδω θα ορίζουμε όλα τα endpoints

from flask import jsonify, request, Response
from flask_restful import Resource
from app import api
from app.services import login_service, logout_service, healthcheck#, reset_stations, reset_passes, add_passes, toll_station_passes, pass_analysis, passes_cost, charges_by
import traceback
import csv
import io
from flask import request
import pymysql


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
            username = request.headers.get("Username")
            password = request.headers.get("Password")
            
            if not username or not password:
                return {
                    "status": "failed",
                    "dbconnection": "mysql://root@localhost/soft_eng_tolls"
                }, 401

            connection = pymysql.connect(
                host="localhost",
                user="root",
                password="",
                database="soft_eng_tolls",
            )
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT 1 
                        FROM admin
                        JOIN users ON admin.user_id = users.user_id
                        WHERE username = %s AND pass = %s
                        """,
                        (username, password),
                    )
                    result = cursor.fetchone()
                
                if not result:
                    return {
                        "status": "failed",
                        "dbconnection": "mysql://root@localhost/soft_eng_tolls"
                    }, 401

                status = healthcheck()
                return status, 200 if status['status'] == 'OK' else 401
            finally:
                connection.close()
        except Exception as e:
            traceback.print_exc()
            return {
                "status": "failed",
                "dbconnection": "mysql://root@localhost/soft_eng_tolls"
            }, 500

        
# Endpoint για επαναφορά των σταθμών διοδίων
class ResetStations(Resource):
    def post(self):
        try:
            status = reset_stations()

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

# Endpoint για επαναφορά διελεύσεων
class ResetPasses(Resource):
    def post(self):
        try:
            status = reset_passes()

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
        try:
            format_param = request.args.get('format', default='json')
            result = toll_station_passes(tollStationID, date_from, date_to)
            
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



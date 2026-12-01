from flask_cors import CORS
from flask import Flask, jsonify
from database.connection import get_db_connection
from routes.servers import server_bp
from routes.health import health_bp
app = Flask(__name__)
CORS(app, resources={
    r"/api/*": {"origins": "http://localhost:5001"}
})
# Register server routes
app.register_blueprint(server_bp)
app.register_blueprint(health_bp)

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to ServerWatch API",
        "status": "Running"
    })


@app.route("/db-test", methods=["GET"])
def database_test():
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT version();")
        database_version = cursor.fetchone()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Database connection successful",
            "database_version": database_version[0]
        })

    except Exception as error:
        return jsonify({
            "message": "Database connection failed",
            "error": str(error)
        }), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

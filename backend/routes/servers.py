
from flask import Blueprint, request, jsonify
from database.connection import get_db_connection

server_bp = Blueprint("servers", __name__)


# POST: Register a new server
@server_bp.route("/api/servers", methods=["POST"])
def add_server():

    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    name = data.get("name")
    hostname = data.get("hostname")
    port = data.get("port")
    environment = data.get("environment")
    description = data.get("description")

    if not all([name, hostname, port, environment]):
        return jsonify({"error": "Required fields are missing"}), 400

    if not isinstance(port, int) or not 1 <= port <= 65535:
        return jsonify({"error": "Invalid port"}), 400

    if environment not in ["Development", "Testing", "Production"]:
        return jsonify({"error": "Invalid environment"}), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO servers
            (name, hostname, port, environment, description)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, name, hostname, port,
                      environment, description, created_at;
        """

        cursor.execute(query, (
            name, hostname, port, environment, description
        ))

        row = cursor.fetchone()
        connection.commit()

        return jsonify({
            "message": "Server registered successfully",
            "server": {
                "id": row[0],
                "name": row[1],
                "hostname": row[2],
                "port": row[3],
                "environment": row[4],
                "description": row[5],
                "created_at": row[6].isoformat()
            }
        }), 201

    except Exception as error:
        if connection:
            connection.rollback()

        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# GET: Retrieve all servers
@server_bp.route("/api/servers", methods=["GET"])
def get_servers():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, name, hostname, port,
                   environment, description, created_at
            FROM servers
            ORDER BY id;
        """)

        rows = cursor.fetchall()

        servers = [{
            "id": row[0],
            "name": row[1],
            "hostname": row[2],
            "port": row[3],
            "environment": row[4],
            "description": row[5],
            "created_at": row[6].isoformat()
        } for row in rows]

        return jsonify({
            "total_servers": len(servers),
            "servers": servers
        }), 200

    except Exception as error:
        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# GET: Retrieve one server by ID
@server_bp.route("/api/servers/<int:server_id>", methods=["GET"])
def get_server(server_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, name, hostname, port,
                   environment, description, created_at
            FROM servers
            WHERE id = %s;
        """, (server_id,))

        row = cursor.fetchone()

        if row is None:
            return jsonify({"error": "Server not found"}), 404

        server = {
            "id": row[0],
            "name": row[1],
            "hostname": row[2],
            "port": row[3],
            "environment": row[4],
            "description": row[5],
            "created_at": row[6].isoformat()
        }

        return jsonify(server), 200

    except Exception as error:
        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# PUT: Update an existing server
@server_bp.route("/api/servers/<int:server_id>", methods=["PUT"])
def update_server(server_id):

    connection = None
    cursor = None

    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "Request body is required"}), 400

        name = data.get("name")
        hostname = data.get("hostname")
        port = data.get("port")
        environment = data.get("environment")
        description = data.get("description")

        if not all([name, hostname, port, environment]):
            return jsonify({"error": "Required fields are missing"}), 400

        if not isinstance(port, int) or not 1 <= port <= 65535:
            return jsonify({"error": "Invalid port"}), 400

        if environment not in ["Development", "Testing", "Production"]:
            return jsonify({"error": "Invalid environment"}), 400

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE servers
            SET name = %s,
                hostname = %s,
                port = %s,
                environment = %s,
                description = %s
            WHERE id = %s
            RETURNING id, name, hostname, port,
                      environment, description, created_at;
        """, (
            name, hostname, port, environment,
            description, server_id
        ))

        row = cursor.fetchone()

        if row is None:
            connection.rollback()
            return jsonify({"error": "Server not found"}), 404

        connection.commit()

        server = {
            "id": row[0],
            "name": row[1],
            "hostname": row[2],
            "port": row[3],
            "environment": row[4],
            "description": row[5],
            "created_at": row[6].isoformat()
        }

        return jsonify({
            "message": "Server updated successfully",
            "server": server
        }), 200

    except Exception as error:
        if connection:
            connection.rollback()

        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()



# DELETE: Remove a server by ID
@server_bp.route("/api/servers/<int:server_id>", methods=["DELETE"])
def delete_server(server_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM servers
            WHERE id = %s
            RETURNING id, name;
        """, (server_id,))

        row = cursor.fetchone()

        if row is None:
            return jsonify({
                "error": "Server not found"
            }), 404

        connection.commit()

        return jsonify({
            "message": "Server deleted successfully",
            "deleted_server": {
                "id": row[0],
                "name": row[1]
            }
        }), 200

    except Exception as error:
        if connection:
            connection.rollback()

        return jsonify({
            "error": "Failed to delete server",
            "details": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()



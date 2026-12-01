import socket
import time	


from flask import Blueprint, jsonify
from database.connection import get_db_connection

health_bp = Blueprint("health", __name__)



def check_server(hostname, port, timeout=3):

    start_time = time.perf_counter()

    try:
        with socket.create_connection(
            (hostname, port),
            timeout=timeout
        ):
            end_time = time.perf_counter()

            response_time = round(
                (end_time - start_time) * 1000
            )

            return {
                "status": "Online",
                "response_time_ms": response_time,
                "message": "TCP connection successful"
            }

    except (socket.timeout, OSError) as error:

        return {
            "status": "Offline",
            "response_time_ms": None,
            "message": str(error)
        }


@health_bp.route("/api/servers/<int:server_id>/check", methods=["POST"])
def run_health_check(server_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Step 1: Retrieve server details
        cursor.execute("""
            SELECT hostname, port
            FROM servers
            WHERE id = %s;
        """, (server_id,))

        server = cursor.fetchone()

        if server is None:
            return jsonify({
                "error": "Server not found"
            }), 404

        hostname = server[0]
        port = server[1]

        # Step 2: Check TCP connectivity
        result = check_server(hostname, port)

        # Step 3: Save health-check result
        cursor.execute("""
            INSERT INTO health_checks
            (server_id, status, response_time_ms, message)
            VALUES (%s, %s, %s, %s)
            RETURNING id, checked_at;
        """, (
            server_id,
            result["status"],
            result["response_time_ms"],
            result["message"]
        ))

        check_record = cursor.fetchone()

        connection.commit()

        # Step 4: Return the result
        return jsonify({
            "server_id": server_id,
            "hostname": hostname,
            "port": port,
            "status": result["status"],
            "response_time_ms": result["response_time_ms"],
            "message": result["message"],
            "check_id": check_record[0],
            "checked_at": check_record[1].isoformat()
        }), 200

    except Exception as error:

        if connection:
            connection.rollback()

        return jsonify({
            "error": "Health check failed",
            "details": str(error)
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()

@health_bp.route("/api/servers/<int:server_id>/checks", methods=["GET"])
def get_health_check_history(server_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Verify that the server exists
        cursor.execute("""
            SELECT id
            FROM servers
            WHERE id = %s;
        """, (server_id,))

        server = cursor.fetchone()

        if server is None:
            return jsonify({"error": "Server not found"}), 404

        # Retrieve health-check history
        cursor.execute("""
            SELECT id, status, response_time_ms, checked_at, message
            FROM health_checks
            WHERE server_id = %s
            ORDER BY checked_at DESC;
        """, (server_id,))

        records = cursor.fetchall()

        history = []

        for record in records:
            history.append({
                "check_id": record[0],
                "status": record[1],
                "response_time_ms": record[2],
                "checked_at": record[3].isoformat(),
                "message": record[4]
            })

        return jsonify({
            "server_id": server_id,
            "total_checks": len(history),
            "history": history
        }), 200

    except Exception as error:
        return jsonify({
            "error": "Unable to retrieve health-check history",
            "details": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


@health_bp.route("/api/dashboard/summary", methods=["GET"])
def get_dashboard_summary():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_servers,

                COUNT(*) FILTER (
                    WHERE latest.status = 'Online'
                ) AS online_servers,

                COUNT(*) FILTER (
                    WHERE latest.status = 'Offline'
                ) AS offline_servers,

                COUNT(*) FILTER (
                    WHERE latest.status IS NULL
                ) AS never_checked_servers

            FROM servers s

            LEFT JOIN LATERAL (
                SELECT status
                FROM health_checks
                WHERE server_id = s.id
                ORDER BY checked_at DESC, id DESC
                LIMIT 1
            ) latest ON TRUE;
        """)

        summary = cursor.fetchone()

        return jsonify({
            "total_servers": summary[0],
            "online_servers": summary[1],
            "offline_servers": summary[2],
            "never_checked_servers": summary[3]
        }), 200

    except Exception as error:
        return jsonify({
            "error": "Unable to retrieve dashboard summary",
            "details": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()

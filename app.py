import os
import time
import psycopg2
from flask import Flask, jsonify

app = Flask(__name__)


def get_db_conn():
    return psycopg2.connect(
        host=os.environ["PGHOST"],
        port=os.environ.get("PGPORT", "5432"),
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"],
    )


def wait_for_db(retries=10, delay=3):
    for i in range(retries):
        try:
            conn = get_db_conn()
            conn.close()
            print("Database is ready.")
            return
        except Exception as e:
            print(f"Waiting for database... ({i+1}/{retries}): {e}")
            time.sleep(delay)
    raise RuntimeError("Could not connect to database after multiple retries.")


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/db")
def db_check():
    try:
        conn = get_db_conn()
        cur = conn.cursor()
        cur.execute("SELECT version();")
        version = cur.fetchone()[0]
        cur.close()
        conn.close()
        return jsonify({"status": "connected", "pg_version": version})
    except Exception as e:
        return jsonify({"status": "error", "detail": str(e)}), 500


if __name__ == "__main__":
    wait_for_db()
    app.run(host="0.0.0.0", port=5000)

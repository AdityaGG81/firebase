from flask import Flask, render_template, request, jsonify

import firebase_admin
from firebase_admin import credentials, auth

from google.cloud import datastore

app = Flask(__name__)

# Firebase Admin SDK
cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred)

# Datastore client
datastore_client = datastore.Client()

@app.route("/")
def home():
    return render_template("login.html")

@app.route("/verify", methods=["POST"])
def verify():

    try:
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return jsonify({"error": "No token"}), 401

        token = auth_header.split("Bearer ")[1]

        # verify firebase token
        decoded_token = auth.verify_id_token(token)

        uid = decoded_token["uid"]
        email = decoded_token.get("email")

        # store in datastore
        key = datastore_client.key("User", uid)

        entity = datastore.Entity(key=key)

        entity.update({
            "email": email
        })

        datastore_client.put(entity)

        return jsonify({
            "message": "User verified and stored",
            "uid": uid,
            "email": email
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 401


if __name__ == "__main__":
    app.run(debug=True)
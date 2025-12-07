from google.oauth2 import service_account
from google.auth.transport.requests import Request
from flask import jsonify, Request as FlaskRequest
import requests
import json

SERVICE_ACCOUNT_FILE = "service-account.json"   
PROJECT_ID = "galexi-eebbe"


def get_access_token():
    creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=["https://www.googleapis.com/auth/firebase.messaging"]
    )
    creds.refresh(Request())
    return creds.token


def sendFcmNotification(request: FlaskRequest):
    body = request.get_json(silent=True) or {}

    token = body.get("token")
    title = body.get("title", "New Notification")
    body_text = body.get("body", "")

    if not token:
        return jsonify({"error": "token required"}), 400

    access_token = get_access_token()

    url = f"https://fcm.googleapis.com/v1/projects/{PROJECT_ID}/messages:send"

    message = {
        "message": {
            "token": token,
            "notification": {
                "title": title,
                "body": body_text
            },

            "android": {
                "priority": "HIGH",
                "notification": {
                    "channel_id": "high_importance_channel",
                    "visibility": "PUBLIC",
                    "default_sound": True
                }
            },

            "apns": {
                "headers": {
                    "apns-priority": "10"
                },
                "payload": {
                    "aps": {
                        "alert": {"title": title, "body": body_text},
                        "sound": "default"
                    }
                }
            }
        }
    }

    res = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        },
        json=message
    )

    return jsonify({
        "status": res.status_code,
        "response": res.text
    }), res.status_code

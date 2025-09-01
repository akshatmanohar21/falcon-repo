import falcon
import json
from bson import ObjectId
from db import db
from logger import logger
from HelperFunctions.script import serialize_mongo_ids


class UsersResource:
    def on_get(self, req, resp):
        users = list(db.users.find())
        resp.media = [serialize_mongo_ids(u) for u in users]
        resp.status = falcon.HTTP_200

    def on_post(self, req, resp):
        try:
            data = req.get_media() if hasattr(req, "get_media") else json.load(req.bounded_stream)
            if not data or "name" not in data or "email" not in data:
                resp.status = falcon.HTTP_400
                resp.media = {"error": "missing fields: name, email"}
                return

            result = db.users.insert_one(data)
            data["_id"] = str(result.inserted_id)
            resp.media = data
            resp.status = falcon.HTTP_201
            logger.info(f"Created user {data['_id']}")
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            resp.status = falcon.HTTP_400
            resp.media = {"error": str(e)}


class UsersResourceByID:
    def on_get(self, req, resp, user_id):
        try:
            user = db.users.find_one({"_id": ObjectId(user_id)})
            if user:
                resp.media = serialize_mongo_ids(user)
                resp.status = falcon.HTTP_200
                logger.info(f"Fetched user {user_id}")
            else:
                resp.status = falcon.HTTP_404
                resp.media = {"error": "User not found"}
                logger.warning(f"User {user_id} not found")
        except Exception as e:
            logger.error(f"Error fetching user {user_id}: {e}")
            resp.status = falcon.HTTP_400
            resp.media = {"error": str(e)}

    def on_put(self, req, resp, user_id):
        try:
            data = req.get_media() if hasattr(req, "get_media") else json.load(req.bounded_stream)
            result = db.users.update_one({"_id": ObjectId(user_id)}, {"$set": data})
            if result.matched_count:
                updated = db.users.find_one({"_id": ObjectId(user_id)})
                resp.media = serialize_mongo_ids(updated)
                resp.status = falcon.HTTP_200
                logger.info(f"Updated user {user_id}")
            else:
                resp.status = falcon.HTTP_404
                resp.media = {"error": "User not found"}
                logger.warning(f"Tried to update missing user {user_id}")
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {e}")
            resp.status = falcon.HTTP_400
            resp.media = {"error": str(e)}

    def on_delete(self, req, resp, user_id):
        try:
            result = db.users.delete_one({"_id": ObjectId(user_id)})
            if result.deleted_count:
                resp.media = {"message": "User deleted"}
                resp.status = falcon.HTTP_200
                logger.info(f"Deleted user {user_id}")
            else:
                resp.media = {"error": "User not found"}
                resp.status = falcon.HTTP_404
                logger.warning(f"Tried to delete missing user {user_id}")
        except Exception as e:
            logger.error(f"Error deleting user {user_id}: {e}")
            resp.status = falcon.HTTP_400
            resp.media = {"error": str(e)}

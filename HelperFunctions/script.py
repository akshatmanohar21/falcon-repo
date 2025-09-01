from bson import ObjectId

def serialize_mongo_ids(obj_id):
    """Recursively convert Mongo ObjectId fields to strings so they're JSON-serializable."""
    if isinstance(obj_id,dict):
        return {k: serialize_mongo_ids(v) for k, v in obj_id.items()}
    if isinstance(obj_id, list):
        return [serialize_mongo_ids(v) for v in obj_id]
    if isinstance(obj_id, ObjectId):
        return str(obj_id)
    return obj_id
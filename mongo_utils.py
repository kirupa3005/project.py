"""Utility functions for connecting to MongoDB with pymongo."""
from pymongo import MongoClient
from django.conf import settings


def get_collection():
    """Return the MongoDB collection configured in Django settings."""
    mongo_settings = settings.MONGODB_SETTINGS
    client = MongoClient(mongo_settings["uri"], serverSelectionTimeoutMS=3000)
    database = client[mongo_settings["database"]]
    collection = database[mongo_settings["collection"]]
    return collection

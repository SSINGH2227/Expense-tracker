from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
import sys

# Removing the < > brackets from the password provided in history
uri = "mongodb+srv://callsumeet01_db_user:vijshpViXhMBiT6r@clustertest.3pger30.mongodb.net/?appName=Clustertest"

# Create a new client and connect to the server
client = MongoClient(uri, server_api=ServerApi('1'))

# Send a ping to confirm a successful connection
try:
    print(f"Attempting to connect to: {uri.split('@')[1]}") # Print host only for security
    client.admin.command('ping')
    print("Pinged your deployment. You successfully connected to MongoDB!")
except Exception as e:
    print(f"Connection failed: {e}")
    sys.exit(1)

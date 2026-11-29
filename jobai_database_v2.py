import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Load database configuration
load_dotenv()

# Read MongoDB connection details
MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME")

# Connect to MongoDB
client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=5000
)

# Select our database
database = client[DATABASE_NAME]

# Select our collection
applications_collection = database["applications"]


# Function to check database connection
def check_database_connection():
    try:
        client.admin.command("ping")
        print("MongoDB connection successful!")
        print("Database:", DATABASE_NAME)
        print("Collection: applications")
        return True

    except Exception as error:
        print("MongoDB connection failed!")
        print("Error:", error)
    
        return False


if __name__ == "__main__":
    check_database_connection()
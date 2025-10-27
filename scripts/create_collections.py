#!/usr/bin/env python3
"""
Script to create Astra DB collections for Marcus Aurelius AI
"""

import os
from astrapy import DataAPIClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_collections():
    """Create the required collections in Astra DB"""
    
    # Get credentials
    token = os.getenv("ASTRA_DB_TOKEN")
    endpoint = os.getenv("ASTRA_DB_API_ENDPOINT")
    
    if not token or not endpoint:
        print("❌ Astra DB credentials not found in .env file")
        return False
    
    try:
        # Create client
        client = DataAPIClient()
        database = client.get_database(endpoint, token=token)
        
        print("✅ Connected to Astra DB")
        
        # Collections to create
        collections = [
            {
                "name": "philosophical_profiles",
                "description": "Stores user philosophical profiles"
            },
            {
                "name": "personal_reflections", 
                "description": "Stores user personal reflections for RAG"
            }
        ]
        
        for collection_info in collections:
            collection_name = collection_info["name"]
            description = collection_info["description"]
            
            try:
                # Try to get existing collection first
                existing_collection = database.get_collection(collection_name)
                print(f"✅ Collection '{collection_name}' already exists")
                
            except Exception:
                # Collection doesn't exist, create it
                print(f"🔨 Creating collection: {collection_name}")
                print(f"   Description: {description}")
                
                # Create collection with vector support
                new_collection = database.create_collection(collection_name)
                print(f"✅ Collection '{collection_name}' created successfully")
        
        print("\n🎉 All collections are ready!")
        return True
        
    except Exception as e:
        print(f"❌ Error creating collections: {e}")
        return False

if __name__ == "__main__":
    print("🏛️ Marcus Aurelius AI - Collection Setup")
    print("=" * 50)
    
    success = create_collections()
    
    if success:
        print("\n✅ Collections setup complete!")
        print("You can now run the Streamlit application:")
        print("   streamlit run main.py")
    else:
        print("\n❌ Collection setup failed.")
        print("Please check your Astra DB credentials and try again.")



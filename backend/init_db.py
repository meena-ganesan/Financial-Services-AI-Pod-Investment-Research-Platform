import sqlite3
import sys
import os

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.financial_db_manager import FinancialDataManager

def initialize_database():
    """Initialize the financial database using the comprehensive database manager"""
    try:
        # Initialize the financial database manager which handles all table creation
        db_manager = FinancialDataManager('./database/financial_data.db')
        print("Database initialized successfully!")
        
        # Perform health check
        if db_manager.health_check():
            print("Database health check passed!")
        else:
            print("Warning: Database health check failed!")
        
        # Close the connection
        db_manager.close()
        
    except Exception as e:
        print(f"Error initializing database: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    initialize_database()

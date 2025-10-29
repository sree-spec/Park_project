import psycopg2
from psycopg2.extras import RealDictCursor

# PostgreSQL connection parameters
# IMPORTANT: Update password to your PostgreSQL superuser password
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "parkdata_pg",
    "user": "postgres",
    "password": "adnanckl"  # <<< CHANGE THIS to your PostgreSQL password
}

def get_db_connection():
    """
    Get PostgreSQL database connection with RealDictCursor
    Returns connection object
    """
    try:
        conn = psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)
        return conn
    except psycopg2.Error as e:
        print(f"Database connection error: {e}")
        raise

def get_cursor(conn):
    """Get cursor from connection"""
    return conn.cursor()

def test_connection():
    """Test database connection"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT version();")
        version = cur.fetchone()
        print("✓ PostgreSQL connection successful!")
        print(f"  Version: {version['version']}")
        
        cur.execute("SELECT PostGIS_version();")
        postgis_ver = cur.fetchone()
        print(f"  PostGIS Version: {postgis_ver['postgis_version']}")
        
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return False

if __name__ == "__main__":
    # Test connection when run directly
    test_connection()
    
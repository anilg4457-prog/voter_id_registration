import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'anil123',
    'database': 'voter_db'
}

def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print('DB connection error:', e)
        return None

# Fetch all voters
def fetch_all_voters():
    conn = get_connection()
    if not conn:
        return []
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute('SELECT * FROM voters ORDER BY id DESC')
        rows = cur.fetchall()
        return rows
    except Exception as e:
        print("Error fetching voters:", e)
        return []
    finally:
        cur.close()
        conn.close()

# Insert voter
def insert_voter(data):
    conn = get_connection()
    if not conn:
        return False, 'DB connection failed'
    try:
        cur = conn.cursor()
        sql = '''INSERT INTO voters (voter_id, full_name, dob, gender, address, constituency, mobile)
                 VALUES (%s,%s,%s,%s,%s,%s,%s)'''
        cur.execute(sql, (
            data['Voter ID'], data['Full Name'], data.get('DOB'), data.get('Gender'),
            data.get('Address'), data.get('Constituency'), data.get('Mobile')
        ))
        conn.commit()
        return True, 'Inserted'
    except Exception as e:
        return False, str(e)
    finally:
        cur.close()
        conn.close()

# Update voter
def update_voter(voter_id, data):
    conn = get_connection()
    if not conn:
        return False, 'DB connection failed'
    try:
        cur = conn.cursor()
        sql = '''UPDATE voters SET full_name=%s, dob=%s, gender=%s, address=%s, constituency=%s, mobile=%s
                 WHERE voter_id=%s'''
        cur.execute(sql, (
            data['Full Name'], data.get('DOB'), data.get('Gender'), data.get('Address'),
            data.get('Constituency'), data.get('Mobile'), voter_id
        ))
        conn.commit()
        return True, 'Updated'
    except Exception as e:
        return False, str(e)
    finally:
        cur.close()
        conn.close()

# Delete voter
def delete_voter(voter_id):
    conn = get_connection()
    if not conn:
        return False, 'DB connection failed'
    try:
        cur = conn.cursor()
        sql = 'DELETE FROM voters WHERE voter_id=%s'
        cur.execute(sql, (voter_id,))
        conn.commit()
        return True, 'Deleted'
    except Exception as e:
        return False, str(e)
    finally:
        cur.close()
        conn.close()

# ✅ Admin login verification
def verify_admin(username, password):
    conn = get_connection()
    if not conn:
        return False, 'DB connection failed'
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM admins WHERE username=%s AND password=%s", (username, password))
        row = cur.fetchone()
        return (True, 'Login successful') if row else (False, 'Invalid username or password')
    except Exception as e:
        return False, str(e)
    finally:
        cur.close()
        conn.close()

# Test connection
if __name__ == "__main__":
    conn = get_connection()
    if conn:
        print("✅ Database connection successful!")
        conn.close()
    else:
        print("❌ Database connection failed!")

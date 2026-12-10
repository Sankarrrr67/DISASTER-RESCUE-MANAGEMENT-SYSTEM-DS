import sys
import getpass
from werkzeug.security import generate_password_hash
from app import get_db_connection

def reset_password(identifier, new_password):
    if len(new_password) < 8:
        print("Error: Password must contain at least 8 characters.")
        return False

    conn = get_db_connection()
    if not conn:
        print("Error: Could not connect to the database.")
        return False
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, username, email FROM users WHERE username = %s OR email = %s", (identifier, identifier))
        user = cursor.fetchone()
        if not user:
            print(f"Error: User '{identifier}' not found in the database.")
            return False

        pwd_hash = generate_password_hash(new_password)
        cursor.execute("UPDATE users SET password_hash = %s WHERE id = %s", (pwd_hash, user["id"]))
        conn.commit()
        print(f"Success! Password for user '{user['username']}' ({user['email']}) has been updated successfully.")
        return True
    except Exception as e:
        print(f"Error updating password: {e}")
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    if len(sys.argv) == 3:
        user_input = sys.argv[1]
        new_pw = sys.argv[2]
    elif len(sys.argv) == 2:
        user_input = sys.argv[1]
        new_pw = getpass.getpass("Enter new password: ")
    else:
        user_input = input("Enter username or email: ").strip()
        new_pw = getpass.getpass("Enter new password: ")

    reset_password(user_input, new_pw)


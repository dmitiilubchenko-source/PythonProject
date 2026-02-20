import sqlite3
conn = sqlite3.connect ("instance/comlibrary.db")
cursor = conn.cursor()
cursor.execute("SELECT  user_name FROM users")
users = cursor.fetchall()
for user in users:
    print(user)
    
conn.close()
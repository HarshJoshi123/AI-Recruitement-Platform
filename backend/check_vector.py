import os
import sys
sys.path.insert(0, '.')

# Do not keep credentials in source. Ensure DATABASE_URL is set in the environment.
import psycopg2
import os as _os
conn = psycopg2.connect(_os.environ.get('DATABASE_URL'))
cur = conn.cursor()
try:
    cur.execute("SELECT 'vector'::regtype;")
    print('vector type exists:', cur.fetchone())
except Exception as e:
    print('error checking vector type:', e)
finally:
    cur.close()
    conn.close()

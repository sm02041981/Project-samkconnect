import psycopg2

# Define connection parameters
conn = psycopg2.connect(
    dbname="nifty_data",
    user="Postgres",
    password="Sammac@81",
    host="localhost",
    port="5432"
)

# Create a cursor object
cursor = conn.cursor()

# Execute a test query
cursor.execute("SELECT version();")
print("PostgreSQL version:", cursor.fetchone())

# Close connection
cursor.close()
conn.close()

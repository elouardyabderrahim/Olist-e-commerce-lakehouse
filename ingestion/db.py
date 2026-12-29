import os

import psycopg
from dotenv import load_dotenv

load_dotenv()




POSTGRES_USER=os.environ.get(key="POSTGRES_USER")
POSTGRES_PASSWORD=os.environ.get(key="POSTGRES_PASSWORD")
POSTGRES_DB=os.environ.get(key="POSTGRES_DB")
POSTGRES_PORT=os.environ.get(key="POSTGRES_PORT")

def get_connection()-> psycopg.Connection :
    return psycopg.connect(host="localhost" 
                         ,port=POSTGRES_PORT
                           ,dbname=POSTGRES_DB
                            , user=POSTGRES_USER
                          ,password= POSTGRES_PASSWORD) 
        
        







if __name__ == "__main__" :
    with get_connection() as conn:
        print(conn.execute("SELECT version()").fetchone()[0])
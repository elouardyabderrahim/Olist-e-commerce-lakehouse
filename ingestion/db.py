import os

import psycopg
from dotenv import load_dotenv

 
# as we are onl;y running the db.py directly I cant see the difference but using it in other ways the libnes outside the function will always run but putting them inside they run only when calling get_connection

def get_connection()-> psycopg.Connection :
    load_dotenv()

    postgres_host: str= os.environ.get(key="POSTGRES_HOST",default="localhost")
    postgres_user: str= os.environ["POSTGRES_USER"]
    postgres_password: str= os.environ["POSTGRES_PASSWORD"]
    postgres_db: str= os.environ["POSTGRES_DB"]
    postgress_port: str= os.environ["POSTGRES_PORT"]

    return psycopg.connect(host=postgres_host
                         ,port=postgress_port
                           ,dbname=postgres_db
                            , user=postgres_user
                          ,password= postgres_password) 
        
  
if __name__ == "__main__" :
    with get_connection() as conn:
        print(conn.execute("SELECT version()").fetchone()[0])
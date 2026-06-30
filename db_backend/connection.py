#We're using mysql-connector-python for the connections

# db_backend/connection.py
import os
import streamlit as st
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()  # reads variables from a local .env file (gitignored)

@st.cache_resource #When you get a connection now, it belongs to the streamlit cache. You no longer have to open connections each time, you can use the same one
#This is useful because streamlit executes the whole script each time
def get_connection():

    try:
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            port=int(os.getenv("DB_PORT", "3306")),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME", "course_management"),
            autocommit=False           # important for transactions
        )

        return conn

    except Error as e:
        print("Database connection failed:", e)
        raise

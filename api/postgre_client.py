import os
import psycopg2
from config import load_config
from dotenv import load_dotenv
from logger import Logger

load_dotenv()

config_path = os.getenv("DATABASE_CONFIG_PATH")

class PostgreClient:
    def __init__(self, config=load_config(filename=config_path, section='postgresql')):
        self.config = config
        self.logger = Logger.get_logger(self.__class__.__name__)
        self.connection = None

    def connect(self):
        from telegram import send_simple_message
        try:
            self.connection = psycopg2.connect(**self.config)
            self.logger.info("Connected to postgre")
        except (psycopg2.DatabaseError, Exception) as error:
            self.logger.error(f"No postgre database connection: {error}")
            send_simple_message(f"No postgre database connection: {error}")
            self.connection = None

    def execute_query(self, query):
        if not self.connection:
            self.logger.warning("No postgre database connection")
            return None

        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query)
                if cursor.description: # query retorna dados
                    results = cursor.fetchall()
                    #print(f"Postgre query executed successfully: {query}")
                    return results
                else:                  # query nao retorna dados
                    self.connection.commit()
                    #print(f"Postgre query executed successfully: {query}")
                    return None
        except Exception as error:
            print(query)
            print(f"Failed to execute query in postgre: {error}")

    def close_connection(self):
        if self.connection:
            try:
                self.connection.close()
                self.logger.info("Connection to postgre closed")
            except Exception as error:
                self.logger.error(f"Failed to close connection with postgre: {error}")
                
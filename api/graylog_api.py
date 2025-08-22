import csv
import io
import os
import requests
from requests.auth import HTTPBasicAuth
from config import load_config
from dotenv import load_dotenv
from datetime import datetime
from logger import Logger
from params import Params

load_dotenv()

config_path = os.getenv("GRAYLOG_CONFIG_PATH")

class GraylogApi:
    def __init__(self, config=load_config(filename=config_path, section='graylog')):
        self.url = config.get('url')
        self.auth = HTTPBasicAuth(config.get('user'), config.get('password'))
        self.logger = Logger.get_logger(self.__class__.__name__)
    
    def connection(self):
        from telegram import send_simple_message
        
        try:
            res = requests.get(self.url, auth=self.auth)
            if res.status_code == 200:
                self.logger.info(f"Connected to graylog api: {res.status_code}")
                return True
            else:
                self.logger.error(f"Failed to connect to graylog api: {res.status_code}")
                send_simple_message(f"Failed to connect to graylog api: {res.status_code}")
                return False
        except Exception as e:
            self.logger.error(f"Error during connection: {e}")
            return None

    def get_new_winserver_logs(self, last_log_data):

        params = self.get_params_for_request(last_log_data)
        endpoint = self.get_endpoint_for_request(last_log_data)

        try:
            res = requests.get(endpoint, params=params, auth=self.auth)
            res.encoding = "utf-8"
            if res.status_code == 200 and res.text:
                self.logger.info("Logs retrieved successfully")
                return self.content_comprehension(res.text)
            
            else:
                self.logger.info(f"No logs retrived from graylog. Status:{res.status_code}, Data:{res.text}")
                return None
            
        except requests.RequestException as e:
            self.logger.error(f"Error during log retrieval: {e}")
            return None
    

    def content_comprehension(self, csv_content):
        csv_reader = csv.DictReader(io.StringIO(csv_content))
        comprehented_content = [row for row in csv_reader]
        if comprehented_content:
            return comprehented_content
        else:
            self.logger.error(f'Error during content comprehension')


    def get_params_for_request(self, last_log_data):
        if last_log_data:
            print(f"ultimo log do banco de dados: {last_log_data}")
            last_graylog_id, last_timestamp = last_log_data[0]
            return Params.get_last_logs_from_winserver(last_graylog_id, last_timestamp)

        else:
            print("nenhum log cadastrado ainda")
            return Params.get_all_logs_from_winserver()
        
    def get_endpoint_for_request(self, last_log_data):
        if last_log_data:
            return self.url + "/search/universal/absolute"
        else:
            return self.url + "/search/universal/relative"

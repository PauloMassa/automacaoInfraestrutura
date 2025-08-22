import logging

class Logger:
    def get_logger(name):
        logging.basicConfig(filename='ds.log', level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',)
        return logging.getLogger(name)

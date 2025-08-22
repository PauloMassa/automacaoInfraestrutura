from datetime import datetime, timedelta


class Params:
    @staticmethod
    def get_all_logs_from_winserver():
        print("retornando todos os logs do winserver")
        return  {
                'query': '*',
                'range': 0,
                'fields': 'timestamp, source, _id, application_name, message, TargetUserName, Workstation, gl2_remote_ip, level',
                'limit': 20000,
                }
    
    
    @staticmethod
    def get_last_logs_from_winserver(last_graylog_id, last_timestamp):
        start_timestamp = increment_timestamp(last_timestamp, timedelta(milliseconds=1))
        end_timestamp = increment_timestamp(last_timestamp, timedelta(days=365))
        print(f"retornando os logs com timestamp => {start_timestamp}")
        return  {
                'query': '*',
                'fields': 'timestamp, source, _id, application_name, message, TargetUserName, Workstation, gl2_remote_ip, level',
                'limit': 20000,
                'from': f'{start_timestamp}',
                'to': f'{end_timestamp}',
                }

def increment_timestamp(timestamp, time_to_increment):
    timestamp_obj = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S.%f")
    incremented_timestamp = timestamp_obj + time_to_increment
    incremented_timestamp_format = incremented_timestamp.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    return incremented_timestamp_format    
from postgre_client import PostgreClient
from graylog_api import GraylogApi
from log_analyzer import LogAnalyzer
from query import Query
from logger import Logger
from telegram import send_new_logtype_alert
import pandas
import socket
import schedule
import time

def get_new_logs_dataframe(postgre, graylog):
    last_log_data = postgre.execute_query(Query.get_graylogid_timestamp_from_last_log())
    new_logs_text_format = graylog.get_new_winserver_logs(last_log_data)
    new_logs_dataframe = pandas.DataFrame(new_logs_text_format)
    if not new_logs_dataframe.empty:
        new_logs_dataframe = new_logs_dataframe.sort_values(by='timestamp')
        return new_logs_dataframe
    else:
        return pandas.DataFrame()

def insert_ativos(postgre, logs):
    ativos = logs['source'].unique()

    for ativo in ativos:
        ativo_exists = postgre.execute_query(Query.get_item_from_ativos(ativo))

        if not ativo_exists:
            postgre.execute_query(Query.insert_into_ativos(ativo))

def insert_tipo_logs(postgre, logs, analyzer):
    tipos_recived_during_resolution_interval = []
    tipos = logs['application_name'].unique()

    for tipo in tipos:
        tipo_exists = postgre.execute_query(Query.get_item_from_tipo_logs(tipo))

        log_severity = logs[logs['application_name'] == tipo]["level"].iloc[0]
        log_message = logs[logs['application_name'] == tipo]['message'].iloc[0]
        log_message = sanitize_message(log_message)
        dispositivo_origem = logs[logs['application_name'] == tipo]["Workstation"].iloc[0]
        usuario_origem = logs[logs['application_name'] == tipo]["TargetUserName"].iloc[0]

        ia_response = analyzer.analyze_log(new_log=tipo, message=log_message)
        print("Resposta da ia: ", ia_response)
        sanitize_ia_response(response=ia_response)    

        if not tipo_exists:

            handle_telegram_message(
                ia_response=ia_response,
                severity=log_severity,
                tipo=tipo,
                dispositivo_origem=dispositivo_origem,
                usuario_origem=usuario_origem
            )

            postgre.execute_query(Query.insert_into_tipo_logs(tipo, log_severity))
            postgre.execute_query(Query.insert_into_analise_ia(id=tipo, response=ia_response))

        else:
            result = postgre.execute_query(Query.get_filed_resolvido_by_tipo_logs(tipo))
            resolvido = result[0][0]
            print("--------------")
            print("este log foi resolvido? ", resolvido)
            print("--------------")

            if resolvido:
                print(f"Reenviando o tipo: {tipo}")
                handle_telegram_message(
                    ia_response=ia_response,
                    severity=log_severity,
                    tipo=tipo,
                    dispositivo_origem=dispositivo_origem,
                    usuario_origem=usuario_origem
                )
                postgre.execute_query(Query.alter_field_resolvido(tipo, "FALSE"))

            else:
                tipos_recived_during_resolution_interval.append(tipo)

def insert_logs(postgre, logs):
    for index, row in logs.iterrows():
        workstation_name = row['Workstation']
        ip = resolve_dns(workstation_name)
        message = sanitize_message(row['message'])

        log_data = {
            'nome_ativo_fk': row['source'],
            'tipo_ativo_fk': row['application_name'],
            'dispositivo_origem': row['Workstation'],
            'user_origem': row['TargetUserName'],
            'ip': ip,
            'mensagem': message,
            'graylog_id': row['_id'],
            'timestamp': row['timestamp'],
            'level': row['level'],
        }
        postgre.execute_query(Query.insert_into_logs(log_data))

def handle_telegram_message(ia_response, severity, tipo, dispositivo_origem, usuario_origem):

    severity_text = map_severity(int(severity))

    message_parts = [
        "🚨 Novo tipo de Log 🚨",
        f"Usuario Origem: {usuario_origem}" if usuario_origem else "",
        f"Dispositivo Origem: {dispositivo_origem}" if dispositivo_origem else "",
        f"Severidade: {severity_text}",
        f"Tipo: {tipo}",
        f"Mensagem: {ia_response['message']}",
        f"Análise: {ia_response['analysis']}",
        ia_response["possible_solutions"]
    ]
    
    telegram_message = "\n\n".join(filter(bool, message_parts))
    send_new_logtype_alert(message=telegram_message, tipo=tipo)

def map_severity(severity):
    
    severity_map = {
        0: "Emergência",
        1: "Alerta",
        2: "Crítico",
        3: "Erro",
        4: "Aviso",
        5: "Notificação",
        6: "Informativo",
        7: "Depuração"
    }

    print( f"{severity_map.get(severity)} ({severity})")
    return f"{severity_map.get(severity)} ({severity})"

def sanitize_ia_response(response):
    response["analysis"] = sanitize_message(message=response["analysis"])
    response["possible_solutions"] = sanitize_message(message=response["possible_solutions"])

def resolve_dns(name):
    try:
        sanitized_name = sanitize_hostname(name)
        return socket.gethostbyname(sanitized_name)
    except socket.gaierror as error:
        print(f"DNS resolve error at {name}: {error}")
        return None
    except UnicodeError as error:
        print(f"Unicode error while resolving {name}: {error}")
        return None
    
def sanitize_hostname(name):
    sanitized_name = name.replace('\x89', '')
    return sanitized_name
    
def sanitize_message(message):
    try:
        message = message.replace("\\", "/")
        message = message.replace("}", "-")
        message = message.replace("{", "-")
        message = message.replace("\"", "-")
        message = message.replace("\'", "-")
        return message
    except Exception as error:
        print(f"Error resolving message: {error}")

def run_import_logs_routine():
    logger = Logger.get_logger(__name__)
    logger.info(f"Starting import")
    
    postgre = PostgreClient()
    postgre.connect()

    graylog = GraylogApi()

    new_logs = get_new_logs_dataframe(postgre, graylog)
    if not new_logs.empty:
        insert_ativos(postgre, new_logs)
        insert_tipo_logs(postgre, new_logs, analyzer)
        insert_logs(postgre, new_logs)
        logger.info(f"Finishing import, {new_logs.shape[0]} logs retrived.")
    else:
        logger.info(f"Finishing import")
        postgre.close_connection()


if __name__ == "__main__":
    analyzer = LogAnalyzer()
    schedule.every(1).minutes.do(run_import_logs_routine)
    while True:
        schedule.run_pending()
        time.sleep(1)

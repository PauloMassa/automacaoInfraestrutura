import requests
import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from postgre_client import PostgreClient
from query import Query

load_dotenv()

ssl_cert_path= os.getenv("SSL_CERT_PATH")
ssl_key_path= os.getenv("SSL_KEY_PATH")
host = os.getenv("HOST")
token = os.getenv("TELEGRAM_API_TOKEN")
chat_id = os.getenv("TELEGRAM_CHAT_ID")

app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def webhook():

    try:
        request_body = request.get_json()

        if 'callback_query' in request_body:
            first_name = request_body['callback_query']['from']['first_name']
            last_name = request_body['callback_query']['from']['last_name']
            tipo = request_body['callback_query']['data'].split(":")[1]

            resolved_message = f"Tipo {tipo} foi resolvido por {first_name} {last_name}."

            db_client = PostgreClient()
            db_client.connect()
            db_client.execute_query(Query.alter_field_resolvido(tipo, "TRUE"))
            db_client.close_connection()

            send_simple_message(resolved_message)

        else:
            print("Mensagem recebida.")

        return jsonify({"ok": True})
    
    except Exception as e:
        print("Erro ao processar webhook:", e)
        return jsonify({"error": str(e)}), 500


# mostra o id do último grupo adicionado
def last_chat_id():
    try:
        url = "https://api.telegram.org/bot{}/getUpdates".format(token)
        response = requests.get(url)
        if response.status_code == 200:
            json_msg = response.json()
            for json_result in reversed(json_msg['result']):
                message_keys = json_result['message'].keys()
                return json_result['message']['chat']['id']
        else:
            print('A resposta falhou, código de status: {}'.format(response.status_code))
    except Exception as e:
        print("Erro no getUpdates:", e)

# enviar mensagens utilizando o bot para um chat específico
def send_new_logtype_alert(message, tipo):
    try:
        data = {
            "chat_id": chat_id,
            "text": message,
            "reply_markup": {
                "inline_keyboard": [[
                    {
                    "text": f"Resolver Esse Tipo",
                    "callback_data": f"resolve_type:{tipo}"
                    }
                ]]
            }
        }
        
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        
        # Enviando como JSON (corrigido)
        headers = {"Content-Type": "application/json"}
        response = requests.post(url, json=data, headers=headers)
        
        # Verifique a resposta para debugar problemas
        if response.status_code == 200:
            print("Mensagem enviada com sucesso!")
        else:
            print(f"Erro ao enviar mensagem: {response.status_code} - {response.text}")
    
    except Exception as e:
        print("Erro no sendMessage:", e)

def send_simple_message(message):
    try:
        data = {
            "chat_id": chat_id,
            "text": message
        }
        # Envia a mensagem via a API do Telegram
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        response = requests.post(url, json=data)
        return response.json()
    except Exception as e:
        print(f"Erro no envio da mensagem simples: {e}")
        return None

if __name__ == '__main__':
    app.run(ssl_context=(ssl_cert_path, ssl_key_path),host=host, port=5000)
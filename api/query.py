class Query:

    @staticmethod
    def get_all_from_table(table):
        return f"""
                SELECT * FROM {table}
                """
    
    @staticmethod
    def get_column_from_table(column, table):
        return  f"""
                SELECT {column} FROM {table};
                """
    
    @staticmethod
    def get_graylogid_timestamp_from_last_log():
        return  """
                SELECT graylog_id, TO_CHAR(timestamp, 'YYYY-MM-DD HH24:MI:SS.MS')
                FROM logs
                ORDER BY id DESC
                LIMIT 1;
                """
    
    @staticmethod
    def get_all_from_ativos():
        return f"""
                SELECT * FROM ativos
                """
    
    @staticmethod
    def get_item_from_ativos(item):
        return f"""
                SELECT nome FROM ativos WHERE nome = '{item}'
                """
    
    @staticmethod
    def get_item_from_tipo_logs(item):
        return f"""
                SELECT tipo FROM tipo_logs WHERE tipo = '{item}'
                """
               
    @staticmethod
    def insert_into_ativos(ativo):
        return f"""
                INSERT INTO ativos (nome) VALUES ('{ativo}');
                """
    
    @staticmethod
    def insert_into_tipo_logs(tipo, severity):
        # app_id por enquanto é "0" para fins de teste
        return f"""
                INSERT INTO tipo_logs (tipo, severidade_id, app_id) VALUES ('{tipo}','{severity}', '0');
                """
    
    @staticmethod
    def get_filed_resolvido_by_tipo_logs(tipo):
        return f"""
                SELECT resolvido FROM tipo_logs WHERE tipo = '{tipo}';
                """
    
    @staticmethod
    def alter_field_resolvido(tipo, status):
        return f"""
                UPDATE tipo_logs SET resolvido = {status} WHERE tipo = '{tipo}';
                """

    @staticmethod
    def insert_into_logs(log):
        return f"""
                INSERT INTO logs (tipo_fk, dispositivo_origem, user_origem, timestamp, mensagem, ativos_id_fk, graylog_id, ip)
                VALUES ((SELECT id FROM tipo_logs WHERE tipo = '{log['tipo_ativo_fk']}'), '{log['dispositivo_origem']}', '{log['user_origem']}', '{log['timestamp']}', '{log['mensagem']}', 
                (SELECT id FROM ativos WHERE nome = '{log['nome_ativo_fk']}'), '{log['graylog_id']}', '{log['ip']}');
                """
    
    @staticmethod
    def insert_into_analise_ia(response, id):
        analise =f"""Mensagem: {response["message"]} \n\nAnálise: {response["analysis"]} \n\nSoluções: {response["possible_solutions"]} \n\n
                        """
        nome = response['new_log']

        return f"""
                INSERT INTO analise_ia (id, analise, nome)
                VALUES ((SELECT id FROM tipo_logs WHERE tipo = '{id}'), '{analise}', '{nome}')
                """

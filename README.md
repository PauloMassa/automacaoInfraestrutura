# Analisador de Logs

## Descrição do Projeto

Este projeto é um sistema automatizado de análise de logs do Windows Server. O sistema é uma solução robusta para monitoramento e análise de logs, utilizando a integração entre um bot do Telegram, um banco de dados PostgreSQL e um sistema de gerenciamento de logs (Graylog). Ele permite que os usuários recebam notificações em tempo real sobre novos logs e suas análises, facilitando a resposta a incidentes e a manutenção da infraestrutura.

## Funcionalidades Principais

1. Coleta de logs do Graylog
2. Armazenamento de logs no PostgreSQL
3. Análise de logs usando IA (modelo de linguagem)
4. Notificações via Telegram para novos tipos de logs
5. Resolução de nomes de host para endereços IP

## Estrutura do Projeto

O projeto é composto por vários módulos Python:

- `main.py`: Ponto de entrada do aplicativo e lógica principal
- `graylog_api.py`: Interface com a API do Graylog
- `postgre_client.py`: Cliente para interação com o PostgreSQL
- `log_analyzer.py`: Analisador de logs usando IA treinada com PDFs da área de redes e sistemas operacionais
- `telegram.py`: Módulo para envio de mensagens e gerenciamento do webhook do Telegram
- `query.py`: Queries SQL para interação com o banco de dados
- `params.py`: Parâmetros para requisições ao Graylog
- `config.py`: Carregamento de configurações
- `logger.py`: Configuração de logging

## Requisitos do Sistema

- Python 3.12
- pip 24.0

## Instalação e Configuração

1. Clone o repositório:
```bash
git clone https://gitlab.alepe.pe.gov.br/infraestrutura/automacao-de-infraestrutura.git
```

2. Crie um ambiente virtual:
```bash
python -m venv venv
```

3. Ative o ambiente virtual:
   - Windows:
   ```bash
   venv\Scripts\activate
   ```
   - Linux/macOS:
   ```bash
   source venv/bin/activate
   ```

4. Instale as dependências:
```bash
pip install -r requirements.txt
```

5. Configure os arquivos necessários na pasta "api":
   - `graylog.ini`: Configurações do Graylog (URL, usuário e senha)
   - `database.ini`: Configurações do PostgreSQL
   - `.env`: Variáveis de ambiente (tokens de API)

## Serviços

O sistema opera com dois serviços principais:

### 1. Serviço main.py
- Consulta a API do Graylog
- Processa os dados
- Realiza análise com IA
- Envia notificações via Telegram

### 2. Serviço telegram.py
- Gerencia o webhook do Telegram
- Processa notificações de logs resolvidos
- Decide sobre o envio de novos tipos de log

## Configuração do Webhook do Telegram

IMPORTANTE: O endpoint deve estar exposto à internet para funcionamento correto.

### Comandos úteis:

1. Configurar webhook:
```
https://api.telegram.org/bot{bot_token}/setWebhook?url=https://{ip_do_container}/webhook
```

2. Verificar status:
```
https://api.telegram.org/bot{bot_token}/getWebhookInfo?url=https://{ip_do_container}/webhook
```

3. Remover webhook:
```
https://api.telegram.org/bot{bot_token}/deleteWebhook?url=https://{ip_do_container}/webhook
```

### Observação sobre o Chat ID
Se o grupo/chat do Telegram for alterado, use a função `last_chat_id()` da classe telegram para obter o novo ID.

## Fluxo de Trabalho

1. O script se conecta ao Graylog e PostgreSQL
2. Recupera novos logs do Graylog
3. Insere novos ativos e tipos de logs no banco de dados
4. Analisa novos tipos de logs usando IA
5. Envia notificações via Telegram para novos tipos de logs
6. Insere os logs no banco de dados

# Usa a imagem oficial do Python como base
FROM python:3.12

# Define o diretório de trabalho dentro do contêiner
WORKDIR ./automacao-de-infraestrutura

# Copia os arquivos de configuração (exceto os sensíveis)
COPY requirements.txt .

# Instala as dependências da aplicação
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante do código para o contêiner
COPY . .

# Expõe a porta usada pela aplicação (se necessário)
EXPOSE 443

# Define a variável de ambiente para evitar buffering no log
ENV PYTHONUNBUFFERED=1

# Comando para rodar a aplicação
CMD ["python", "./api/main.py", "./api/telegram.py"]

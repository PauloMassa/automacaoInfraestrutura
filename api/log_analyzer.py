import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
#from langchain.globals import set_debug
#set_debug(True)
load_dotenv()

class LogAnalyzer:
    def __init__(self, model="llama3:latest", base_url="http://10.4.1.11:11434", temperature=0.8, max_tokens=2048):

        self.llama = ChatOllama(
            model=model,
            base_url=base_url,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=os.getenv("OLLAMA_API_KEY"),
            verbose=False
        )

        class LogAnalysis(BaseModel):
            new_log: str = Field("O nome do novo log")
            message: str = Field("A mensagem do log")
            analysis: str = Field("Analise aqui")
            possible_solutions: str = Field("Solução 1:...Solução 2:... Solução 3:...")

        self.parser = JsonOutputParser(pydantic_object=LogAnalysis)

        self.template = """
        AVISO: RESPONDA EM PORTUGUÊS BRASILEIRO!
        AVISO: NÃO USE ASPAS SIMPLES OU DUPLAS AO FAZER SUA RESPOSTA!
        AVISO: SEMPRE QUE OUVER UMA BARRA INVERTIDA, SUBSTITUA POR BARRA NORMAL!

        Faça uma análise DETALHADA a respeito do seguinte log, em seguida sugira soluções:

        Nome do novo log que chegou: {new_log};
        Mensagem do novo log: {message};
        
        Use essa formatação a risca para fazer sua resposta:{formatacao_de_saida}
        AVISO: NÃO USE QUEBRA DE LINHA EM NENHUM MOMENTO!
        AVISO: Não faça comentarios como: Aqui está a análise detalhada do log:; quero somente o JSON!
        AVISO: Não crie um campo chamdo "properties"!
        """
        self.analyze_model = PromptTemplate(
            template=self.template,
            input_variables=["new_log", "message"],
            partial_variables={"formatacao_de_saida": self.parser.get_format_instructions()}
        )

        print("Processando pdfs...")
        self.loaders = [
            PyPDFLoader(file_path="pdfs/Introducing_Windows_Server_2016.pdf"),
            #PyPDFLoader(file_path="pdfs/Active_Directory_5th_Edition.pdf"),
            #PyPDFLoader(file_path="pdfs/Active_Directory_Cookbook,_4th_Edition.pdf"),
            #PyPDFLoader(file_path="pdfs/Mastering_Windows_Server.pdf"),
            #PyPDFLoader(file_path="pdfs/Kurose_Redes_de_Computadores_e_a_Internet_8a.pdf")
        ]
        self.documents = []
        for loader in self.loaders:
            self.documents.extend(loader.load())

        self.splitter = CharacterTextSplitter()
        self.texts = self.splitter.split_documents(self.documents)
        self.embeddings = OllamaEmbeddings(model="llama3:latest", base_url="http://10.4.1.11:11434")
        self.db = FAISS.from_documents(self.texts, self.embeddings)

        self.qa_chain = RetrievalQA.from_chain_type(llm=self.llama, retriever=self.db.as_retriever())

    def analyze_log(self, new_log, message, retries=3):
        try:
            prompt = self.analyze_model.format(new_log=new_log, message=message)
            retrieved_info = self.qa_chain.invoke({"query": prompt})
            response = self.parser.parse(retrieved_info["result"])

            if "analysis" not in response:
                raise KeyError("'analysis' field is missing in the response.")
            
            if "possible_solutions" not in response:
                raise KeyError("'possible_solutions' field is missing in the response.")

            return response
        except Exception as e:
            if retries > 0:
                print(f"Error parsing response: {e}. Retrying... ({retries} retries left)")
                return self.analyze_log(new_log, message, retries=retries - 1)
            else:
                raise Exception("Maximum retries reached. Unable to parse the AI response.") from e



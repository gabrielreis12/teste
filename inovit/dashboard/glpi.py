from collections import defaultdict
import glpi_api
import requests
#Endereço do endpoinda api do glpi (base teste)
GLPI_URL = 'https://atendimento.inovit.com.br/glpi_homologa/apirest.php'
#token da aplicação glpi
APP_TOKEN = 'aL6L1zLT9wb91QFJRbgu2muMaHdaFLHBt5ausKZQ'
#token do usuário glpi
USER_TOKEN = 'HF7HpcadOlyiEQb2kXvNRCkNWfTgVEqK6mh1me70'
ITEM_TYPE = "Ticket"

#classe GLPI cliente
class GLPIClient:

    def __init__(self):
        #cabeçalho contendo as informações de autenticação
        self.headers = {
            'Content-Type': 'application/json',
            'App-Token': APP_TOKEN,
            'Authorization': f'user_token {USER_TOKEN}'
        }

        self.session_token = None

    # iniciando uma sessão
    def iniciar_sessao(self):

        response = requests.get(
            f'{GLPI_URL}/initSession',
            headers=self.headers
        )

        dados = response.json()

        self.session_token = dados['session_token']

        self.headers['Session-Token'] = self.session_token

    #fechando a sessão
    def finalizar_sessao(self):

        requests.get(
            f'{GLPI_URL}/killSession',
            headers=self.headers
        )

    #pegando os chamados para serem listados na home
    def listar_tickets(self):
        response = requests.get(
            f'{GLPI_URL}/Ticket',
            headers=self.headers
        )
        return response.json()
    # consultando o total dos chamados por status (o status é recebido como parametro)
    def total_chamados_por_status(self, status):
        # criteria é um array multi-dimensional para filtros de busca
        params = {
            "criteria[0][field]": 12,
            "criteria[0][searchtype]": "equals",
            #aqui o valor do status é recebido, 1 para novos, 2 para em andamento e etc
            "criteria[0][value]": status,
        }

        #fazendo a requisicao de fato
        response = requests.get(
            f"{GLPI_URL}/search/Ticket",
            headers=self.headers,
            params=params
        )
        #convertendo os dados no formato json
        dados = response.json()
        #retornando a contagem dos chamados
        return dados['totalcount']
    
    # retornando o toal de chamados, independente do status
    def total_chamados(self):

        response = requests.get(
            f"{GLPI_URL}/search/Ticket",
            headers=self.headers
        )

        dados = response.json()

        return dados['totalcount']
    
    def indice_solucao(self):
           
        solucionados = self.total_chamados_por_status(5)
        fechados = self.total_chamados_por_status(6)

        total_resolvidos = solucionados + fechados

        total = self.total_chamados()
        

        if total == 0:
            return 0

        indice = (total_resolvidos / total) * 100
        print(indice)
    
        return round(indice, 2)
    

    
        

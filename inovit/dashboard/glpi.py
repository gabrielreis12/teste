from collections import Counter
import requests
from datetime import datetime
from pprint import pprint

# ============================================================
# CONFIGURAÇÕES
# ============================================================

GLPI_URL = 'https://atendimento.inovit.com.br/glpi_homologa/apirest.php'
# token da aplicação glpi
APP_TOKEN = 'aL6L1zLT9wb91QFJRbgu2muMaHdaFLHBt5ausKZQ'
# token do usuário glpi
USER_TOKEN = 'HF7HpcadOlyiEQb2kXvNRCkNWfTgVEqK6mh1me70'

MESES = {

    1: "Janeiro",
    2: "Fevereiro",
    3: "Março",
    4: "Abril",
    5: "Maio",
    6: "Junho",
    7: "Julho",
    8: "Agosto",
    9: "Setembro",
    10: "Outubro",
    11: "Novembro",
    12: "Dezembro",

}


CAMPOS_GLPI = {

    # Identificação
    "ID": "2",
    "TITULO": "1",
    "DESCRICAO": "21",

    # Status
    "STATUS": "12",
    "PRIORIDADE": "3",
    "URGENCIA": "10",
    "IMPACTO": "11",

    # Datas
    "DATA_ABERTURA": "15",
    "ULTIMA_ATUALIZACAO": "17",
    "DATA_SOLUCAO": "16",
    "DATA_FECHAMENTO": "18",

    # Pessoas
    "REQUERENTE": "4",
    "ATRIBUIDO": "5",
    "GRUPO_ATRIBUIDO": "8",

    # Organização
    "ENTIDADE": "80",

    # Categoria
    "CATEGORIA": "7",

    # Tempo
    "TEMPO_SOLUCAO": "154",

    # Tipo
    "TIPO": "14",

    # Avaliação
    "SATISFACAO": "61",
    "DATA_SATISFACAO": "62",
}

STATUS_GLPI = {
    1: "Novo",
    2: "Em Atendimento",
    3: "Planejado",
    4: "Pendente",
    5: "Solucionado",
    6: "Fechado",
}


# ============================================================
# CLIENTE GLPI
# ============================================================

class GLPIClient:
    _cache = {
        "usuarios": None
    }

    def __init__(self):

        self.headers = {
            "Content-Type": "application/json",
            "App-Token": APP_TOKEN,
            "Authorization": f"user_token {USER_TOKEN}",
        }

        self.session_token = None

    # --------------------------------------------------------
    # AUTENTICAÇÃO
    # --------------------------------------------------------

    def iniciar_sessao(self):

        response = requests.get(
            f"{GLPI_URL}/initSession",
            headers=self.headers
        )

        dados = response.json()

        self.session_token = dados["session_token"]

        self.headers["Session-Token"] = self.session_token

    def finalizar_sessao(self):

        requests.get(
            f"{GLPI_URL}/killSession",
            headers=self.headers
        )

    # --------------------------------------------------------
    # CONSULTA À API
    # --------------------------------------------------------

    def buscar_usuarios(self):
        """
        Consulta todos os usuários do GLPI.
        """

        response = requests.get(
            f"{GLPI_URL}/User",
            headers=self.headers,
            params={
                "range": "0-99999"
            }
        )

        return response.json()
    
    def mapa_usuarios(self):

        if GLPIClient._cache["usuarios"] is not None:
            return GLPIClient._cache["usuarios"]

        usuarios = self.buscar_usuarios()

        mapa = {}

        for usuario in usuarios:

            mapa[str(usuario["id"])] = (
                usuario.get("realname")
                or usuario.get("firstname")
                or usuario.get("name")
            )

        GLPIClient._cache["usuarios"] = mapa

        return mapa

    def buscar_tickets(self):

        params = {
            "range": "0-99999",

            "forcedisplay[0]": CAMPOS_GLPI["STATUS"],
            "forcedisplay[1]": CAMPOS_GLPI["ENTIDADE"],
            "forcedisplay[2]": CAMPOS_GLPI["DATA_ABERTURA"],
            "forcedisplay[3]": CAMPOS_GLPI["CATEGORIA"],
            "forcedisplay[4]": CAMPOS_GLPI["TEMPO_SOLUCAO"],
            "forcedisplay[5]": CAMPOS_GLPI["ATRIBUIDO"],
        }

        response = requests.get(
            f"{GLPI_URL}/search/Ticket",
            headers=self.headers,
            params=params
        )
        return response.json()
        

    # --------------------------------------------------------
    # INDICADORES
    # --------------------------------------------------------

    def contar_status(self, tickets):

        contador = Counter()

        for ticket in tickets:

            status = int(ticket.get(CAMPOS_GLPI["STATUS"], 0))
            contador[status] += 1

        return contador

    def total_chamados(self, tickets):

        return len(tickets)

    def indice_solucao(self, tickets):

        contador = self.contar_status(tickets)

        resolvidos = contador[5] + contador[6]

        total = len(tickets)

        if total == 0:
            return 0

        return round((resolvidos / total) * 100, 2)

    # --------------------------------------------------------
    # CLIENTES
    # --------------------------------------------------------

    def lista_clientes(self, tickets):
        """
        Retorna os clientes e a quantidade de chamados.

        Exemplo:

        [
            ("CS CONSTRUÇÕES", 487),
            ("ACTA", 153),
            ("CEMJ", 91),
            ...
        ]
        """

        clientes = Counter()

        for ticket in tickets:

            entidade = ticket.get(
                CAMPOS_GLPI["ENTIDADE"],
                ""
            )

            if entidade:

                cliente = entidade.split(">")[-1].strip()

                clientes[cliente] += 1

        return sorted(clientes.items())

    def chamados_por_cliente(self, tickets):
        """
        Retorna um dicionário:

        {
            "ACTA": 25,
            "CEMJ": 83,
            ...
        }
        """

        contador = Counter()

        for ticket in tickets:

            entidade = ticket.get(
                CAMPOS_GLPI["ENTIDADE"],
                ""
            )

            if entidade:

                cliente = entidade.split(">")[-1].strip()

                contador[cliente] += 1

        return dict(contador)

    def chamados_por_atendente(self, tickets):

        usuarios = self.mapa_usuarios()

        contador = Counter()

        for ticket in tickets:

            id_usuario = str(
                ticket.get(
                    CAMPOS_GLPI["ATRIBUIDO"],
                    ""
                )
            )

            nome = usuarios.get(
                id_usuario,
                "Sem atribuição"
            )

            contador[nome] += 1

        return contador

    def top_clientes(self, tickets, limite=10):

        contador = self.chamados_por_cliente(tickets)

        ranking = sorted(
            contador.items(),
            key=lambda item: item[1],
            reverse=True
        )
        return ranking[:limite]

    def top_atendentes(self, tickets, limite=10):

        contador = self.chamados_por_atendente(tickets)

        return sorted(
            contador.items(),
            key=lambda item: item[1],
            reverse=True
        )[:limite]
    
    from collections import Counter

    def top_tecnicos_por_horas(self, tickets, limite=10):
        """
        Retorna o ranking dos técnicos por horas trabalhadas
        (baseado no tempo de solução dos chamados fechados).
        """

        usuarios = self.mapa_usuarios()
        contador = Counter()

        for ticket in tickets:
            status = int(ticket.get(CAMPOS_GLPI["STATUS"], 0))
            if status in(5,6):  # Apenas chamados fechados ou solucionados
                tempo = ticket.get(CAMPOS_GLPI["TEMPO_SOLUCAO"])
                id_usuario = str(ticket.get(CAMPOS_GLPI["ATRIBUIDO"], ""))

                if tempo and id_usuario:
                    try:
                        horas = int(tempo) / 3600  # converte segundos para horas
                        nome = usuarios.get(id_usuario, "Sem atribuição")
                        contador[nome] += horas
                    except Exception:
                        pass

        # Ordena por horas trabalhadas (descendente)
        ranking = sorted(contador.items(), key=lambda item: item[1], reverse=True)
        return ranking[:limite]

    # --------------------------------------------------------
    # CATEGORIAS
    # --------------------------------------------------------

    def chamados_por_categoria(self, tickets):

        contador = Counter()

        for ticket in tickets:

            categoria = ticket.get(
                CAMPOS_GLPI["CATEGORIA"],
                "Sem categoria"
            )

            contador[categoria] += 1

        return dict(contador)

    # --------------------------------------------------------
    # TEMPO MÉDIO DE SOLUÇÃO
    # --------------------------------------------------------

    def tempo_medio_solucao(self, tickets):
        """
        Retorna o tempo médio de solução em horas.

        O campo 154 vem em segundos na API.
        """

        tempos = []

        for ticket in tickets:
            tempo = ticket.get(CAMPOS_GLPI["TEMPO_SOLUCAO"])
            if tempo:
                try:
                    tempos.append(int(tempo))
                except Exception:
                    pass

        if not tempos:
            return 0

        # Calcula média em segundos e converte para horas
        media_segundos = sum(tempos) / len(tempos)
        media_horas = media_segundos / 3600

        return round(media_horas, 2)


        # --------------------------------------------------------
    # DASHBOARD
    # --------------------------------------------------------

    def dashboard(self, cliente=None, ano=None, mes=None):
        """
        Método principal do sistema.

        Faz apenas UMA consulta ao GLPI e monta todo o contexto
        utilizado pela home.html.
        """

        # -----------------------------
        # Consulta única
        # -----------------------------

        dados = self.buscar_tickets()

        tickets = dados.get("data", [])
        lista_clientes = self.lista_clientes(tickets)
        lista_anos = self.lista_anos(tickets)

        tickets_filtrados = self.filtrar_tickets(
            tickets,
            cliente,
            ano,
            mes
        )
        # Ranking ignora cliente
        tickets_ranking = self.filtrar_tickets(
            tickets,
            cliente=None,
            ano=ano,
            mes=mes
        )

        # tickets = dados.get("data", [])

        # -----------------------------
        # Lista de clientes (SEM filtro)
        # -----------------------------

        status = self.contar_status(tickets_filtrados)

        '''lista_clientes = self.lista_clientes(
            dados.get("data", [])
        )'''

        # -----------------------------
        # Aplica filtro, se existir
        # -----------------------------

        '''tickets_filtrados = self.filtrar_cliente(
            tickets,
            cliente
        )'''

        # -----------------------------
        # Contadores
        # -----------------------------

        # status = self.contar_status(tickets_filtrados)

        # -----------------------------
        # Contexto
        # -----------------------------
        tickets_dashboard = []

        for t in tickets_filtrados:
            usuarios = self.mapa_usuarios()
            tickets_dashboard.append({

                "id": t.get(CAMPOS_GLPI["ID"]),
                "titulo": t.get(CAMPOS_GLPI["TITULO"]),
                "cliente": t.get(CAMPOS_GLPI["ENTIDADE"], "").split(">")[-1].strip(),
                # "status": t.get(CAMPOS_GLPI["STATUS"]),
                "status": STATUS_GLPI.get(
                    int(t.get(CAMPOS_GLPI["STATUS"], 0)),
                    "Desconhecido"
                ),
                "categoria": t.get(CAMPOS_GLPI["CATEGORIA"]),
                "data": t.get(CAMPOS_GLPI["DATA_ABERTURA"]),
                "atendente": usuarios.get(
                            str(t.get(CAMPOS_GLPI["ATRIBUIDO"])),
                            "Sem atribuição"
),

            })


        context = {

            # =============================
            # TABELA
            # =============================
            # "tickets": tickets_filtrados,
            "tickets": tickets_dashboard,

            # =============================
            # FILTROS
            # =============================

            # "lista_clientes": lista_clientes,

            "lista_clientes": lista_clientes,
            "lista_anos": lista_anos,
            "lista_meses": MESES,

            "cliente_selecionado": cliente,
            "ano_selecionado": ano,
            "mes_selecionado": mes,

            # =============================
            # CARDS
            # =============================

            "total_chamados": self.total_chamados(
                tickets_filtrados
            ),

            "chamados_novos":
                status[1],

            "chamados_EmAtendimentoAtribuido":
                status[2],

            "chamados_EmAtendimentoPlanejado":
                status[3],

            "chamados_pendentes":
                status[4],

            "chamados_solucionados":
                status[5],

            "chamados_fechados":
                status[6],

            # =============================
            # KPIs
            # =============================

            "indice_solucao":
                self.indice_solucao(
                    tickets_filtrados
            ),

            "tempo_medio":
                self.tempo_medio_solucao(
                    tickets_filtrados
            ),

             "total_horas_atendimento":
                self.total_horas_atendimento(
                    tickets_filtrados
            ),

            "taxa_atendimento_presencial":
                self.taxa_atendimento_presencial(
                    tickets_filtrados
            ),
            "taxa_atendimento_remoto":
                self.taxa_atendimento_remoto(
                    tickets_filtrados
            ),


            # =============================
            # GRÁFICOS
            # =============================

            "status_chart": [

                status[1],
                status[2],
                status[3],
                status[4],
                status[5],
                status[6],

            ],

            "categorias":

                self.chamados_por_categoria(
                    tickets_filtrados
            ),

            "top_clientes":
                self.top_clientes(
                    tickets_ranking
            ),

            "top_atendentes":

                self.top_atendentes(
                    tickets_filtrados
                ),

            "top_tecnicos_horas": 
                self.top_tecnicos_por_horas(
                    tickets_filtrados
                ),


            }

        return context

    def filtrar_tickets(
        self,
        tickets,
        cliente=None,
        ano=None,
        mes=None
    ):

        resultado = []

        for ticket in tickets:

            #
            # CLIENTE
            #

            if cliente:

                entidade = ticket.get(
                    CAMPOS_GLPI["ENTIDADE"],
                    ""
                )

                nome_cliente = entidade.split(">")[-1].strip()
                if nome_cliente != cliente:
                    continue

            #
            # DATA
            #

            data = ticket.get(
                CAMPOS_GLPI["DATA_ABERTURA"]
            )

            if data:

                data = datetime.strptime(
                    data,
                    "%Y-%m-%d %H:%M:%S"
                )

                if ano and data.year != int(ano):
                    continue

                if mes and data.month != int(mes):
                    continue

            resultado.append(ticket)
    
        return resultado

    def lista_anos(self, tickets):

        anos = set()

        for ticket in tickets:

            data = ticket.get(
                CAMPOS_GLPI["DATA_ABERTURA"]
            )

            if data:

                anos.add(data[:4])

        return sorted(anos, reverse=True)

    def buscar_usuarios(self):

        response = requests.get(
            f"{GLPI_URL}/User",
            headers=self.headers,
            params={
                "range": "0-99999"
            }
        )

        return response.json()
    
    def mapa_usuarios(self):
        """
        Retorna:

        {
            "967": "Carol Castro",
            "695": "João Silva",
            ...
        }

        Utiliza cache.
        """

        if GLPIClient._cache["usuarios"] is not None:
            return GLPIClient._cache["usuarios"]

        usuarios = self.buscar_usuarios()

        mapa = {}

        for usuario in usuarios:

            nome = " ".join(
                filter(
                    None,
                    [
                        usuario.get("firstname"),
                        usuario.get("realname"),
                    ]
                )
            )

            if not nome:
                nome = usuario.get("name")

            mapa[str(usuario["id"])] = nome

        GLPIClient._cache["usuarios"] = mapa

        return mapa

    def total_horas_atendimento(self, tickets):
        """
        Retorna o total de horas de atendimento
        considerando apenas os chamados fechados.

        O campo 154 vem em segundos na API.
        """

        total_segundos = 0

        for ticket in tickets:
            status = int(ticket.get(CAMPOS_GLPI["STATUS"], 0))
            if status == 6:  # Apenas chamados fechados
                tempo = ticket.get(CAMPOS_GLPI["TEMPO_SOLUCAO"])
                if tempo:
                    try:
                        total_segundos += int(tempo)
                    except Exception:
                        pass

        # Converte segundos para horas
        total_horas = total_segundos / 3600
        return round(total_horas, 2)

    def taxa_atendimento_presencial(self, tickets):
        """
        Calcula a taxa de atendimentos presenciais
        em relação ao total de chamados fechados.
        """

        total_fechados = 0
        total_presenciais = 0
        try:
            for ticket in tickets:
                status = int(ticket.get(CAMPOS_GLPI["STATUS"], 0))
                categoria = str(ticket.get(CAMPOS_GLPI["CATEGORIA"]) or "").lower()  # garante string
                if status == 6:  # Fechado
                    total_fechados += 1
                    if "presencial" in categoria:
                        total_presenciais += 1

            if total_fechados == 0:
                return 0
        except Exception as e:
            print(f"Erro: {e}")
            return 0

        return round((total_presenciais / total_fechados) * 100, 2)


    def taxa_atendimento_remoto(self, tickets):
        """
        Calcula a taxa de atendimentos remotos
        em relação ao total de chamados fechados.
        """

        total_fechados = 0
        total_remotos = 0
        try:
            for ticket in tickets:
                status = int(ticket.get(CAMPOS_GLPI["STATUS"], 0))
                categoria = str(ticket.get(CAMPOS_GLPI["CATEGORIA"]) or "").lower()  # garante string

                if status == 6:  # Fechado
                    total_fechados += 1
                    if "remoto" in categoria:
                        total_remotos += 1

            if total_fechados == 0:
                return 0
        except Exception as e:
            print(f"Erro: {e}")
            return 0

        return round((total_remotos / total_fechados) * 100, 2)

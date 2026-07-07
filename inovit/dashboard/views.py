from django.shortcuts import render
from dashboard.glpi import GLPIClient


# funcao home    
def home(request):
    # cria ums instancia do glpicliente, que faz conexao com o banco
    glpi = GLPIClient()
    #inicia a sessão
    glpi.iniciar_sessao()
    #lista de status
    '''
        | Código | Status       |
        | ------ | ------------ |
        | 1      | Novo         |
        | 2      | Em andamento |
        | 3      | Pendente     |
        | 4      | Solucionado  |
        | 5      | Fechado      |
        | 6      | Cancelado    |'

    '''
    #resgatando os chamados da base
    tickets = glpi.listar_tickets()
    #listando o total de chamados com o status 'novo'
    chamados_novos = glpi.total_chamados_por_status(1)
    #listando  o total de  chamados com o status em 'andamento'
    chamados_andamento = glpi.total_chamados_por_status(2)
    #listando  o total de  chamados com o status 'pendente'
    chamados_pendentes = glpi.total_chamados_por_status(3)
    #listando  o total de  chamados com o status 'solucionado'
    chamados_solucionados = glpi.total_chamados_por_status(4)
    #listando  o total de  chamados com o status 'fechado'
    chamados_fechados = glpi.total_chamados_por_status(5)
    #listando  o total de  chamados com o status 'cancelado'
    chamados_cancelados = glpi.total_chamados_por_status(6)
    #listando  o total de chamados 
    total_chamados = glpi.total_chamados()
    indice_solucao = glpi.indice_solucao()
  
    
    #fechando a sessão
    glpi.finalizar_sessao()

    #renderizando a home com os dados coletados
    return render(request, 'dashboard/home.html', {
        'tickets': tickets,
        'chamados_novos':chamados_novos,
        'chamados_andamento':chamados_andamento,
        'chamados_pendentes':chamados_pendentes,
        'chamados_solucionados':chamados_solucionados,  
        'chamados_fechados': chamados_fechados,
        "chamados_cancelados":chamados_cancelados,
        "total_chamados":total_chamados,
        "indice_solucao":indice_solucao,
        
    })


from django.shortcuts import render
from dashboard.glpi import GLPIClient


def carregar_dashboard(request, template):

    cliente = request.GET.get("cliente")
    ano = request.GET.get("ano")
    mes = request.GET.get("mes")

    glpi = GLPIClient()

    try:

        glpi.iniciar_sessao()

        context = glpi.dashboard(
            cliente=cliente,
            ano=ano,
            mes=mes
        )

        return render(
            request,
            template,
            context
        )

    finally:

        glpi.finalizar_sessao()


def home(request):
    return carregar_dashboard(
        request,
        "dashboard/home.html"
    )


def clientes(request):
    return carregar_dashboard(
        request,
        "dashboard/clientes.html"
    )
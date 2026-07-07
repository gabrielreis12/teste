from django.urls import path
from . import views


urlpatterns = [
    # rota para raiz da aplicação
    path('', views.home, name='home'),
    # path('dashboard', views.dashboard, name='dashboard'),
    path('clientes', views.clientes, name='clientes'),
    # path('relatorio/', relatorio, name='relatorio'),
]

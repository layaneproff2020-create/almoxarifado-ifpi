from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', auth_views.LoginView.as_view(template_name='estoque/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('catalogo/', views.catalogo, name='catalogo'),

    path('solicitar/', views.criar_solicitacao, name='criar_solicitacao'),
    path('meus-pedidos/', views.meus_pedidos, name='meus_pedidos'),

    path('materiais/', views.lista_materiais, name='lista_materiais'),
    path('materiais/novo/', views.material_form, name='material_novo'),
    path('materiais/<int:pk>/editar/', views.material_form, name='material_editar'),
    path('materiais/<int:pk>/entrada/', views.registrar_entrada, name='registrar_entrada'),
    path('solicitantes/', views.lista_solicitantes, name='lista_solicitantes'),
    path('solicitantes/novo/', views.solicitante_form, name='solicitante_novo'),
    path('pedidos-pendentes/', views.pedidos_pendentes, name='pedidos_pendentes'),
    path('pedidos/<int:pk>/atender/', views.atender_pedido, name='atender_pedido'),
    path('pedidos/<int:pk>/recusar/', views.recusar_pedido, name='recusar_pedido'),
]
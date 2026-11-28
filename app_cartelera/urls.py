
from django.urls import path
from . import views

urlpatterns = [

    path('guardar_pelicula/', views.guardar_pelicula, name='guardar_pelicula'),

    path('ver_peliculas/', views.ver_peliculas, name='ver_peliculas'),

    path('editar_pelicula/<int:id>/',views.editar_pelicula,name='editar_pelicula'),
]

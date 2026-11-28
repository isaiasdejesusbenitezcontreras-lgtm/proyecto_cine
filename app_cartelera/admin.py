
from django.contrib import admin
from .models import Pelicula


@admin.register(Pelicula)
class PeliculaAdmin(admin.ModelAdmin):

    list_display = ('titulo', 'fecha_registro')

    search_fields = ('titulo',)

    list_filter = ('fecha_registro',)

    ordering = ('-fecha_registro',)

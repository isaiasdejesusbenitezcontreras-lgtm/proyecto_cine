from django.db import models

class Pelicula(models.Model):

    titulo = models.CharField(max_length=150)

    imagen = models.ImageField(upload_to='peliculas/')

    video = models.FileField(upload_to='peliculas/videos/',
            blank=True, null=True)

    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo
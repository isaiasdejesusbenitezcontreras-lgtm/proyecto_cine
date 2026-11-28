
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from .models import Pelicula
from PIL import Image, UnidentifiedImageError
import os


def inicio(request):
    return render(request, 'cartelera/inicio.html')



@user_passes_test(
    lambda usuario: usuario.is_authenticated and usuario.is_superuser,
    login_url='/admin/login/'
)
def guardar_pelicula(request):

    mensaje = ''
    tipo = ''

    if request.method == 'POST':

        titulo = request.POST.get('titulo')
        imagen = request.FILES.get('imagen')
        video = request.FILES.get('video')

        if titulo and imagen and video:

            extension = os.path.splitext(video.name)[1].lower()
            if extension in ['.mp4', '.webm', '.ogg']:
                 mensaje = 'formato del video no permitido.'
                 tipo = 'error'

            try:
                imagen_abierta = Image.open(imagen)
                imagen_abierta.verify()

                imagen.seek(0)

                Pelicula.objects.create(
                    titulo=titulo,
                    imagen=imagen,
                    video=video
                )
       

                return redirect('guardar_pelicula')

            except (UnidentifiedImageError, OSError):
                mensaje = 'El archivo seleccionado no es una imagen válida.'
                tipo = 'error'

        else:
            mensaje = 'Debes completar todos los campos.'
            tipo = 'error'

    return render(
        request,
        'cartelera/guardar_pelicula.html',
        {
            'mensaje': mensaje,
            'tipo': tipo
        }
    )



def ver_peliculas(request):
    peliculas = Pelicula.objects.all().order_by('-fecha_registro')

    es_admin = (
        request.user.is_authenticated
        and request.user.is_superuser
    )

    return render(
        request,
        'cartelera/ver_peliculas.html',
        {
            'peliculas': peliculas,
            'es_admin': es_admin
        }
    )




@user_passes_test(
    lambda usuario: usuario.is_authenticated and usuario.is_superuser,
    login_url='/admin/login/'
)
def editar_pelicula(request, id):

    pelicula = get_object_or_404(Pelicula, id=id)

    mensaje = ''

    if request.method == 'POST':

        titulo = request.POST.get('titulo')
        imagen = request.FILES.get('imagen')
        video = request.FILES.get('video')

        if titulo:

            if video:
                extension = os.path.splitext(video.name)[1].lower()

                if extension not in ['.mp4', '.webm', '.ogg']:
                    mensaje = 'Formato de video no permitido.'

                else:
                    pelicula.titulo = titulo

                    if imagen:
                        try:
                            imagen_abierta = Image.open(imagen)
                            imagen_abierta.verify()
                            imagen.seek(0)
                            pelicula.imagen = imagen

                        except (UnidentifiedImageError, OSError):
                            mensaje = 'La imagen seleccionada no es válida.'

                    if not mensaje:
                        pelicula.video = video
                        pelicula.save()
                        return redirect('ver_peliculas')

            else:
                pelicula.titulo = titulo

                if imagen:
                    try:
                        imagen_abierta = Image.open(imagen)
                        imagen_abierta.verify()
                        imagen.seek(0)
                        pelicula.imagen = imagen

                    except (UnidentifiedImageError, OSError):
                        mensaje = 'La imagen seleccionada no es válida.'

                if not mensaje:
                    pelicula.save()
                    return redirect('ver_peliculas')

        else:
            mensaje = 'El título es obligatorio.'

    return render(
        request,
        'cartelera/editar_pelicula.html',
        {
            'pelicula': pelicula,
            'mensaje': mensaje
        }
    )




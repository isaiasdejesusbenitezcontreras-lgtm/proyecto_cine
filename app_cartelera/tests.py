
# Importo pytest para crear y ejecutar mis pruebas automatizadas.
import pytest

# Importo BytesIO para crear archivos en memoria sin guardarlos físicamente.
from io import BytesIO

# Importo reverse para obtener las direcciones URL usando sus nombres.
from django.urls import reverse

# Importo SimpleUploadedFile para simular la carga de archivos.
from django.core.files.uploadedfile import SimpleUploadedFile

# Importo get_user_model para utilizar el modelo de usuarios de Django.
from django.contrib.auth import get_user_model

# Importo Image para crear una imagen de prueba.
from PIL import Image

# Importo el modelo Pelicula que voy a utilizar en mis pruebas.
from .models import Pelicula


# PREPARACIÓN DE LAS PRUEBAS

# Creo un administrador para comprobar las funciones que requieren permisos.
@pytest.fixture
def administrador(db):

    # Obtengo el modelo de usuarios que utiliza mi proyecto.
    User = get_user_model()

    # Creo un usuario administrador con sus respectivos datos.
    return User.objects.create_superuser(
        username='admin_test',
        email='admin@test.com',
        password='Admin12345'
    )


# Creo un usuario normal para comprobar las restricciones de acceso.
@pytest.fixture
def usuario_normal(db):

    # Obtengo el modelo de usuarios de Django.
    User = get_user_model()

    # Creo un usuario que no tiene permisos de administrador.
    return User.objects.create_user(
        username='usuario_test',
        password='Usuario12345'
    )


# Creo una imagen de prueba para utilizarla al registrar una película.
@pytest.fixture
def imagen_prueba():

    # Creo un archivo temporal en memoria.
    archivo = BytesIO()

    # Genero una imagen de 100 por 100 píxeles.
    imagen = Image.new('RGB', (100, 100), color='red')

    # Guardo la imagen en formato PNG dentro del archivo temporal.
    imagen.save(archivo, format='PNG')

    # Convierto la imagen en un archivo que Django pueda recibir.
    return SimpleUploadedFile(
        'prueba.png',
        archivo.getvalue(),
        content_type='image/png'
    )


# Creo una película de ejemplo para reutilizarla en diferentes pruebas.
@pytest.fixture
def pelicula(db, imagen_prueba):

    # Registro una película en la base de datos de pruebas.
    return Pelicula.objects.create(
        titulo='Película de prueba',
        imagen=imagen_prueba
    )


# ==========================================
# PRUEBA 1: COMPROBAR LA PÁGINA PRINCIPAL
# ==========================================

# Compruebo que la página principal de mi proyecto cargue correctamente.
def test_inicio(client):

    # Realizo una solicitud GET a la página de inicio.
    respuesta = client.get(reverse('inicio'))

    # Verifico que el servidor responda con el código 200 (correcto).
    assert respuesta.status_code == 200


# ==========================================
# PRUEBA 2: CONSULTAR LA CARTELERA
# ==========================================

# Compruebo que la página donde muestro las películas funcione.
def test_ver_peliculas(client,db):

    # Realizo una solicitud para ingresar a la cartelera.
    respuesta = client.get(reverse('ver_peliculas'))

    # Verifico que la página cargue correctamente.
    assert respuesta.status_code == 200


# ==========================================
# PRUEBA 3: MOSTRAR PELÍCULAS REGISTRADAS
# ==========================================

# Compruebo que una película registrada aparezca en la cartelera.
def test_listar_peliculas(client, pelicula):

    # Ingreso a la página donde se muestran las películas.
    respuesta = client.get(reverse('ver_peliculas'))

    # Verifico que la cartelera cargue correctamente.
    assert respuesta.status_code == 200

    # Compruebo que el título de mi película aparezca en la página.
    assert pelicula.titulo in respuesta.content.decode()


# ==========================================
# PRUEBA 4: BLOQUEAR EL REGISTRO SIN INICIAR SESIÓN
# ==========================================

# Compruebo que un usuario sin iniciar sesión no pueda registrar películas.
def test_guardar_sin_login(client):

    # Intento ingresar a la página de registro sin autenticarme.
    respuesta = client.get(reverse('guardar_pelicula'))

    # Verifico que Django me redirija a otra página.
    assert respuesta.status_code == 302

    # Compruebo que la redirección corresponda al inicio de sesión.
    assert '/admin/login/' in respuesta.url


# ==========================================
# PRUEBA 5: ACCESO DEL ADMINISTRADOR AL REGISTRO
# ==========================================

# Compruebo que un administrador pueda ingresar al registro de películas.
def test_guardar_como_administrador(client, administrador):

    # Inicio sesión utilizando el usuario administrador.
    client.force_login(administrador)

    # Ingreso a la página de registro de películas.
    respuesta = client.get(reverse('guardar_pelicula'))

    # Verifico que el administrador pueda acceder correctamente.
    assert respuesta.status_code == 200


# ==========================================
# PRUEBA 6: BLOQUEAR LA EDICIÓN A USUARIOS NORMALES
# ==========================================

# Compruebo que un usuario normal no pueda editar películas.
def test_usuario_normal_no_puede_editar(
    client, usuario_normal, pelicula
):

    # Inicio sesión con una cuenta de usuario normal.
    client.force_login(usuario_normal)

    # Intento ingresar a la página de edición de una película.
    respuesta = client.get(
        reverse('editar_pelicula', args=[pelicula.id])
    )

    # Verifico que el sistema me redirija porque no tengo permisos.
    assert respuesta.status_code == 302

    # Compruebo que la redirección sea hacia el inicio de sesión.
    assert '/admin/login/' in respuesta.url


# ==========================================
# PRUEBA 7: ACCESO DEL ADMINISTRADOR A LA EDICIÓN
# ==========================================

# Compruebo que el administrador pueda acceder a editar una película.
def test_administrador_puede_editar(
    client, administrador, pelicula
):

    # Inicio sesión con mi cuenta de administrador.
    client.force_login(administrador)

    # Ingreso a la página de edición de la película.
    respuesta = client.get(
        reverse('editar_pelicula', args=[pelicula.id])
    )

    # Verifico que el administrador pueda acceder a la página.
    assert respuesta.status_code == 200


# ==========================================
# PRUEBA 8: BUSCAR UNA PELÍCULA INEXISTENTE
# ==========================================

# Compruebo que el sistema responda correctamente
# cuando intento editar una película que no existe.
def test_editar_pelicula_inexistente(client, administrador):

    # Inicio sesión como administrador.
    client.force_login(administrador)

    # Intento ingresar a una película con un identificador inexistente.
    respuesta = client.get(
        reverse('editar_pelicula', args=[99999])
    )

    # Verifico que Django responda con el error 404 (no encontrado).
    assert respuesta.status_code == 404


# ==========================================
# PRUEBA 9: COMPROBAR LA CREACIÓN DE UNA PELÍCULA
# ==========================================

# Compruebo que mi modelo permita registrar una película correctamente.
def test_crear_pelicula(pelicula):

    # Verifico que el título de la película sea el esperado.
    assert pelicula.titulo == 'Película de prueba'

    # Compruebo que exista un registro en la base de datos de pruebas.
    assert Pelicula.objects.count() == 1


# ==========================================
# PRUEBA 10: COMPROBAR EL NOMBRE DE LA PELÍCULA
# ==========================================

# Compruebo que el método __str__ de mi modelo
# devuelva correctamente el título de la película.
def test_nombre_pelicula(pelicula):

    # Verifico que la representación del objeto sea su título.
    assert str(pelicula) == 'Película de prueba'

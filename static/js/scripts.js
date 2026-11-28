
// VISTA PREVIA DE LA IMAGEN

const campoImagen = document.getElementById('imagen');
const vistaPrevia = document.getElementById('vistaPrevia');

if (campoImagen && vistaPrevia) {

    campoImagen.addEventListener('change', function () {

        const archivo = this.files[0];

        if (archivo) {

            vistaPrevia.src = URL.createObjectURL(archivo);
            vistaPrevia.style.display = 'block';

        }

    });

}


// CONFIRMAR PUBLICACION

const formulario = document.getElementById('formularioPelicula');

if (formulario) {

    formulario.addEventListener('submit', function (evento) {

        const confirmar = confirm(
            '¿Estás seguro de que deseas publicar esta película?'
        );

        if (!confirmar) {
            evento.preventDefault();
        }

    });

}

from collections import deque
from django.shortcuts import render, redirect
from .models import Encuestado, Pregunta, Respuesta
from django.contrib import messages
from django.db import transaction

def index_encuesta(request):
    if request.method == 'POST':
        if 'numero_documento' in request.POST:
            # Guardar datos del encuestado
            tipo_documento = request.POST.get('tipo_documento')  
            numero_documento = request.POST.get('numero_documento')
            nombre_completo = request.POST.get('nombre_completo')
            cargo = request.POST.get('cargo')
            sede = request.POST.get('sede')
            unidad_negocio = request.POST.get('unidad_negocio')
            proceso = request.POST.get('proceso')
            otro_cargo = request.POST.get('otro_cargo')
            acepto_consentimiento = request.POST.get('acepto_consentimiento')

            errores = {}

            # Validaciones
            if not acepto_consentimiento:
                return render(request, 'encuesta/index.html', {
                    'errores': {'consentimiento': 'Debe aceptar el consentimiento informado para continuar.'}
                })
            if not tipo_documento:
                errores['tipo_documento'] = "Seleccione un tipo de documento."
            if not numero_documento:
                errores['numero_documento'] = "Ingrese el número de documento."
            elif not numero_documento.isdigit():
                errores['numero_documento'] = "El número de documento debe ser numérico."
            elif len(numero_documento) < 6 or len(numero_documento) > 10:
                errores['numero_documento'] = "Debe tener entre 6 y 10 dígitos."

            if not nombre_completo:
                errores['nombre_completo'] = "Ingrese el nombre completo."
            elif not nombre_completo.replace(" ", "").isalpha():
                errores['nombre_completo'] = "El nombre completo solo debe contener letras y espacios."

            if cargo and not cargo.replace(" ", "").isalpha():
                errores['cargo'] = "El cargo solo debe contener letras y espacios."

            if not sede:
                errores['sede'] = "Seleccione una sede."
            if not cargo:
                errores['cargo'] = "Seleccione el cargo."
            if cargo == "OTRO" and not otro_cargo:
                errores['otro_cargo'] = "Ingrese el cargo."
            if not unidad_negocio:
                errores['unidad_negocio'] = "Seleccione una unidad de negocio."
            if not proceso:
                errores['proceso'] = "Seleccione un proceso."

            # Verificar si el número de documento ya ha respondido la encuesta
            if numero_documento:
                try:
                    encuestado_existente = Encuestado.objects.get(NUMERO_DOCUMENTO=numero_documento)
                    # Verificar si ya tiene respuestas
                    if Respuesta.objects.filter(USUARIO=encuestado_existente).exists():
                        errores['numero_documento'] = f"El número de documento {numero_documento} ya ha respondido la encuesta anteriormente."
                except Encuestado.DoesNotExist:
                    # El encuestado no existe, puede continuar
                    pass

            # Si hay errores, mostrarlos todos
            if errores:
                return render(request, 'encuesta/index.html', {'errores': errores})

            # Usar transacción atómica para asegurar la consistencia de datos
            with transaction.atomic():
                cargo_final = otro_cargo if cargo == "OTRO" and otro_cargo else cargo
                encuestado, created = Encuestado.objects.get_or_create(
                    NUMERO_DOCUMENTO=numero_documento,
                    defaults={
                        'TIPO_DOCUMENTO': tipo_documento,
                        'NOMBRE_COMPLETO': nombre_completo,
                        'CARGO': cargo_final,
                        'SEDE': sede,
                        'UNIDAD_NEGOCIO': unidad_negocio,
                        'PROCESO': proceso,
                    }
                )

                # Si el encuestado ya existe pero NO tiene respuestas, actualizar sus datos
                if not created:
                    # Verificar nuevamente que no tenga respuestas (por seguridad)
                    if not Respuesta.objects.filter(USUARIO=encuestado).exists():
                        encuestado.TIPO_DOCUMENTO = tipo_documento
                        encuestado.NOMBRE_COMPLETO = nombre_completo
                        encuestado.CARGO = otro_cargo if cargo == "OTRO" and otro_cargo else cargo
                        encuestado.SEDE = sede
                        encuestado.UNIDAD_NEGOCIO = unidad_negocio
                        encuestado.PROCESO = proceso
                        encuestado.save()
                    else:
                        # Esto no debería pasar por la validación anterior, pero por seguridad
                        messages.error(request, f"El número de documento {numero_documento} ya ha respondido la encuesta.")
                        return render(request, 'encuesta/index.html', {
                            'errores': {'numero_documento': f"El número de documento {numero_documento} ya ha respondido la encuesta."}
                        })

                # Traer preguntas con categoría y dimensión
                preguntas_qs = Pregunta.objects.select_related('CATEGORIA', 'DIMENSION').all()

                # Agrupar preguntas por categoría
                grupos_categoria = {}
                for pregunta in preguntas_qs:
                    cat = pregunta.CATEGORIA.NOMBRE
                    if cat not in grupos_categoria:
                        grupos_categoria[cat] = deque()
                    grupos_categoria[cat].append(pregunta)

                # Intercalar preguntas usando round-robin por categoría
                intercaladas = []
                while any(grupos_categoria.values()):
                    for cat in list(grupos_categoria.keys()):
                        if grupos_categoria[cat]:
                            intercaladas.append(grupos_categoria[cat].popleft())

                niveles = [5, 4, 3, 2, 1]

                context = {
                    'encuestado': encuestado,
                    'preguntas': intercaladas,
                    'niveles': niveles
                }
                return render(request, 'encuesta/preguntas.html', context)

        elif 'encuestado_id' in request.POST:
            # Guardar respuestas
            try:
                encuestado_id = request.POST['encuestado_id']
                encuestado = Encuestado.objects.get(id=encuestado_id)
                
                # Verificar nuevamente que no tenga respuestas (doble seguridad)
                if Respuesta.objects.filter(USUARIO=encuestado).exists():
                    messages.error(request, "Error: Este usuario ya ha respondido la encuesta anteriormente.")
                    return redirect('index_encuesta')
                
                # Verificar que todas las preguntas estén respondidas
                preguntas_count = Pregunta.objects.count()
                respuestas_count = 0
                
                # Usar transacción atómica para asegurar que todas las respuestas se guarden
                with transaction.atomic():
                    for key, value in request.POST.items():
                        if key.startswith('pregunta_'):
                            pregunta_id = int(key.split('_')[1])
                            nivel = int(value)
                            respuestas_count += 1
                            
                            # Obtener la pregunta para tener acceso a categoría y dimensión
                            pregunta = Pregunta.objects.get(id=pregunta_id)
                            
                            # Crear la respuesta
                            Respuesta.objects.create(
                                USUARIO=encuestado,
                                PREGUNTA=pregunta,
                                CASI_SIEMPRE_ES_VERDAD=5 if nivel == 5 else 0,
                                FRECUENTEMENTE_ES_VERDAD=4 if nivel == 4 else 0,
                                A_VECES_ES_VERDAD_A_VECES_NO=3 if nivel == 3 else 0,
                                POCAS_VECES_ES_VERDAD=2 if nivel == 2 else 0,
                                CASI_NUNCA_ES_VERDAD=1 if nivel == 1 else 0,
                                CATEGORIA=pregunta.CATEGORIA,
                                DIMENSION=pregunta.DIMENSION,
                            )
                    
                    # Verificar que se respondieron todas las preguntas
                    if respuestas_count < preguntas_count:
                        messages.error(request, f"Faltan {preguntas_count - respuestas_count} pregunta(s) por responder.")
                        
                        # Recargar la página de preguntas
                        preguntas_qs = Pregunta.objects.select_related('CATEGORIA', 'DIMENSION').all()
                        grupos_categoria = {}
                        for pregunta in preguntas_qs:
                            cat = pregunta.CATEGORIA.NOMBRE
                            if cat not in grupos_categoria:
                                grupos_categoria[cat] = deque()
                            grupos_categoria[cat].append(pregunta)

                        intercaladas = []
                        while any(grupos_categoria.values()):
                            for cat in list(grupos_categoria.keys()):
                                if grupos_categoria[cat]:
                                    intercaladas.append(grupos_categoria[cat].popleft())

                        niveles = [5, 4, 3, 2, 1]

                        context = {
                            'encuestado': encuestado,
                            'preguntas': intercaladas,
                            'niveles': niveles,
                            'error_message': f"Faltan {preguntas_count - respuestas_count} pregunta(s) por responder."
                        }
                        return render(request, 'encuesta/preguntas.html', context)
                
                messages.success(request, "¡Encuesta completada con éxito! Gracias por participar.")
                return redirect('index_encuesta')  # Redirigir a la página principal
                
            except Encuestado.DoesNotExist:
                messages.error(request, "Error: Encuestado no encontrado.")
            except Exception as e:
                messages.error(request, f"Error al guardar las respuestas: {str(e)}")

    return render(request, 'encuesta/index.html')

def ver_consentimiento(request):
    return render(request, 'encuesta/consentimiento.html')
from django.db import models

# Datos del Encuestado
class Encuestado(models.Model):
    TIPO_DOC_CHOICES = [
        ('CC', 'Cédula de Ciudadanía'),
        ('TI', 'Tarjeta de Identidad'),
        ('CE', 'Cédula de Extranjería'),
        ('PA', 'Pasaporte'),
    ]

    TIPO_DOCUMENTO = models.CharField(max_length=5, choices=TIPO_DOC_CHOICES)
    NUMERO_DOCUMENTO = models.CharField(max_length=50, unique=True)
    NOMBRE_COMPLETO = models.CharField(max_length=150)
    CARGO = models.CharField(max_length=100, blank=True, null=True)
    SEDE = models.CharField(max_length=100, blank=True, null=True)
    UNIDAD_NEGOCIO = models.CharField(max_length=100, blank=True, null=True)
    PROCESO = models.CharField(max_length=100, blank=True, null=True)
    FECHA_REGISTRO = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ENC_ENCUESTADOS'
        managed = False

    def __str__(self):
        return f"{self.NOMBRE_COMPLETO} ({self.NUMERO_DOCUMENTO})"


# Dimensión de las preguntas
class Dimension(models.Model):
    NOMBRE = models.CharField(max_length=100)

    class Meta:
        db_table = 'ENC_DIMENSIONES'
        managed = False

    def __str__(self):
        return self.NOMBRE


# Categorías de las preguntas (una categoría puede tener varias dimensiones)
class Categoria(models.Model):
    NOMBRE = models.CharField(max_length=100)
    DIMENSIONES = models.ManyToManyField(Dimension, related_name="categorias")

    class Meta:
        db_table = 'ENC_CATEGORIAS'
        managed = False

    def __str__(self):
        return self.NOMBRE


# Preguntas de la encuesta (cada pregunta pertenece a una categoría)
class Pregunta(models.Model):
    TEXTO = models.TextField()
    CATEGORIA = models.ForeignKey(Categoria, on_delete=models.CASCADE, related_name="preguntas")
    DIMENSION = models.ForeignKey(Dimension, on_delete=models.CASCADE, related_name="preguntas")

    class Meta:
        db_table = 'ENC_PREGUNTAS'
        managed = False

    def __str__(self):
        return self.TEXTO


# Respuestas de un usuario a una pregunta (con los 5 niveles)
class Respuesta(models.Model):
    USUARIO = models.ForeignKey(Encuestado, on_delete=models.CASCADE, related_name="respuestas")
    PREGUNTA = models.ForeignKey(Pregunta, on_delete=models.CASCADE, related_name="respuestas")
    CATEGORIA = models.ForeignKey(Categoria, on_delete=models.CASCADE, null=True, blank=True)
    DIMENSION = models.ForeignKey(Dimension, on_delete=models.CASCADE, null=True, blank=True)

    CASI_SIEMPRE_ES_VERDAD = models.IntegerField(default=0)
    FRECUENTEMENTE_ES_VERDAD = models.IntegerField(default=0)
    A_VECES_ES_VERDAD_A_VECES_NO = models.IntegerField(default=0)
    POCAS_VECES_ES_VERDAD = models.IntegerField(default=0)
    CASI_NUNCA_ES_VERDAD = models.IntegerField(default=0)

    class Meta:
        db_table = 'ENC_RESPUESTAS'
        managed = False

    def __str__(self):
        return f"{self.USUARIO} - {self.PREGUNTA}"

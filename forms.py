from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SelectField, TextAreaField, DateField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Optional

def validate_unique(model_class, field_name, exclude_id=None):
    """Factory para crear validadores de unicidad"""
    def _validate(form, field):
        query = model_class.query.filter(getattr(model_class, field_name) == field.data)
        if exclude_id:
            query = query.filter(model_class.id != exclude_id)
        if query.first():
            raise ValidationError(f'Este {field_name} ya está en uso.')
    return _validate


class LoginForm(FlaskForm):
    """Formulario de login"""
    username = StringField('Usuario', validators=[DataRequired(), Length(min=4, max=80)])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    remember_me = BooleanField('Recordarme')
    submit = SubmitField('Iniciar Sesión')


class CambiarPasswordForm(FlaskForm):
    """Formulario para cambiar contraseña"""
    password_actual = PasswordField('Contraseña Actual', validators=[DataRequired()])
    password_nueva = PasswordField('Nueva Contraseña', validators=[
        DataRequired(), 
        Length(min=6, message='La contraseña debe tener al menos 6 caracteres')
    ])
    password_confirmar = PasswordField('Confirmar Nueva Contraseña', validators=[
        DataRequired(),
        EqualTo('password_nueva', message='Las contraseñas no coinciden')
    ])
    submit = SubmitField('Cambiar Contraseña')


class CursoForm(FlaskForm):
    """Formulario para crear/editar curso"""
    nombre = StringField('Nombre del Curso', validators=[DataRequired(), Length(max=100)])
    codigo = StringField('Código', validators=[DataRequired(), Length(max=20)])
    descripcion = TextAreaField('Descripción', validators=[Length(max=500)])
    profesor_id = SelectField('Profesor', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Guardar Curso')
    
    def validate_codigo(self, codigo):
        """Valida que el código sea único"""
        from models import Curso
        curso = Curso.query.filter_by(codigo=codigo.data).first()
        if curso and (not hasattr(self, 'curso_id') or curso.id != self.curso_id):
            raise ValidationError('Este código de curso ya está en uso.')


class AlumnoForm(FlaskForm):
    """Formulario para crear/editar alumno"""
    dni = StringField('DNI', validators=[DataRequired(), Length(max=20)])
    nombre = StringField('Nombre', validators=[DataRequired(), Length(max=100)])
    apellido = StringField('Apellido', validators=[DataRequired(), Length(max=100)])
    email = StringField('Email', validators=[Email(), Length(max=120)])
    telefono = StringField('Teléfono', validators=[Length(max=20)])
    submit = SubmitField('Guardar Alumno')
    
    def validate_dni(self, dni):
        """Valida que el DNI sea único"""
        from models import Alumno
        alumno = Alumno.query.filter_by(dni=dni.data).first()
        if alumno and (not hasattr(self, 'alumno_id') or alumno.id != self.alumno_id):
            raise ValidationError('Este DNI ya está registrado.')


class UsuarioForm(FlaskForm):
    """Formulario para crear/editar usuario"""
    username = StringField('Usuario', validators=[DataRequired(), Length(min=4, max=80)])
    email = StringField('Email', validators=[Optional(), Email(), Length(max=120)])  # Email opcional
    nombre = StringField('Nombre', validators=[DataRequired(), Length(max=100)])
    apellido = StringField('Apellido', validators=[DataRequired(), Length(max=100)])
    rol = SelectField('Rol', choices=[('profesor', 'Profesor'), ('administrador', 'Administrador')], 
                      validators=[DataRequired()])
    password = PasswordField('Contraseña', validators=[
        Optional(),
        Length(min=6, message='La contraseña debe tener al menos 6 caracteres')
    ])
    submit = SubmitField('Guardar Usuario')
    
    def validate_username(self, username):
        """Valida que el username sea único"""
        from models import Usuario
        usuario = Usuario.query.filter_by(username=username.data).first()
        if usuario and (not hasattr(self, 'usuario_id') or usuario.id != self.usuario_id):
            raise ValidationError('Este nombre de usuario ya está en uso.')
    
    def validate_email(self, email):
        """Valida que el email sea único (solo si se proporciona)"""
        if email.data:  # Solo validar si se proporciona un email
            from models import Usuario
            usuario = Usuario.query.filter_by(email=email.data).first()
            if usuario and (not hasattr(self, 'usuario_id') or usuario.id != self.usuario_id):
                raise ValidationError('Este email ya está registrado.')


class AsistenciaForm(FlaskForm):
    """Formulario para cargar asistencia"""
    fecha = DateField('Fecha', validators=[DataRequired()], format='%Y-%m-%d')
    submit = SubmitField('Guardar Asistencia')


class AsignarAlumnoCursoForm(FlaskForm):
    """Formulario para asignar alumno a curso"""
    alumno_id = SelectField('Alumno', coerce=int, validators=[DataRequired()])
    curso_id = SelectField('Curso', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Asignar Alumno')


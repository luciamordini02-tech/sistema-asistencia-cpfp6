from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class Usuario(UserMixin, db.Model):
    """Modelo de usuario con roles"""
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=True)  # Email opcional
    password_hash = db.Column(db.String(255), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100), nullable=False)
    rol = db.Column(db.String(20), nullable=False, default='profesor')  # 'profesor' o 'administrador'
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    cursos_asignados = db.relationship('Curso', backref='profesor', lazy=True)
    
    def set_password(self, password):
        """Encripta y guarda la contraseña"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verifica la contraseña"""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """Verifica si el usuario es administrador"""
        return self.rol == 'administrador'
    
    def __repr__(self):
        return f'<Usuario {self.username}>'


class Curso(db.Model):
    """Modelo de curso"""
    __tablename__ = 'cursos'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    codigo = db.Column(db.String(20), unique=True, nullable=False, index=True)
    descripcion = db.Column(db.Text)
    profesor_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    alumnos = db.relationship('AlumnoCurso', backref='curso', lazy=True, cascade='all, delete-orphan')
    asistencias = db.relationship('Asistencia', backref='curso', lazy=True)
    
    def __repr__(self):
        return f'<Curso {self.codigo}: {self.nombre}>'


class Alumno(db.Model):
    """Modelo de alumno"""
    __tablename__ = 'alumnos'
    
    id = db.Column(db.Integer, primary_key=True)
    dni = db.Column(db.String(20), unique=True, nullable=False, index=True)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120))
    telefono = db.Column(db.String(20))
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    cursos = db.relationship('AlumnoCurso', backref='alumno', lazy=True, cascade='all, delete-orphan')
    asistencias = db.relationship('Asistencia', backref='alumno', lazy=True)
    
    def __repr__(self):
        return f'<Alumno {self.dni}: {self.nombre} {self.apellido}>'


class AlumnoCurso(db.Model):
    """Tabla intermedia para relación muchos a muchos entre Alumno y Curso"""
    __tablename__ = 'alumno_curso'
    
    id = db.Column(db.Integer, primary_key=True)
    alumno_id = db.Column(db.Integer, db.ForeignKey('alumnos.id'), nullable=False)
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'), nullable=False)
    fecha_inscripcion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Índice único para evitar duplicados
    __table_args__ = (db.UniqueConstraint('alumno_id', 'curso_id', name='uq_alumno_curso'),)
    
    def __repr__(self):
        return f'<AlumnoCurso {self.alumno_id}-{self.curso_id}>'


class Asistencia(db.Model):
    """Modelo de registro de asistencia"""
    __tablename__ = 'asistencias'
    
    id = db.Column(db.Integer, primary_key=True)
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id'), nullable=False)
    alumno_id = db.Column(db.Integer, db.ForeignKey('alumnos.id'), nullable=False)
    fecha = db.Column(db.Date, nullable=False, index=True)
    presente = db.Column(db.Boolean, default=True)  # True = presente, False = ausente
    observaciones = db.Column(db.Text)
    usuario_carga_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    fecha_carga = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relación con usuario que cargó la asistencia
    usuario_carga = db.relationship('Usuario', foreign_keys=[usuario_carga_id])
    
    # Índice único para evitar duplicados de asistencia en el mismo día
    __table_args__ = (db.UniqueConstraint('curso_id', 'alumno_id', 'fecha', name='uq_asistencia_dia'),)
    
    def __repr__(self):
        estado = "Presente" if self.presente else "Ausente"
        return f'<Asistencia {self.alumno_id} - {self.fecha}: {estado}>'


from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime, date
from models import db, Usuario, Curso, Alumno, AlumnoCurso, Asistencia
from forms import (
    LoginForm, CursoForm, AlumnoForm, UsuarioForm, 
    AsistenciaForm, AsignarAlumnoCursoForm
)
from auth import admin_required, profesor_required

routes = Blueprint('routes', __name__)


@routes.route('/')
def index():
    """Página principal - redirige al login"""
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for('routes.admin_dashboard'))
        else:
            return redirect(url_for('routes.dashboard'))
    return redirect(url_for('routes.login'))


@routes.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login"""
    if current_user.is_authenticated:
        return redirect(url_for('routes.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(username=form.username.data).first()
        
        if usuario and usuario.check_password(form.password.data) and usuario.activo:
            login_user(usuario, remember=form.remember_me.data)
            flash(f'¡Bienvenido, {usuario.nombre}!', 'success')
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            if usuario.is_admin():
                return redirect(url_for('routes.admin_dashboard'))
            else:
                return redirect(url_for('routes.dashboard'))
        else:
            flash('Usuario o contraseña incorrectos, o cuenta inactiva.', 'danger')
    
    return render_template('login.html', form=form)


@routes.route('/logout')
@login_required
def logout():
    """Cerrar sesión"""
    logout_user()
    flash('Sesión cerrada correctamente.', 'info')
    return redirect(url_for('routes.login'))


@routes.route('/dashboard')
@profesor_required
def dashboard():
    """Dashboard del profesor con estadísticas y gráficos"""
    if current_user.is_admin():
        return redirect(url_for('routes.admin_dashboard'))
    
    # Obtener cursos asignados al profesor
    cursos = Curso.query.filter_by(profesor_id=current_user.id, activo=True).all()
    
    # Obtener estadísticas recientes
    hoy = date.today()
    curso_ids = [curso.id for curso in cursos]
    
    # Estadísticas del día
    asistencias_hoy = Asistencia.query.filter(
        Asistencia.curso_id.in_(curso_ids),
        Asistencia.fecha == hoy
    ).count() if curso_ids else 0
    
    presentes_hoy = Asistencia.query.filter(
        Asistencia.curso_id.in_(curso_ids),
        Asistencia.fecha == hoy,
        Asistencia.presente == True
    ).count() if curso_ids else 0
    
    ausentes_hoy = asistencias_hoy - presentes_hoy
    
    # Estadísticas de la última semana
    from datetime import timedelta
    semana_pasada = hoy - timedelta(days=7)
    asistencias_semana = Asistencia.query.filter(
        Asistencia.curso_id.in_(curso_ids),
        Asistencia.fecha >= semana_pasada,
        Asistencia.fecha <= hoy
    ).all() if curso_ids else []
    
    # Calcular porcentaje de asistencia por curso
    estadisticas_cursos = []
    for curso in cursos:
        total_alumnos = len(curso.alumnos)
        if total_alumnos > 0:
            # Últimos 30 días
            fecha_inicio = hoy - timedelta(days=30)
            asistencias_curso = Asistencia.query.filter(
                Asistencia.curso_id == curso.id,
                Asistencia.fecha >= fecha_inicio,
                Asistencia.presente == True
            ).count()
            
            # Total de registros posibles (días * alumnos)
            dias_clase = 30  # Aproximado
            total_posible = dias_clase * total_alumnos
            porcentaje = (asistencias_curso / total_posible * 100) if total_posible > 0 else 0
            
            estadisticas_cursos.append({
                'curso': curso,
                'total_alumnos': total_alumnos,
                'porcentaje': round(porcentaje, 1)
            })
        else:
            estadisticas_cursos.append({
                'curso': curso,
                'total_alumnos': 0,
                'porcentaje': 0
            })
    
    # Datos para gráfico de asistencia semanal
    dias_semana = []
    presentes_semana = []
    for i in range(7):
        fecha_dia = hoy - timedelta(days=6-i)
        dias_semana.append(fecha_dia.strftime('%d/%m'))
        presentes = Asistencia.query.filter(
            Asistencia.curso_id.in_(curso_ids),
            Asistencia.fecha == fecha_dia,
            Asistencia.presente == True
        ).count() if curso_ids else 0
        presentes_semana.append(presentes)
    
    return render_template('dashboard_profesor.html', 
                         cursos=cursos, 
                         asistencias_hoy=asistencias_hoy,
                         presentes_hoy=presentes_hoy,
                         ausentes_hoy=ausentes_hoy,
                         estadisticas_cursos=estadisticas_cursos,
                         dias_semana=dias_semana,
                         presentes_semana=presentes_semana)


@routes.route('/cargar_asistencia/<int:curso_id>', methods=['GET', 'POST'])
@profesor_required
def cargar_asistencia(curso_id):
    """Cargar asistencia de un curso"""
    curso = Curso.query.get_or_404(curso_id)
    
    # Verificar que el profesor tenga acceso a este curso
    if curso.profesor_id != current_user.id and not current_user.is_admin():
        flash('No tiene permisos para acceder a este curso.', 'danger')
        return redirect(url_for('routes.dashboard'))
    
    form = AsistenciaForm()
    
    # Obtener alumnos del curso
    alumnos_curso = AlumnoCurso.query.filter_by(curso_id=curso_id).join(Alumno).filter(Alumno.activo == True).all()
    alumnos = [ac.alumno for ac in alumnos_curso]
    
    # Si no hay alumnos, mostrar mensaje
    if not alumnos:
        flash('Este curso no tiene alumnos asignados.', 'warning')
        return redirect(url_for('routes.dashboard'))
    
    if form.validate_on_submit():
        fecha_asistencia = form.fecha.data
        
        # Obtener datos del formulario
        asistencias_data = request.form.getlist('asistencia')
        observaciones_data = request.form.get('observaciones', '')
        
        # Procesar cada alumno
        for alumno in alumnos:
            asistencia_id = f'asistencia_{alumno.id}'
            presente = asistencia_id in asistencias_data
            
            # Verificar si ya existe un registro para este día
            asistencia_existente = Asistencia.query.filter_by(
                curso_id=curso_id,
                alumno_id=alumno.id,
                fecha=fecha_asistencia
            ).first()
            
            if asistencia_existente:
                # Actualizar registro existente
                asistencia_existente.presente = presente
                asistencia_existente.observaciones = observaciones_data
                asistencia_existente.usuario_carga_id = current_user.id
                asistencia_existente.fecha_carga = datetime.utcnow()
            else:
                # Crear nuevo registro
                nueva_asistencia = Asistencia(
                    curso_id=curso_id,
                    alumno_id=alumno.id,
                    fecha=fecha_asistencia,
                    presente=presente,
                    observaciones=observaciones_data,
                    usuario_carga_id=current_user.id
                )
                db.session.add(nueva_asistencia)
        
        db.session.commit()
        flash(f'Asistencia guardada correctamente para {fecha_asistencia.strftime("%d/%m/%Y")}.', 'success')
        return redirect(url_for('routes.dashboard'))
    
    # Si no hay fecha en el formulario, usar la fecha de hoy por defecto
    if not form.fecha.data:
        form.fecha.data = date.today()
    
    # Obtener asistencias del día seleccionado para pre-cargar el formulario
    fecha_seleccionada = form.fecha.data
    asistencias_dia = {}
    if fecha_seleccionada:
        asistencias = Asistencia.query.filter_by(
            curso_id=curso_id,
            fecha=fecha_seleccionada
        ).all()
        asistencias_dia = {a.alumno_id: a for a in asistencias}
    
    return render_template('cargar_asistencia.html', 
                         form=form, 
                         curso=curso, 
                         alumnos=alumnos,
                         asistencias_dia=asistencias_dia)


# ==================== RUTAS DE ADMINISTRACIÓN ====================

@routes.route('/admin')
@admin_required
def admin_dashboard():
    """Dashboard del administrador con estadísticas y gráficos"""
    # Estadísticas generales
    total_cursos = Curso.query.filter_by(activo=True).count()
    total_alumnos = Alumno.query.filter_by(activo=True).count()
    total_profesores = Usuario.query.filter_by(rol='profesor', activo=True).count()
    
    # Asistencias del día
    hoy = date.today()
    asistencias_hoy = Asistencia.query.filter_by(fecha=hoy).count()
    presentes_hoy = Asistencia.query.filter_by(fecha=hoy, presente=True).count()
    ausentes_hoy = asistencias_hoy - presentes_hoy
    
    # Estadísticas de la semana
    from datetime import timedelta
    semana_pasada = hoy - timedelta(days=7)
    asistencias_semana = Asistencia.query.filter(
        Asistencia.fecha >= semana_pasada,
        Asistencia.fecha <= hoy
    ).all()
    
    # Porcentaje de asistencia general
    total_registros = len(asistencias_semana)
    total_presentes = sum(1 for a in asistencias_semana if a.presente)
    porcentaje_asistencia = (total_presentes / total_registros * 100) if total_registros > 0 else 0
    
    # Estadísticas por curso
    cursos_activos = Curso.query.filter_by(activo=True).all()
    estadisticas_por_curso = []
    for curso in cursos_activos:
        asistencias_curso = Asistencia.query.filter(
            Asistencia.curso_id == curso.id,
            Asistencia.fecha >= semana_pasada
        ).all()
        if asistencias_curso:
            presentes_curso = sum(1 for a in asistencias_curso if a.presente)
            porcentaje_curso = (presentes_curso / len(asistencias_curso) * 100)
            estadisticas_por_curso.append({
                'curso': curso,
                'porcentaje': round(porcentaje_curso, 1),
                'total': len(asistencias_curso)
            })
    
    # Cursos con baja asistencia (menos del 70%)
    cursos_baja_asistencia = [e for e in estadisticas_por_curso if e['porcentaje'] < 70]
    
    # Datos para gráfico de asistencia diaria (últimos 7 días)
    dias_semana = []
    presentes_diarios = []
    ausentes_diarios = []
    for i in range(7):
        fecha_dia = hoy - timedelta(days=6-i)
        dias_semana.append(fecha_dia.strftime('%d/%m'))
        asistencias_dia = Asistencia.query.filter_by(fecha=fecha_dia).all()
        presentes_dia = sum(1 for a in asistencias_dia if a.presente)
        ausentes_dia = len(asistencias_dia) - presentes_dia
        presentes_diarios.append(presentes_dia)
        ausentes_diarios.append(ausentes_dia)
    
    # Últimos cursos creados
    cursos_recientes = Curso.query.order_by(Curso.fecha_creacion.desc()).limit(5).all()
    
    return render_template('admin_dashboard.html',
                         total_cursos=total_cursos,
                         total_alumnos=total_alumnos,
                         total_profesores=total_profesores,
                         asistencias_hoy=asistencias_hoy,
                         presentes_hoy=presentes_hoy,
                         ausentes_hoy=ausentes_hoy,
                         porcentaje_asistencia=round(porcentaje_asistencia, 1),
                         estadisticas_por_curso=estadisticas_por_curso,
                         cursos_baja_asistencia=cursos_baja_asistencia,
                         dias_semana=dias_semana,
                         presentes_diarios=presentes_diarios,
                         ausentes_diarios=ausentes_diarios,
                         cursos_recientes=cursos_recientes)


@routes.route('/admin/cursos', methods=['GET', 'POST'])
@admin_required
def gestion_cursos():
    """Gestión de cursos"""
    form = CursoForm()
    
    # Cargar lista de profesores para el select
    profesores = Usuario.query.filter_by(rol='profesor', activo=True).all()
    form.profesor_id.choices = [(p.id, f'{p.nombre} {p.apellido}') for p in profesores]
    
    if form.validate_on_submit():
        # Verificar si el código ya existe
        curso_existente = Curso.query.filter_by(codigo=form.codigo.data).first()
        if curso_existente:
            flash('El código de curso ya existe.', 'danger')
        else:
            nuevo_curso = Curso(
                nombre=form.nombre.data,
                codigo=form.codigo.data,
                descripcion=form.descripcion.data,
                profesor_id=form.profesor_id.data
            )
            db.session.add(nuevo_curso)
            db.session.commit()
            flash('Curso creado correctamente.', 'success')
            return redirect(url_for('routes.gestion_cursos'))
    
    cursos = Curso.query.order_by(Curso.fecha_creacion.desc()).all()
    return render_template('gestion_cursos.html', form=form, cursos=cursos)


@routes.route('/admin/cursos/editar/<int:curso_id>', methods=['GET', 'POST'])
@admin_required
def editar_curso(curso_id):
    """Editar curso"""
    curso = Curso.query.get_or_404(curso_id)
    form = CursoForm(obj=curso)
    
    # Cargar lista de profesores
    profesores = Usuario.query.filter_by(rol='profesor', activo=True).all()
    form.profesor_id.choices = [(p.id, f'{p.nombre} {p.apellido}') for p in profesores]
    
    if form.validate_on_submit():
        # Verificar código único (excepto el actual)
        curso_existente = Curso.query.filter_by(codigo=form.codigo.data).first()
        if curso_existente and curso_existente.id != curso_id:
            flash('El código de curso ya existe.', 'danger')
        else:
            curso.nombre = form.nombre.data
            curso.codigo = form.codigo.data
            curso.descripcion = form.descripcion.data
            curso.profesor_id = form.profesor_id.data
            db.session.commit()
            flash('Curso actualizado correctamente.', 'success')
            return redirect(url_for('routes.gestion_cursos'))
    
    return render_template('editar_curso.html', form=form, curso=curso)


@routes.route('/admin/cursos/eliminar/<int:curso_id>', methods=['POST'])
@admin_required
def eliminar_curso(curso_id):
    """Eliminar curso (soft delete)"""
    curso = Curso.query.get_or_404(curso_id)
    curso.activo = False
    db.session.commit()
    flash('Curso desactivado correctamente.', 'success')
    return redirect(url_for('routes.gestion_cursos'))


@routes.route('/admin/alumnos', methods=['GET', 'POST'])
@admin_required
def gestion_alumnos():
    """Gestión de alumnos"""
    form = AlumnoForm()
    
    if form.validate_on_submit():
        nuevo_alumno = Alumno(
            dni=form.dni.data,
            nombre=form.nombre.data,
            apellido=form.apellido.data,
            email=form.email.data,
            telefono=form.telefono.data
        )
        db.session.add(nuevo_alumno)
        db.session.commit()
        flash('Alumno creado correctamente.', 'success')
        return redirect(url_for('routes.gestion_alumnos'))
    
    alumnos = Alumno.query.order_by(Alumno.apellido, Alumno.nombre).all()
    return render_template('gestion_alumnos.html', form=form, alumnos=alumnos)


@routes.route('/admin/alumnos/editar/<int:alumno_id>', methods=['GET', 'POST'])
@admin_required
def editar_alumno(alumno_id):
    """Editar alumno"""
    alumno = Alumno.query.get_or_404(alumno_id)
    form = AlumnoForm(obj=alumno)
    
    if form.validate_on_submit():
        # Verificar DNI único (excepto el actual)
        alumno_existente = Alumno.query.filter_by(dni=form.dni.data).first()
        if alumno_existente and alumno_existente.id != alumno_id:
            flash('El DNI ya está registrado.', 'danger')
        else:
            alumno.dni = form.dni.data
            alumno.nombre = form.nombre.data
            alumno.apellido = form.apellido.data
            alumno.email = form.email.data
            alumno.telefono = form.telefono.data
            db.session.commit()
            flash('Alumno actualizado correctamente.', 'success')
            return redirect(url_for('routes.gestion_alumnos'))
    
    return render_template('editar_alumno.html', form=form, alumno=alumno)


@routes.route('/admin/alumnos/eliminar/<int:alumno_id>', methods=['POST'])
@admin_required
def eliminar_alumno(alumno_id):
    """Eliminar alumno (soft delete)"""
    alumno = Alumno.query.get_or_404(alumno_id)
    alumno.activo = False
    db.session.commit()
    flash('Alumno desactivado correctamente.', 'success')
    return redirect(url_for('routes.gestion_alumnos'))


@routes.route('/admin/usuarios', methods=['GET', 'POST'])
@admin_required
def gestion_usuarios():
    """Gestión de usuarios"""
    form = UsuarioForm()
    
    if form.validate_on_submit():
        nuevo_usuario = Usuario(
            username=form.username.data,
            email=form.email.data if form.email.data else None,  # Email opcional
            nombre=form.nombre.data,
            apellido=form.apellido.data,
            rol=form.rol.data
        )
        if form.password.data:
            nuevo_usuario.set_password(form.password.data)
        else:
            # Contraseña por defecto
            nuevo_usuario.set_password('password123')
        
        db.session.add(nuevo_usuario)
        db.session.commit()
        flash('Usuario creado correctamente.', 'success')
        return redirect(url_for('routes.gestion_usuarios'))
    
    usuarios = Usuario.query.order_by(Usuario.rol, Usuario.apellido).all()
    return render_template('gestion_usuarios.html', form=form, usuarios=usuarios)


@routes.route('/admin/asignar_alumno_curso', methods=['GET', 'POST'])
@admin_required
def asignar_alumno_curso():
    """Asignar alumno a curso"""
    form = AsignarAlumnoCursoForm()
    
    # Cargar opciones
    alumnos = Alumno.query.filter_by(activo=True).order_by(Alumno.apellido, Alumno.nombre).all()
    cursos = Curso.query.filter_by(activo=True).order_by(Curso.nombre).all()
    
    form.alumno_id.choices = [(a.id, f'{a.apellido}, {a.nombre} (DNI: {a.dni})') for a in alumnos]
    form.curso_id.choices = [(c.id, f'{c.codigo} - {c.nombre}') for c in cursos]
    
    if form.validate_on_submit():
        # Verificar si ya está asignado
        asignacion_existente = AlumnoCurso.query.filter_by(
            alumno_id=form.alumno_id.data,
            curso_id=form.curso_id.data
        ).first()
        
        if asignacion_existente:
            flash('El alumno ya está asignado a este curso.', 'warning')
        else:
            nueva_asignacion = AlumnoCurso(
                alumno_id=form.alumno_id.data,
                curso_id=form.curso_id.data
            )
            db.session.add(nueva_asignacion)
            db.session.commit()
            flash('Alumno asignado al curso correctamente.', 'success')
            return redirect(url_for('routes.asignar_alumno_curso'))
    
    return render_template('asignar_alumno_curso.html', form=form)


@routes.route('/admin/reportes')
@admin_required
def reportes():
    """Página de reportes"""
    return render_template('reportes.html')


@routes.route('/admin/asistencias-mensuales', methods=['GET', 'POST'])
@admin_required
def asistencias_mensuales():
    """Calcular y mostrar asistencias mensuales por alumno"""
    from datetime import datetime
    
    # Obtener mes y año de la solicitud
    mes = request.args.get('mes', datetime.now().month, type=int)
    año = request.args.get('año', datetime.now().year, type=int)
    
    # Validar mes y año
    if mes < 1 or mes > 12:
        mes = datetime.now().month
    if año < 2000 or año > 2100:
        año = datetime.now().year
    
    # Calcular fecha de inicio y fin del mes
    fecha_inicio = date(año, mes, 1)
    if mes == 12:
        fecha_fin = date(año + 1, 1, 1)
    else:
        fecha_fin = date(año, mes + 1, 1)
    
    # Obtener todos los cursos activos
    cursos = Curso.query.filter_by(activo=True).all()
    curso_id = request.args.get('curso_id', type=int)
    
    # Si se selecciona un curso específico, filtrar
    if curso_id:
        cursos_filtrados = [c for c in cursos if c.id == curso_id]
    else:
        cursos_filtrados = cursos
    
    # Calcular estadísticas por alumno y curso
    estadisticas = []
    
    for curso in cursos_filtrados:
        # Obtener alumnos del curso
        alumnos_curso = AlumnoCurso.query.filter_by(curso_id=curso.id).join(Alumno).filter(Alumno.activo == True).all()
        
        for ac in alumnos_curso:
            alumno = ac.alumno
            
            # Obtener todas las asistencias del mes para este alumno en este curso
            asistencias_mes = Asistencia.query.filter(
                Asistencia.curso_id == curso.id,
                Asistencia.alumno_id == alumno.id,
                Asistencia.fecha >= fecha_inicio,
                Asistencia.fecha < fecha_fin
            ).all()
            
            # Calcular estadísticas
            total_registros = len(asistencias_mes)
            presentes = sum(1 for a in asistencias_mes if a.presente)
            ausentes = total_registros - presentes
            
            # Calcular porcentaje
            porcentaje = (presentes / total_registros * 100) if total_registros > 0 else 0
            
            estadisticas.append({
                'curso': curso,
                'alumno': alumno,
                'total_registros': total_registros,
                'presentes': presentes,
                'ausentes': ausentes,
                'porcentaje': round(porcentaje, 2)
            })
    
    # Ordenar por curso y luego por apellido del alumno
    estadisticas.sort(key=lambda x: (x['curso'].nombre, x['alumno'].apellido))
    
    # Calcular fecha fin para mostrar (último día del mes)
    from datetime import timedelta
    fecha_fin_mostrar = (fecha_fin - timedelta(days=1)).strftime('%d/%m/%Y')
    
    return render_template('asistencias_mensuales.html',
                         estadisticas=estadisticas,
                         mes=mes,
                         año=año,
                         cursos=cursos,
                         curso_seleccionado=curso_id,
                         fecha_inicio=fecha_inicio,
                         fecha_fin=fecha_fin,
                         fecha_fin_mostrar=fecha_fin_mostrar)


@routes.route('/profesor/asistencias-mensuales', methods=['GET', 'POST'])
@profesor_required
def profesor_asistencias_mensuales():
    """Calcular y mostrar asistencias mensuales para profesores"""
    from datetime import datetime
    
    # Obtener mes y año de la solicitud
    mes = request.args.get('mes', datetime.now().month, type=int)
    año = request.args.get('año', datetime.now().year, type=int)
    
    # Validar mes y año
    if mes < 1 or mes > 12:
        mes = datetime.now().month
    if año < 2000 or año > 2100:
        año = datetime.now().year
    
    # Calcular fecha de inicio y fin del mes
    fecha_inicio = date(año, mes, 1)
    if mes == 12:
        fecha_fin = date(año + 1, 1, 1)
    else:
        fecha_fin = date(año, mes + 1, 1)
    
    # Obtener solo los cursos del profesor actual
    cursos = Curso.query.filter_by(profesor_id=current_user.id, activo=True).all()
    curso_id = request.args.get('curso_id', type=int)
    
    # Si se selecciona un curso específico, filtrar
    if curso_id:
        cursos_filtrados = [c for c in cursos if c.id == curso_id]
    else:
        cursos_filtrados = cursos
    
    # Calcular estadísticas por alumno y curso
    estadisticas = []
    
    for curso in cursos_filtrados:
        # Obtener alumnos del curso
        alumnos_curso = AlumnoCurso.query.filter_by(curso_id=curso.id).join(Alumno).filter(Alumno.activo == True).all()
        
        for ac in alumnos_curso:
            alumno = ac.alumno
            
            # Obtener todas las asistencias del mes para este alumno en este curso
            asistencias_mes = Asistencia.query.filter(
                Asistencia.curso_id == curso.id,
                Asistencia.alumno_id == alumno.id,
                Asistencia.fecha >= fecha_inicio,
                Asistencia.fecha < fecha_fin
            ).all()
            
            # Calcular estadísticas
            total_registros = len(asistencias_mes)
            presentes = sum(1 for a in asistencias_mes if a.presente)
            ausentes = total_registros - presentes
            
            # Calcular porcentaje
            porcentaje = (presentes / total_registros * 100) if total_registros > 0 else 0
            
            estadisticas.append({
                'curso': curso,
                'alumno': alumno,
                'total_registros': total_registros,
                'presentes': presentes,
                'ausentes': ausentes,
                'porcentaje': round(porcentaje, 2)
            })
    
    # Ordenar por curso y luego por apellido del alumno
    estadisticas.sort(key=lambda x: (x['curso'].nombre, x['alumno'].apellido))
    
    # Calcular fecha fin para mostrar (último día del mes)
    from datetime import timedelta
    fecha_fin_mostrar = (fecha_fin - timedelta(days=1)).strftime('%d/%m/%Y')
    
    return render_template('asistencias_mensuales.html',
                         estadisticas=estadisticas,
                         mes=mes,
                         año=año,
                         cursos=cursos,
                         curso_seleccionado=curso_id,
                         fecha_inicio=fecha_inicio,
                         fecha_fin=fecha_fin,
                         fecha_fin_mostrar=fecha_fin_mostrar)


@routes.route('/admin/tareas')
@admin_required
def gestion_tareas():
    """Página de gestión de tareas (diseño UI, sin lógica de base de datos por ahora)"""
    return render_template('gestion_tareas.html')


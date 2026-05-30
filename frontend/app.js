let token = localStorage.getItem('magicia_token') || '';
let currentUser = null;
let courses = [];
let currentCourseId = '';
let currentPreview = null;
let activeTab = 'overview';
let activeStep = 'dashboard';

const qs = (id) => document.getElementById(id);

function authHeaders(extra = {}) {
  return token ? { ...extra, Authorization: `Bearer ${token}` } : extra;
}

async function api(path, options = {}) {
  const res = await fetch(path, options);
  if (!res.ok) {
    let detail = '';
    try { detail = (await res.json()).detail || ''; } catch {}
    throw new Error(detail || `HTTP ${res.status}`);
  }
  return res.json();
}

function toast(message) {
  const el = qs('toast');
  el.textContent = message;
  el.hidden = false;
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => { el.hidden = true; }, 4600);
}

function setLoading(show, text = '') {
  qs('loading').hidden = !show;
  if (text) qs('loading-text').textContent = text;
}

function scrollToSection(id) {
  const el = qs(id);
  if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function goToLogin() { scrollToSection('login'); }

function showTeacherApp(show) {
  qs('teacher-app').hidden = !show;
  qs('login-open').textContent = show ? 'Ir al estudio' : 'Entrar al estudio';
}

function showStep(name) {
  activeStep = name;
  ['dashboard','course','sources','style','generate','deliverables'].forEach(step => {
    const panel = qs(`step-${step}`);
    if (panel) panel.hidden = step !== name;
  });
  document.querySelectorAll('.step-link').forEach(btn => btn.classList.toggle('active', btn.dataset.step === name));
  scrollToSection('teacher-app');
}

async function demoLogin() {
  qs('email').value = 'profesor@edupilot.local';
  qs('password').value = 'Profe12345!';
  await login();
}

async function login() {
  try {
    const payload = { email: qs('email').value.trim(), password: qs('password').value };
    const data = await api('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    token = data.access_token;
    currentUser = data.user;
    localStorage.setItem('magicia_token', token);
    await loadMe();
    await loadCourses();
    showStep('dashboard');
    toast(`Bienvenido, ${currentUser.name}.`);
  } catch (e) {
    toast('No se pudo iniciar sesión. Revise usuario y contraseña.');
  }
}

function logout() {
  token = '';
  currentUser = null;
  currentCourseId = '';
  localStorage.removeItem('magicia_token');
  showTeacherApp(false);
  toast('Sesión cerrada.');
}

async function loadMe() {
  if (!token) { showTeacherApp(false); return; }
  try {
    currentUser = await api('/api/auth/me', { headers: authHeaders() });
    qs('user-name').textContent = currentUser.name;
    qs('user-role').textContent = `${currentUser.email} · ${roleLabel(currentUser.role)}`;
    showTeacherApp(true);
  } catch {
    logout();
  }
}

function roleLabel(role) {
  const labels = { admin: 'administrador', coordinator: 'coordinador', teacher: 'profesor', reviewer: 'revisor', viewer: 'visor' };
  return labels[role] || role;
}

async function loadCourses() {
  if (!token) return;
  courses = await api('/api/courses', { headers: authHeaders() });
  if (!currentCourseId && courses.length) currentCourseId = courses[0].id;
  renderCourseList();
}

function renderCourseList() {
  const box = qs('course-list');
  if (!box) return;
  if (!courses.length) {
    box.innerHTML = `<article class="empty-state"><h3>Todavía no hay cursos</h3><p>Cree su primer paquete docente desde el asistente. El sistema guardará los cursos generados para revisión posterior.</p><button class="primary" onclick="showStep('course')">Crear primer curso</button></article>`;
    return;
  }
  box.innerHTML = courses.slice(0, 10).map(c => `
    <article class="course-card ${c.id === currentCourseId ? 'selected' : ''}">
      <div><span class="badge green">${escapeHtml(c.status || 'draft')}</span><h3>${escapeHtml(c.title)}</h3><p>${escapeHtml(c.institution || '')} · ${escapeHtml(c.weeks || '')} semanas</p></div>
      <button class="soft" onclick="selectCourse('${escapeHtml(c.id)}')">Abrir entrega</button>
    </article>`).join('');
}

async function selectCourse(courseId) {
  currentCourseId = courseId;
  await refreshPreview(false);
  renderCourseList();
  showStep('deliverables');
}

function renderSelectedFiles() {
  const input = qs('source-files');
  const files = Array.from(input.files || []);
  const box = qs('selected-files');
  if (!files.length) {
    box.textContent = 'Todavía no hay archivos seleccionados.';
    return;
  }
  box.innerHTML = files.map(f => `<div class="file-pill"><span>${escapeHtml(f.name)}</span><b>${formatBytes(f.size)}</b></div>`).join('');
}

function selectedTeachingStyle() {
  const item = document.querySelector('input[name="teaching-style"]:checked');
  return item ? item.value : 'aplicado';
}

function buildCoursePayload() {
  const syllabus = qs('syllabus').value.trim();
  const style = selectedTeachingStyle();
  const purpose = qs('course-purpose').value.trim();
  const audience = qs('audience').value.trim();
  const hours = qs('hours-week').value;
  const assessmentStyle = qs('assessment-style').value;
  const sourceNotes = qs('source-notes').value.trim();
  const depth = qs('deliverable-depth').value;
  const enrichedSyllabus = [
    'PROPÓSITO DEL CURSO:', purpose,
    '', 'PERFIL DE ESTUDIANTES:', audience,
    '', 'HORAS POR SEMANA:', `${hours} horas`,
    '', 'ESTILO DE EVALUACIÓN DESEADO:', assessmentStyle,
    '', 'NIVEL DE ENTREGA:', depth,
    '', 'PREFERENCIA DIDÁCTICA:', style,
    '', 'INSTRUCCIONES ESPECIALES:', sourceNotes,
    '', 'SÍLABO / TEMAS / OBJETIVOS:', syllabus,
  ].join('\n');
  return {
    title: qs('title').value.trim(),
    institution: qs('institution').value.trim(),
    teacher_name: qs('teacher').value.trim(),
    weeks: Number(qs('weeks').value),
    visibility: 'private',
    level: qs('level').value,
    syllabus: enrichedSyllabus
  };
}

async function uploadSources(courseId) {
  const files = Array.from(qs('source-files').files || []);
  if (!files.length) return { sources: [] };
  const form = new FormData();
  files.forEach(file => form.append('files', file));
  return api(`/api/courses/${courseId}/sources`, {
    method: 'POST',
    headers: authHeaders(),
    body: form
  });
}

async function createAndGenerate() {
  try {
    const payload = buildCoursePayload();
    if (!payload.title || payload.title.length < 3) { toast('Falta el nombre del curso.'); return; }
    if (!payload.syllabus || payload.syllabus.length < 60) { toast('Agregue más contexto: temas, propósito o material base.'); return; }
    setLoading(true, 'Creando espacio privado del curso...');
    const course = await api('/api/courses', {
      method: 'POST',
      headers: authHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(payload)
    });
    currentCourseId = course.id;

    setLoading(true, 'Extrayendo texto de sílabos, libros y archivos cargados...');
    const uploaded = await uploadSources(currentCourseId);
    const failed = (uploaded.sources || []).filter(s => ['failed','unsupported','empty'].includes(s.status));
    if (failed.length) toast(`${failed.length} archivo(s) no aportaron texto útil. MagicIA seguirá con el contexto disponible.`);

    setLoading(true, 'Ejecutando agentes: planificación, materiales, evaluación, comunicaciones y calidad...');
    await api('/api/agents/run-course-federation', {
      method: 'POST',
      headers: authHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ course_id: currentCourseId, connector: 'no_lms', create_publish_approvals: false })
    });

    setLoading(true, 'Preparando vista docente y documentos descargables...');
    await loadCourses();
    await refreshPreview(false);
    setLoading(false);
    showStep('deliverables');
    toast('Paquete docente listo. Revise y descargue la entrega.');
  } catch (e) {
    setLoading(false);
    toast(`No se pudo generar el paquete: ${e.message}`);
  }
}

async function refreshPreview(showToast = true) {
  if (!currentCourseId) { toast('Primero genere o seleccione un curso.'); return; }
  try {
    currentPreview = await api(`/api/control/teacher-preview/${currentCourseId}`, { headers: authHeaders() });
    renderPreview(currentPreview);
    if (showToast) toast('Entrega actualizada.');
  } catch (e) {
    toast('Todavía no hay paquete generado para este curso.');
  }
}

function resetStudio() {
  currentCourseId = '';
  currentPreview = null;
  qs('source-files').value = '';
  renderSelectedFiles();
  qs('result-summary').className = 'summary-panel empty';
  qs('result-summary').textContent = 'Genere un paquete para ver resultados.';
  ['overview','plan','lessons','assignments','announcements','quality'].forEach(tab => qs(`tab-${tab}`).innerHTML = '');
  showStep('course');
}

function renderPreview(data) {
  const s = data.summary || {};
  const course = data.course || {};
  const score = Number(s.score || 0);
  qs('result-summary').className = 'summary-panel';
  qs('result-summary').innerHTML = `
    <div class="summary-grid">
      <div class="summary-item"><span>Duración</span><b>${escapeHtml(course.weeks || 0)}</b><small>semanas</small></div>
      <div class="summary-item"><span>Guías</span><b>${escapeHtml(s.lesson_packs || 0)}</b><small>listas</small></div>
      <div class="summary-item"><span>Tareas</span><b>${escapeHtml(s.assignments || 0)}</b><small>con rúbrica</small></div>
      <div class="summary-item"><span>Calidad</span><b>${escapeHtml(score)}</b><small>sobre 100</small></div>
      <div class="summary-item"><span>Ahorro</span><b>${escapeHtml(s.estimated_hours_saved || 0)}h</b><small>estimado</small></div>
    </div>`;
  renderOverview(course, data);
  renderPlan(data.planning || []);
  renderLessons(data.lesson_packs || []);
  renderAssignments(data.assignments || []);
  renderAnnouncements(data.announcements || []);
  renderQuality(data.quality || {});
  switchTab(activeTab || 'overview');
}

function renderOverview(course, data) {
  const sources = data.sources || [];
  const sourceHtml = sources.length
    ? sources.map(src => `<span class="badge ${src.status === 'extracted' ? 'green' : 'gold'}">${escapeHtml(src.filename)} · ${escapeHtml(src.chars)} caracteres</span>`).join('')
    : '<span class="badge gold">Sin archivos externos · generado desde contexto escrito</span>';
  qs('tab-overview').innerHTML = `
    <article class="document-cover">
      <p class="eyebrow">Entrega docente premium</p>
      <h2>${escapeHtml(course.title || 'Curso')}</h2>
      <p>${escapeHtml(course.institution || '')} · ${escapeHtml(course.teacher_name || '')} · ${escapeHtml(course.weeks || '')} semanas</p>
      <div><span class="badge green">Calidad ${escapeHtml(data.summary?.score || 0)}/100</span><span class="badge">Uso inmediato sin LMS</span><span class="badge gold">ZIP + DOCX + HTML + CSV</span></div>
    </article>
    <div class="cards-grid">
      <div class="document-card"><h3>Lo que recibe el profesor</h3><ul><li>Plan maestro semanal.</li><li>Guías de clase con guion y evidencia.</li><li>Tareas con instrucciones y rúbrica.</li><li>Avisos listos para copiar.</li><li>Documentos DOCX editables.</li></ul></div>
      <div class="document-card"><h3>Fuentes usadas</h3><p class="muted">Material cargado para orientar la entrega.</p><div>${sourceHtml}</div></div>
      <div class="document-card"><h3>Uso recomendado</h3><p>Revise, ajuste fechas, adapte ejemplos locales y use los documentos como base premium. Las notas oficiales quedan protegidas por aprobación humana.</p></div>
    </div>`;
}

function renderPlan(plan) {
  if (!plan.length) { qs('tab-plan').innerHTML = '<div class="document-card"><p class="muted">Sin planificación generada.</p></div>'; return; }
  qs('tab-plan').innerHTML = `<div class="document-card"><h3>Plan maestro semanal</h3><div class="table-wrap"><table><thead><tr><th>Semana</th><th>Tema</th><th>Resultado</th><th>Pregunta esencial</th></tr></thead><tbody>${plan.map(r => `<tr><td>${escapeHtml(r.week)}</td><td><b>${escapeHtml(r.topic)}</b></td><td>${escapeHtml(r.learning_outcome)}</td><td>${escapeHtml(r.essential_question)}</td></tr>`).join('')}</tbody></table></div></div>`;
}

function renderLessons(packs) {
  if (!packs.length) { qs('tab-lessons').innerHTML = '<div class="document-card"><p class="muted">Sin guías todavía.</p></div>'; return; }
  qs('tab-lessons').innerHTML = `<div class="card-list">${packs.map(pack => lessonCard(pack)).join('')}</div>`;
}

function lessonCard(pack) {
  const guide = pack.teacher_guide || {};
  const handout = pack.student_handout || {};
  const script = guide.class_script || [];
  const quiz = pack.quiz || [];
  return `<article class="document-card lesson-card">
    <p class="eyebrow">Semana ${escapeHtml(pack.week)}</p>
    <h3>${escapeHtml(pack.topic)}</h3>
    <p>${escapeHtml(guide.purpose || '')}</p>
    <div class="copy-box"><b>Apertura sugerida</b><p>${escapeHtml(guide.opening_hook || '')}</p></div>
    <h4>Guion de clase</h4>
    <div class="table-wrap"><table><thead><tr><th>Min</th><th>Fase</th><th>Docente</th><th>Estudiante</th></tr></thead><tbody>${script.map(i => `<tr><td>${escapeHtml(i.minute || '')}</td><td>${escapeHtml(i.phase || '')}</td><td>${escapeHtml(i.teacher_action || '')}</td><td>${escapeHtml(i.student_action || '')}</td></tr>`).join('')}</tbody></table></div>
    <h4>Guía del estudiante</h4><p class="muted">${escapeHtml(handout.why_it_matters || '')}</p>
    <h4>Mini evaluación</h4><ul>${quiz.map(q => `<li><b>${escapeHtml(q.type)}:</b> ${escapeHtml(q.question)}</li>`).join('')}</ul>
  </article>`;
}

function renderAssignments(assignments) {
  if (!assignments.length) { qs('tab-assignments').innerHTML = '<div class="document-card"><p class="muted">Sin tareas generadas.</p></div>'; return; }
  qs('tab-assignments').innerHTML = `<div class="card-list">${assignments.map(assignmentCard).join('')}</div>`;
}

function assignmentCard(a) {
  const rubric = a.rubric || [];
  return `<article class="document-card">
    <h3>${escapeHtml(a.title)}</h3>
    <p>${escapeHtml(a.description)}</p>
    <span class="badge">Semana ${escapeHtml(a.due_week)}</span><span class="badge gold">${escapeHtml(a.points_possible)} pts</span><span class="badge">${escapeHtml(a.estimated_student_time_minutes)} min</span>
    <h4>Instrucciones al estudiante</h4><ul>${(a.student_instructions || []).map(i => `<li>${escapeHtml(i)}</li>`).join('')}</ul>
    <h4>Rúbrica</h4><div class="table-wrap"><table><thead><tr><th>Criterio</th><th>Puntos</th><th>Evidencia esperada</th></tr></thead><tbody>${rubric.map(r => `<tr><td>${escapeHtml(r.criterion)}</td><td>${escapeHtml(r.points)}</td><td>${escapeHtml(r.evidence_expected)}</td></tr>`).join('')}</tbody></table></div>
    <div class="copy-box"><b>Feedback base</b><p>${escapeHtml(a.feedback_template || '')}</p></div>
  </article>`;
}

function renderAnnouncements(items) {
  if (!items.length) { qs('tab-announcements').innerHTML = '<div class="document-card"><p class="muted">Sin avisos generados.</p></div>'; return; }
  qs('tab-announcements').innerHTML = `<div class="card-list">${items.map(a => `<article class="document-card"><h3>${escapeHtml(a.title || 'Aviso')}</h3><div class="copy-box">${escapeHtml(a.body || a.message || '')}</div></article>`).join('')}</div>`;
}

function renderQuality(q) {
  const gates = q.gates || [];
  qs('tab-quality').innerHTML = `<div class="document-card"><h3>Reporte de calidad</h3><p><span class="badge ${q.score >= 90 ? 'green' : 'gold'}">Score ${escapeHtml(q.score || 0)}/100</span><span class="badge">${escapeHtml(q.readiness || 'sin estado')}</span></p><div class="table-wrap"><table><thead><tr><th>Criterio</th><th>Estado</th><th>Detalle</th></tr></thead><tbody>${gates.map(g => `<tr><td>${escapeHtml(g.name)}</td><td>${g.passed ? '<span class="badge green">OK</span>' : '<span class="badge gold">Pendiente</span>'}</td><td>${escapeHtml(g.detail)}</td></tr>`).join('')}</tbody></table></div></div>`;
}

function switchTab(name) {
  activeTab = name;
  document.querySelectorAll('.tab').forEach(btn => btn.classList.toggle('active', btn.dataset.tab === name));
  ['overview','plan','lessons','assignments','announcements','quality'].forEach(tab => {
    const panel = qs(`tab-${tab}`);
    if (panel) panel.hidden = tab !== name;
  });
}

async function downloadTeacherPack() {
  if (!currentCourseId) { toast('Primero genere un paquete docente.'); return; }
  try {
    toast('Preparando ZIP docente...');
    const res = await fetch(`/api/control/export-course/${currentCourseId}/download`, { headers: authHeaders() });
    if (!res.ok) throw new Error('No se pudo exportar');
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'magicia_paquete_docente.zip';
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    toast('ZIP docente descargado.');
  } catch (e) {
    toast('No se pudo descargar el paquete. Genérelo nuevamente.');
  }
}

function escapeHtml(value) {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function formatBytes(bytes) {
  if (!bytes) return '0 B';
  const units = ['B','KB','MB','GB'];
  let n = bytes; let i = 0;
  while (n >= 1024 && i < units.length - 1) { n /= 1024; i += 1; }
  return `${n.toFixed(i ? 1 : 0)} ${units[i]}`;
}

document.querySelectorAll('.preference').forEach(card => {
  card.addEventListener('click', () => {
    document.querySelectorAll('.preference').forEach(c => c.classList.remove('selected'));
    card.classList.add('selected');
  });
});

(async function init() {
  renderSelectedFiles();
  if (token) {
    await loadMe();
    await loadCourses();
    showStep('dashboard');
    if (currentCourseId) { try { await refreshPreview(false); } catch {} }
  }
})();

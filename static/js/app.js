(function(){
	const API = {
		register: '/api/users/register/',
		token: '/api/users/token/',
		tasks: '/api/tasks/',
		categories: '/api/categories/',
		exportCsv: '/api/tasks/export_csv/',
		exportPdf: '/api/tasks/export_pdf/',
	};

	const i18n = {
		en: {
			filters: 'Filters', status: 'Status', all:'All', active:'Active', completed:'Completed',
			category:'Category', order:'Order', newest:'Newest', oldest:'Oldest', priorityAsc:'Priority ↑', priorityDesc:'Priority ↓',
			tasks:'Tasks', addTask:'Add Task', categories:'Categories', add:'Add', task:'Task', priority:'Priority', low:'Low', medium:'Medium', high:'High', cancel:'Cancel', save:'Save',
			login:'Login', register:'Register', logout:'Logout', resetPassword:'Reset Password', sendReset:'Send Reset Link',
			noAccount:"Don't have an account?", haveAccount:'Already have an account?', password:'Password', firstName:'First Name', lastName:'Last Name'
		},
		ru: {
			filters: 'Фильтры', status: 'Статус', all:'Все', active:'Активные', completed:'Выполненные',
			category:'Категория', order:'Сортировка', newest:'Сначала новые', oldest:'Сначала старые', priorityAsc:'Приоритет ↑', priorityDesc:'Приоритет ↓',
			tasks:'Задачи', addTask:'Новая задача', categories:'Категории', add:'Добавить', task:'Задача', priority:'Приоритет', low:'Низкий', medium:'Средний', high:'Высокий', cancel:'Отмена', save:'Сохранить',
			login:'Вход', register:'Регистрация', logout:'Выход', resetPassword:'Сброс пароля', sendReset:'Отправить ссылку',
			noAccount:'Нет аккаунта?', haveAccount:'Уже есть аккаунт?', password:'Пароль', firstName:'Имя', lastName:'Фамилия'
		}
	};

	let state = {
		lang: localStorage.getItem('lang') || 'ru',
		access: localStorage.getItem('access') || '',
		refresh: localStorage.getItem('refresh') || '',
		filters: { status:'', category:'', ordering:'-created_at' },
		categories: [],
		tasks: [],
		editId: null
	};

	function t(key){ return (i18n[state.lang]||i18n.en)[key]||key; }
	function applyI18n(){
		document.querySelectorAll('[data-i18n]').forEach(el=>{ el.textContent = t(el.getAttribute('data-i18n')); });
		document.getElementById('task-title').placeholder = t('task');
		document.getElementById('task-desc').placeholder = 'Description';
	}

	function authHeaders(){ return state.access ? { 'Authorization': 'Bearer '+state.access } : {}; }

	async function apiGet(url, params={}){
		const qp = new URLSearchParams(params).toString();
		const res = await fetch(qp?url+'?'+qp:url, { headers: { 'Accept':'application/json', ...authHeaders() }});
		if(res.status===401){ logout(); throw new Error('Unauth'); }
		return res.json();
	}
	async function apiSend(url, method, body){
		const res = await fetch(url, { method, headers: { 'Content-Type':'application/json', ...authHeaders() }, body: JSON.stringify(body||{}) });
		if(res.status===401){ logout(); throw new Error('Unauth'); }
		return res.json().catch(()=>({}));
	}

	function setLang(lang){ state.lang = lang; localStorage.setItem('lang', lang); document.getElementById('lang-select').value = lang; applyI18n(); }
	function show(el){ el.classList.remove('hidden'); }
	function hide(el){ el.classList.add('hidden'); }
	function openModal(title, task={}){
		show(document.getElementById('modal'));
		document.getElementById('modal-title').textContent = title;
		document.getElementById('task-title').value = task.title||'';
		document.getElementById('task-desc').value = task.description||'';
		document.getElementById('task-priority').value = String(task.priority||2);
		buildCategoriesOptions('task-category', task.category?.id || task.category || '');
	}
	function closeModal(){ hide(document.getElementById('modal')); state.editId=null; }

	function logout(){ state.access=''; state.refresh=''; localStorage.removeItem('access'); localStorage.removeItem('refresh'); renderAuth(); }
	function renderAuth(){ 
		const isAuthed=!!state.access; 
		(isAuthed?hide:show)(document.getElementById('login-btn')); 
		(isAuthed?show:hide)(document.getElementById('logout-btn')); 
		(isAuthed?show:hide)(document.getElementById('reset-btn')); 
	}

	async function ensureDemoLogin(){
		if(state.access) return;
		const email='demo@example.com', password='DemoPass123';
		try {
			await apiSend(API.register,'POST',{email,password});
		} catch(e) {
			// User might already exist
		}
		const tokens = await apiSend(API.token,'POST',{email,password});
		state.access=tokens.access; state.refresh=tokens.refresh;
		localStorage.setItem('access', state.access); localStorage.setItem('refresh', state.refresh);
		renderAuth();
	}

	async function login(email, password) {
		try {
			const tokens = await apiSend(API.token, 'POST', {email, password});
			state.access = tokens.access;
			state.refresh = tokens.refresh;
			localStorage.setItem('access', state.access);
			localStorage.setItem('refresh', state.refresh);
			renderAuth();
			closeAllModals();
			await loadCategories();
			await loadTasks();
			showMessage(t('loginSuccess') || 'Login successful', 'success');
		} catch (error) {
			showMessage(t('loginError') || 'Login failed', 'error');
		}
	}

	async function register(email, password, firstName = '', lastName = '') {
		try {
			await apiSend(API.register, 'POST', {email, password, first_name: firstName, last_name: lastName});
			await login(email, password);
			showMessage(t('registerSuccess') || 'Registration successful', 'success');
		} catch (error) {
			showMessage(t('registerError') || 'Registration failed', 'error');
		}
	}

	async function resetPassword(email) {
		try {
			await apiSend('/api/users/password/reset/', 'POST', {email});
			showMessage(t('resetSent') || 'Reset link sent to your email', 'success');
			closeAllModals();
		} catch (error) {
			showMessage(t('resetError') || 'Failed to send reset link', 'error');
		}
	}

	function showMessage(message, type) {
		// Remove existing messages
		document.querySelectorAll('.error, .success').forEach(el => el.remove());
		
		const messageEl = document.createElement('div');
		messageEl.className = type;
		messageEl.textContent = message;
		
		const container = document.querySelector('.container');
		container.insertBefore(messageEl, container.firstChild);
		
		setTimeout(() => messageEl.remove(), 5000);
	}

	function closeAllModals() {
		hide(document.getElementById('modal'));
		hide(document.getElementById('login-modal'));
		hide(document.getElementById('register-modal'));
		hide(document.getElementById('reset-modal'));
		state.editId = null;
	}

	function buildCategoriesOptions(selectId, selected){
		const sel = document.getElementById(selectId);
		sel.innerHTML = '<option value="">-</option>' + state.categories.map(c=>`<option value="${c.id}" ${String(selected)===String(c.id)?'selected':''}>${c.name}</option>`).join('');
	}

	function renderCategories(){
		buildCategoriesOptions('category-filter', state.filters.category);
		const ul = document.getElementById('categories-list');
		ul.innerHTML = state.categories.map(c=>
			`<li><span>${c.name}</span><div><button class="link" data-act="del-cat" data-id="${c.id}">Delete</button></div></li>`
		).join('');
	}

	function renderTasks(){
		const ul = document.getElementById('tasks-list');
		ul.innerHTML = state.tasks.map(tk=>{
			const classes = tk.is_completed ? 'completed' : '';
			return `<li class="${classes}">
				<div class="title grow"><input type="checkbox" data-act="toggle" data-id="${tk.id}" ${tk.is_completed?'checked':''}/> ${tk.title}
					<span class="tag">P${tk.priority}</span>
					${tk.category?`<span class="tag">${tk.category.name}</span>`:''}
				</div>
				<div>
					<button class="secondary" data-act="edit" data-id="${tk.id}">Edit</button>
					<button class="danger" data-act="del" data-id="${tk.id}">Delete</button>
				</div>
			</li>`;
		}).join('');
	}

	async function loadCategories(){ state.categories = await apiGet(API.categories); renderCategories(); }
	async function loadTasks(){
		const params = { ordering: state.filters.ordering };
		if(state.filters.status!=='') params.is_completed = state.filters.status;
		if(state.filters.category!=='') params.category = state.filters.category;
		state.tasks = await apiGet(API.tasks, params); renderTasks();
	}

	async function addCategory(){
		const name = document.getElementById('new-category-name').value.trim();
		if(!name) return;
		await apiSend(API.categories,'POST',{name});
		document.getElementById('new-category-name').value='';
		await loadCategories();
	}

	async function deleteCategory(id){ await fetch(API.categories+id+'/', { method:'DELETE', headers: authHeaders() }); await loadCategories(); await loadTasks(); }

	async function createTask(){
		const body = {
			title: document.getElementById('task-title').value.trim(),
			description: document.getElementById('task-desc').value.trim(),
			priority: parseInt(document.getElementById('task-priority').value,10),
			category_id: document.getElementById('task-category').value||null,
		};
		if(!body.title) return;
		await apiSend(API.tasks,'POST', body);
		closeModal(); await loadTasks();
	}
	async function updateTask(id){
		const body = {
			title: document.getElementById('task-title').value.trim(),
			description: document.getElementById('task-desc').value.trim(),
			priority: parseInt(document.getElementById('task-priority').value,10),
			category_id: document.getElementById('task-category').value||null,
		};
		await apiSend(API.tasks+id+'/', 'PUT', body);
		closeModal(); await loadTasks();
	}
	async function deleteTask(id){ await fetch(API.tasks+id+'/', { method:'DELETE', headers: authHeaders() }); await loadTasks(); }
	async function toggleTask(id){ await apiSend(API.tasks+id+'/toggle/','POST',{}); await loadTasks(); }

	function bind(){
		document.getElementById('lang-select').addEventListener('change', e=>{ setLang(e.target.value); });
		document.getElementById('status-filter').addEventListener('change', async e=>{ state.filters.status=e.target.value; await loadTasks(); });
		document.getElementById('category-filter').addEventListener('change', async e=>{ state.filters.category=e.target.value; await loadTasks(); });
		document.getElementById('order-filter').addEventListener('change', async e=>{ state.filters.ordering=e.target.value; await loadTasks(); });
		document.getElementById('export-csv').addEventListener('click', ()=>{ const url=API.exportCsv+(state.access?`?token=${state.access}`:''); window.open(url); });
		document.getElementById('export-pdf').addEventListener('click', ()=>{ const url=API.exportPdf+(state.access?`?token=${state.access}`:''); window.open(url); });
		document.getElementById('add-task').addEventListener('click', ()=>{ state.editId=null; openModal(t('task')); });
		document.getElementById('modal-cancel').addEventListener('click', ()=> closeModal());
		document.getElementById('modal-save').addEventListener('click', async ()=>{ state.editId? await updateTask(state.editId): await createTask(); });
		document.getElementById('add-category').addEventListener('click', addCategory);
		document.getElementById('tasks-list').addEventListener('click', async (e)=>{
			const btn = e.target.closest('button, input[type="checkbox"]'); if(!btn) return;
			const id = btn.getAttribute('data-id'); const act = btn.getAttribute('data-act');
			if(btn.type==='checkbox' && btn.getAttribute('data-act')==='toggle'){ await toggleTask(id); return; }
			if(act==='edit'){ const task = state.tasks.find(x=>String(x.id)===String(id)); state.editId=id; openModal('Edit', task); }
			if(act==='del'){ await deleteTask(id); }
		});
		document.getElementById('categories-list').addEventListener('click', async (e)=>{
			const btn=e.target.closest('button'); if(!btn) return;
			const id=btn.getAttribute('data-id'); const act=btn.getAttribute('data-act');
			if(act==='del-cat'){ await deleteCategory(id); }
		});
		
		// Auth buttons
		document.getElementById('login-btn').addEventListener('click', ()=>{ show(document.getElementById('login-modal')); });
		document.getElementById('logout-btn').addEventListener('click', logout);
		document.getElementById('reset-btn').addEventListener('click', ()=>{ show(document.getElementById('reset-modal')); });
		
		// Modal controls
		document.getElementById('login-modal-cancel').addEventListener('click', ()=>{ hide(document.getElementById('login-modal')); });
		document.getElementById('register-modal-cancel').addEventListener('click', ()=>{ hide(document.getElementById('register-modal')); });
		document.getElementById('reset-modal-cancel').addEventListener('click', ()=>{ hide(document.getElementById('reset-modal')); });
		
		// Auth form switches
		document.getElementById('show-register').addEventListener('click', ()=>{ 
			hide(document.getElementById('login-modal')); 
			show(document.getElementById('register-modal')); 
		});
		document.getElementById('show-login').addEventListener('click', ()=>{ 
			hide(document.getElementById('register-modal')); 
			show(document.getElementById('login-modal')); 
		});
		
		// Auth forms
		document.getElementById('login-form').addEventListener('submit', async (e)=>{
			e.preventDefault();
			const email = document.getElementById('login-email').value;
			const password = document.getElementById('login-password').value;
			await login(email, password);
		});
		
		document.getElementById('register-form').addEventListener('submit', async (e)=>{
			e.preventDefault();
			const email = document.getElementById('register-email').value;
			const password = document.getElementById('register-password').value;
			const firstName = document.getElementById('register-first-name').value;
			const lastName = document.getElementById('register-last-name').value;
			await register(email, password, firstName, lastName);
		});
		
		document.getElementById('reset-form').addEventListener('submit', async (e)=>{
			e.preventDefault();
			const email = document.getElementById('reset-email').value;
			await resetPassword(email);
		});
	}

	async function init(){
		setLang(state.lang);
		renderAuth();
		bind();
		if(state.access){
			await loadCategories();
			await loadTasks();
		}
	}

	init();
})();



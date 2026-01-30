function showView(viewId) {
    // Hide all views
    document.querySelectorAll('.view-section').forEach(el => el.style.display = 'none');
    // Show select view
    document.getElementById(viewId).style.display = 'block';

    // Update active nav
    document.querySelectorAll('.admin-nav-item').forEach(el => el.classList.remove('active'));
    // Simple mapping based on index or ID if possible, for now manual mapping in HTML onclick would be easier
    // But let's assume we pass the element or handle it generally

    // Load data if needed
    if (viewId === 'students-view') loadStudents();
    if (viewId === 'exams-view') loadExams();
}

// Navigation Handlers
document.querySelectorAll('.admin-nav-item').forEach(btn => {
    btn.addEventListener('click', (e) => {
        // Prevent default only if it's not a direct link like Logout
        const text = e.currentTarget.innerText.trim();
        if (text.includes('Log Out')) return;

        e.preventDefault();

        // Find View ID based on text
        let viewId = 'dashboard-view';
        if (text.includes('Students')) viewId = 'students-view';
        if (text.includes('Exams')) viewId = 'exams-view';
        if (text.includes('Analytics')) {
            viewId = 'analytics-view';
            loadAnalytics();
        }
        if (text.includes('Settings')) viewId = 'settings-view';
        if (text.includes('Dashboard')) viewId = 'dashboard-view';

        showView(viewId);

        // Set Active class
        document.querySelectorAll('.admin-nav-item').forEach(el => el.classList.remove('active'));
        e.currentTarget.classList.add('active');
    });
});

function loadStudents() {
    const container = document.getElementById('students-table-container');
    container.innerHTML = '<div style="color:white; padding:20px;">Loading student data...</div>';

    fetch('/admin/data/students')
        .then(res => res.json())
        .then(data => {
            if (data.length === 0) {
                container.innerHTML = '<div style="color:#94a3b8; padding:20px;">No students found.</div>';
                return;
            }

            let html = `
            <table class="premium-table" style="width:100%;">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Email</th>
                        <th>Status</th>
                        <th>Exams Taken</th>
                        <th>Action</th>
                        <th>Details</th>
                    </tr>
                </thead>
                <tbody>`;

            data.forEach(s => {
                const isActive = s.active !== false;
                html += `
                <tr>
                    <td>${s.Name}</td>
                    <td>${s.Email}</td>
                    <td><span class="badge ${isActive ? 'badge-success' : 'badge-danger'}">${isActive ? 'Active' : 'Blocked'}</span></td>
                    <td>${s.exam_results ? s.exam_results.length : 0}</td>
                    <td>
                        <button onclick="toggleUserStatus('${s._id}')" class="btn-launch" style="padding:5px 10px; font-size:0.8rem; height:auto; width:auto; background:rgba(255,255,255,0.1);">
                            ${isActive ? 'Block' : 'Unblock'}
                        </button>
                    </td>
                    <td>
                        <button onclick="showStudentDetails('${s._id}')" class="btn-launch" style="padding:5px 10px; font-size:0.8rem; height:auto; width:auto; background:var(--primary); box-shadow:none;">
                            View
                        </button>
                    </td>
                </tr>`;
            });
            html += '</tbody></table>';
            container.innerHTML = html;
        });
}

function showStudentDetails(studentId) {
    showView('student-detail-view');
    document.getElementById('student-history-container').innerHTML = '<div style="color:white;">Loading history...</div>';

    // Set Export Link
    const exportBtn = document.getElementById('export-student-btn');
    exportBtn.onclick = function () {
        window.location.href = `/admin/action/export_student_report/${studentId}`;
    };

    fetch(`/admin/data/student/${studentId}`)
        .then(res => res.json())
        .then(student => {
            if (student.error) {
                alert(student.error);
                showView('students-view');
                return;
            }

            document.getElementById('student-detail-name').textContent = student.Name;

            const results = student.exam_results || [];
            if (results.length === 0) {
                document.getElementById('student-history-container').innerHTML = '<div style="color:#94a3b8; padding:20px;">No exams taken by this student yet.</div>';
                return;
            }

            let html = `
            <table class="premium-table" style="width:100%;">
                <thead>
                    <tr>
                        <th>Exam Title</th>
                        <th>Date</th>
                        <th>Score</th>
                        <th>Percentage</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>`;

            results.forEach(res => {
                const dateVal = (res.date || 'N/A').substring(0, 10);
                const pct = res.percentage ? Math.round(res.percentage) : 0;
                html += `
                <tr>
                    <td>${res.exam_title || 'Unknown Exam'}</td>
                    <td>${dateVal}</td>
                    <td>${res.score}/${res.total_questions}</td>
                    <td>${pct}%</td>
                    <td>
                        <span class="badge ${res.status === 'Pass' ? 'badge-success' : 'badge-danger'}">
                            ${res.status}
                        </span>
                    </td>
                </tr>`;
            });
            html += '</tbody></table>';
            document.getElementById('student-history-container').innerHTML = html;
        });
}

// ... (Keep loadExams, loadAnalytics, toggle functions)

// Settings Handler
const settingsForm = document.getElementById('admin-settings-form');
if (settingsForm) {
    settingsForm.addEventListener('submit', function (e) {
        e.preventDefault();

        const payload = {
            name: document.getElementById('admin-name').value,
            email: document.getElementById('admin-email').value,
            password: document.getElementById('admin-password').value
        };

        fetch('/admin/action/update_profile', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })
            .then(res => res.json())
            .then(data => {
                if (data.status === 'success') {
                    alert("Profile updated successfully!");
                    document.getElementById('admin-password').value = ""; // Clear password field
                } else {
                    alert("Failed to update profile.");
                }
            });
    });
}

function loadExams() {
    const container = document.getElementById('exams-table-container');
    container.innerHTML = '<div style="color:white; padding:20px;">Loading exams...</div>';

    fetch('/admin/data/exams')
        .then(res => res.json())
        .then(data => {
            let html = `
            <table class="premium-table" style="width:100%;">
                <thead>
                    <tr>
                        <th>Title</th>
                        <th>Duration</th>
                        <th>Questions</th>
                        <th>Status</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody>`;

            data.forEach(e => {
                const isActive = e.is_active;
                html += `
                <tr>
                    <td>${e.Title}</td>
                    <td>${e.Duration} Min</td>
                    <td>${e.TotalQuestions}</td>
                    <td><span class="badge ${isActive ? 'badge-success' : 'badge-danger'}">${isActive ? 'Active' : 'Disabled'}</span></td>
                    <td>
                        <button onclick="toggleExamStatus('${e._id}')" class="btn-launch" style="padding:5px 10px; font-size:0.8rem; height:auto; width:auto; background:rgba(255,255,255,0.1);">
                            ${isActive ? 'Disable' : 'Enable'}
                        </button>
                    </td>
                </tr>`;
            });
            html += '</tbody></table>';
            container.innerHTML = html;
        });
}

function loadAnalytics() {
    const container = document.querySelector('#analytics-view .admin-grid-cards');
    if (!container) return;

    container.innerHTML = '<div style="color:white;">Calculating stats...</div>';

    // Fetch both datasets to calculate summaries
    Promise.all([
        fetch('/admin/data/students').then(r => r.json()),
        fetch('/admin/data/exams').then(r => r.json())
    ]).then(([students, exams]) => {
        let totalTests = 0;
        let passCount = 0;
        let totalScore = 0;

        students.forEach(s => {
            if (s.exam_results) {
                totalTests += s.exam_results.length;
                s.exam_results.forEach(r => {
                    if (r.status === 'Pass') passCount++;
                    totalScore += (r.percentage || 0); // Assuming percentage is stored or calc from score
                });
            }
        });

        const avgScore = totalTests > 0 ? Math.round(totalScore / totalTests) : 0;

        container.innerHTML = `
            <div class="stat-card-premium card-cyan">
                <div><div class="stat-icon">📝</div><div class="stat-label">Total Tests Taken</div><div class="stat-value">${totalTests}</div></div>
            </div>
            <div class="stat-card-premium card-purple">
                <div><div class="stat-icon">🎓</div><div class="stat-label">Passed Exams</div><div class="stat-value">${passCount}</div></div>
            </div>
            <div class="stat-card-premium card-orange">
                <div><div class="stat-icon">⚠️</div><div class="stat-label">Failed Exams</div><div class="stat-value">${totalTests - passCount}</div></div>
            </div>
            <div class="stat-card-premium card-pink">
                <div><div class="stat-icon">📊</div><div class="stat-label">Average Score</div><div class="stat-value">${avgScore}%</div></div>
            </div>
        `;
    });
}

function toggleExamStatus(id) {
    if (!confirm("Change exam status?")) return;
    fetch(`/admin/action/toggle_exam/${id}`, { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            if (data.status === 'success') loadExams();
            else alert("Failed to update status");
        });
}

function toggleUserStatus(id) {
    if (!confirm("Change user status?")) return;
    fetch(`/admin/action/toggle_user/${id}`, { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            if (data.status === 'success') loadStudents();
            else alert("Failed to update status");
        });
}

// Modal Logic
function openAddExamModal() {
    document.getElementById('add-exam-modal').style.display = 'flex';
}

function closeModal() {
    document.getElementById('add-exam-modal').style.display = 'none';
}

function addQuestionField() {
    const container = document.getElementById('questions-container');
    const count = container.querySelectorAll('.question-block').length + 1;

    const div = document.createElement('div');
    div.className = 'question-block';
    div.style.marginBottom = '20px';
    div.style.padding = '15px';
    div.style.background = 'rgba(255,255,255,0.05)';
    div.style.borderRadius = '8px';

    div.innerHTML = `
        <h4 style="color:#94a3b8; margin-bottom:1rem; font-size:0.9rem;">Question ${count}</h4>
        <input type="text" class="auth-input q-text" placeholder="Question Text" style="background:#0f172a; color:white; border-color:#334155; margin-bottom:0.5rem;" required>
        <div style="display:grid; grid-template-columns: 1fr 1fr; gap:10px; margin-bottom:10px;">
            <input type="text" class="auth-input q-opt1" placeholder="Option 1" style="background:#0f172a; color:white; border-color:#334155; margin:0;" required>
            <input type="text" class="auth-input q-opt2" placeholder="Option 2" style="background:#0f172a; color:white; border-color:#334155; margin:0;" required>
            <input type="text" class="auth-input q-opt3" placeholder="Option 3" style="background:#0f172a; color:white; border-color:#334155; margin:0;" required>
            <input type="text" class="auth-input q-opt4" placeholder="Option 4" style="background:#0f172a; color:white; border-color:#334155; margin:0;" required>
        </div>
        <input type="text" class="auth-input q-correct" placeholder="Correct Answer (Exact Text)" style="background:#0f172a; color:white; border-color:#334155; margin-bottom:0;" required>
        <button type="button" onclick="this.parentElement.remove()" style="color:#ef4444; background:none; border:none; margin-top:5px; cursor:pointer;">Remove Question</button>
    `;

    container.appendChild(div);
}

document.getElementById('new-exam-form').addEventListener('submit', function (e) {
    e.preventDefault();

    const questions = [];
    document.querySelectorAll('.question-block').forEach(block => {
        questions.push({
            text: block.querySelector('.q-text').value,
            options: [
                block.querySelector('.q-opt1').value,
                block.querySelector('.q-opt2').value,
                block.querySelector('.q-opt3').value,
                block.querySelector('.q-opt4').value
            ],
            correct: block.querySelector('.q-correct').value
        });
    });

    const payload = {
        title: document.getElementById('exam-title').value,
        duration: document.getElementById('exam-duration').value,
        questions: questions
    };

    fetch('/admin/action/add_exam', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    })
        .then(res => res.json())
        .then(data => {
            if (data.status === 'success') {
                closeModal();
                alert("Exam created successfully!");
                if (document.getElementById('exams-view').style.display === 'block') {
                    loadExams();
                }
            } else {
                alert("Error: " + data.message);
            }
        });
});

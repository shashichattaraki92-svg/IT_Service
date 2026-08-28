// Format date helper
function formatDate(dateString) {
    if (!dateString) return 'N/A';
    const d = new Date(dateString + 'Z');
    return d.toLocaleString();
}

// Badge color helper
function getStatusBadge(status) {
    let color = 'secondary';
    if (status === 'Open') color = 'primary';
    if (status === 'In Progress') color = 'warning';
    if (status === 'Resolved') color = 'success';
    if (status === 'Escalated') color = 'danger';
    return `<span class="badge bg-${color}">${status}</span>`;
}

function getPriorityBadge(priority) {
    let color = 'secondary';
    if (priority === 'Low') color = 'info';
    if (priority === 'Medium') color = 'warning text-dark';
    if (priority === 'High') color = 'danger';
    if (priority === 'Critical') color = 'dark';
    return `<span class="badge bg-${color}">${priority}</span>`;
}

// Dashboard
function loadDashboardData() {
    if (!document.getElementById('totalTickets')) return;

    fetch('/api/dashboard/stats')
        .then(response => response.json())
        .then(data => {
            document.getElementById('totalTickets').textContent = data.total;
            document.getElementById('inProgressTickets').textContent = data.in_progress;
            document.getElementById('resolvedTickets').textContent = data.resolved;
            document.getElementById('escalatedTickets').textContent = data.escalated;

            // Render Category Chart
            if(Object.keys(data.categories).length > 0) {
                const ctxCat = document.getElementById('categoryChart').getContext('2d');
                new Chart(ctxCat, {
                    type: 'doughnut',
                    data: {
                        labels: Object.keys(data.categories),
                        datasets: [{
                            data: Object.values(data.categories),
                            backgroundColor: ['#4361ee', '#3a0ca3', '#7209b7', '#f72585', '#4cc9f0', '#20bf6b', '#eb3b5a', '#f7b731']
                        }]
                    },
                    options: { responsive: true, cutout: '70%' }
                });
            }

            // Render Status Chart
            if(Object.keys(data.statuses).length > 0) {
                const ctxStat = document.getElementById('statusChart').getContext('2d');
                new Chart(ctxStat, {
                    type: 'bar',
                    data: {
                        labels: Object.keys(data.statuses),
                        datasets: [{
                            label: 'Tickets',
                            data: Object.values(data.statuses),
                            backgroundColor: '#4361ee'
                        }]
                    },
                    options: { 
                        responsive: true,
                        scales: { y: { beginAtZero: true } }
                    }
                });
            }
        });
}

// Create Ticket logic
const createForm = document.getElementById('createTicketForm');
if (createForm) {
    createForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const empId = document.getElementById('employeeId').value;
        const title = document.getElementById('title').value;
        const desc = document.getElementById('description').value;
        
        const submitBtn = document.getElementById('submitBtn');
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Processing...';
        
        // 1. Create ticket
        fetch('/api/tickets', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ employee_id: empId, title: title, description: desc })
        })
        .then(res => res.json())
        .then(ticket => {
            if (ticket.error) {
                alert(ticket.error);
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<i class="bi bi-send me-2"></i>Submit & Analyze';
                return;
            }
            
            document.getElementById('processingSection').classList.remove('d-none');
            document.getElementById('processingSpinner').classList.remove('d-none');
            const timeline = document.getElementById('timelineContainer');
            timeline.innerHTML = '';
            addTimelineItem(timeline, 'System', 'Ticket Created', ticket.created_at);
            
            // 2. Process Ticket workflow
            fetch(`/api/tickets/${ticket.id}/process`, { method: 'POST' })
            .then(res => res.json())
            .then(finalTicket => {
                document.getElementById('processingSpinner').classList.add('d-none');
                
                // Fetch activity log
                fetch(`/api/tickets/${finalTicket.id}/activity`)
                .then(res => res.json())
                .then(activities => {
                    activities.forEach(act => {
                        addTimelineItem(timeline, act.agent_name, act.action, act.timestamp);
                    });
                    
                    // Show final result
                    document.getElementById('resultSection').classList.remove('d-none');
                    // Simple markdown to HTML for presentation
                    let resHtml = finalTicket.resolution
                        .replace(/\n/g, '<br>')
                        .replace(/### (.*?)(<br>|$)/g, '<h5>$1</h5>')
                        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
                    document.getElementById('resultContent').innerHTML = resHtml;
                    
                    document.getElementById('viewTicketBtn').href = `/ticket/${finalTicket.id}`;
                    
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = '<i class="bi bi-send me-2"></i>Submit Another Request';
                    createForm.reset();
                });
            });
        })
        .catch(err => {
            console.error(err);
            alert("An error occurred");
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="bi bi-send me-2"></i>Submit & Analyze';
        });
    });
}

function addTimelineItem(container, agent, action, time) {
    const item = document.createElement('div');
    item.className = 'timeline-item completed';
    item.innerHTML = `
        <div class="time">${formatDate(time)}</div>
        <div class="content shadow-sm">
            <strong class="text-primary">${agent}</strong><br>
            ${action}
        </div>
    `;
    container.appendChild(item);
}

// Tickets list
function loadTickets() {
    const tbody = document.getElementById('ticketsTableBody');
    if (!tbody) return;
    
    fetch('/api/tickets')
        .then(res => res.json())
        .then(tickets => {
            tbody.innerHTML = '';
            if (!tickets || tickets.length === 0) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="8" class="text-center py-5">
                            <i class="bi bi-inbox text-muted fs-1 mb-2 d-block"></i>
                            <h5 class="fw-bold text-secondary">No Tickets Created Yet</h5>
                            <p class="text-muted small mb-3">Submit your first IT service desk request to see multi-agent processing in action.</p>
                            <a href="/create-ticket" class="btn btn-primary btn-sm px-3"><i class="bi bi-plus-circle me-1"></i>Create New Request</a>
                        </td>
                    </tr>
                `;
                return;
            }
            tickets.forEach(ticket => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td class="ps-4 fw-bold">${ticket.ticket_number}</td>
                    <td>${ticket.employee_name || ticket.employee_id}</td>
                    <td>${ticket.title}</td>
                    <td>${ticket.category || 'N/A'}</td>
                    <td>${getPriorityBadge(ticket.priority)}</td>
                    <td>${getStatusBadge(ticket.status)}</td>
                    <td>${formatDate(ticket.created_at)}</td>
                    <td class="pe-4 text-end">
                        <a href="/ticket/${ticket.id}" class="btn btn-sm btn-outline-primary"><i class="bi bi-eye me-1"></i>View</a>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(err => {
            console.error(err);
            tbody.innerHTML = `<tr><td colspan="8" class="text-center text-danger py-4">Failed to load tickets.</td></tr>`;
        });
}

// Ticket Details
function loadTicketDetails(id) {
    fetch(`/api/tickets/${id}`)
        .then(res => res.json())
        .then(ticket => {
            document.getElementById('ticketTitle').textContent = ticket.title;
            document.getElementById('ticketStatusBadge').innerHTML = getStatusBadge(ticket.status);
            document.getElementById('ticketDescription').textContent = ticket.description;
            
            let resHtml = "No resolution available yet.";
            if(ticket.resolution) {
                resHtml = ticket.resolution
                    .replace(/\n/g, '<br>')
                    .replace(/### (.*?)(<br>|$)/g, '<h5>$1</h5>')
                    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
            }
            document.getElementById('ticketResolution').innerHTML = resHtml;
            
            // Metadata
            const meta = document.getElementById('ticketMetadata');
            meta.innerHTML = `
                <li class="list-group-item d-flex justify-content-between align-items-center">
                    Number <span class="fw-bold">${ticket.ticket_number}</span>
                </li>
                <li class="list-group-item d-flex justify-content-between align-items-center">
                    Employee <span class="fw-bold">${ticket.employee_name}</span>
                </li>
                <li class="list-group-item d-flex justify-content-between align-items-center">
                    Category <span class="fw-bold">${ticket.category || 'N/A'}</span>
                </li>
                <li class="list-group-item d-flex justify-content-between align-items-center">
                    Priority ${getPriorityBadge(ticket.priority)}
                </li>
                <li class="list-group-item d-flex justify-content-between align-items-center">
                    AI Confidence <span class="fw-bold text-${ticket.confidence > 0.8 ? 'success' : 'danger'}">${(ticket.confidence*100).toFixed(0)}%</span>
                </li>
                <li class="list-group-item d-flex justify-content-between align-items-center">
                    Created <span class="fw-bold">${formatDate(ticket.created_at)}</span>
                </li>
            `;
            
            if(ticket.status === 'Escalated') {
                document.getElementById('escalationCard').classList.remove('d-none');
                document.getElementById('escalationReason').textContent = ticket.escalation_reason;
            }
        });
        
    fetch(`/api/tickets/${id}/activity`)
        .then(res => res.json())
        .then(activities => {
            const timeline = document.getElementById('ticketActivityTimeline');
            timeline.innerHTML = '';
            activities.forEach(act => {
                addTimelineItem(timeline, act.agent_name, act.action, act.timestamp);
            });
        });
}

// Escalations list
function loadEscalations() {
    const tbody = document.getElementById('escalationsTableBody');
    if (!tbody) return;
    
    fetch('/api/escalations')
        .then(res => res.json())
        .then(escalations => {
            tbody.innerHTML = '';
            if (!escalations || escalations.length === 0) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="7" class="text-center py-5">
                            <i class="bi bi-check-circle-fill text-success fs-1 mb-2 d-block"></i>
                            <h5 class="fw-bold">No Escalations Found</h5>
                            <p class="text-muted small mb-0">All tickets were resolved automatically by AI agents or are actively in progress.</p>
                        </td>
                    </tr>
                `;
                return;
            }
            escalations.forEach(esc => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td class="ps-4 fw-bold">${esc.ticket_number}</td>
                    <td>${esc.reason}</td>
                    <td>${getPriorityBadge(esc.priority)}</td>
                    <td><span class="badge bg-secondary">${esc.assigned_team}</span></td>
                    <td><span class="badge bg-danger">${esc.status}</span></td>
                    <td>${formatDate(esc.created_at)}</td>
                    <td class="pe-4 text-end">
                        <a href="/ticket/${esc.ticket_id}" class="btn btn-sm btn-outline-primary"><i class="bi bi-eye me-1"></i>View Ticket</a>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(err => {
            console.error(err);
            tbody.innerHTML = `<tr><td colspan="7" class="text-center text-danger py-4">Failed to load escalations.</td></tr>`;
        });
}

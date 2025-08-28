document.addEventListener('DOMContentLoaded', function () {
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    function updateTaskStatus(taskId, newStatus) {
        const tenantPath = document.getElementById('kanban-board').getAttribute('data-tenant-path');
        const projectId = document.getElementById('kanban-board').getAttribute('data-project-id');
        const url = `/${tenantPath}/projekty/kanban/${projectId}/update_task_status/`;
    
        console.log(`Request URL: ${url}`);
        console.log(`Task ID: ${taskId}, New Status: ${newStatus}`);
    
        fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            },
            body: JSON.stringify({
                task_id: taskId,
                status: newStatus,
            })
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            if (data.status === 'success') {
                // Sukces - aktualizacja interfejsu użytkownika
            } else {
                console.error('Błąd aktualizacji statusu zadania:', data.message);
            }
        })
        .catch(error => {
            console.error('Wystąpił problem:', error);
        });
    }

    const todoList = document.getElementById('todo');
    const inProgressList = document.getElementById('in-progress');
    const doneList = document.getElementById('done');

    new Sortable(todoList, {
        group: 'kanban',
        animation: 150,
        onEnd: function (evt) {
            const taskId = evt.item.dataset.taskId;
            const newStatus = evt.to.dataset.status;
            updateTaskStatus(taskId, newStatus);
        }
    });

    new Sortable(inProgressList, {
        group: 'kanban',
        animation: 150,
        onEnd: function (evt) {
            const taskId = evt.item.dataset.taskId;
            const newStatus = evt.to.dataset.status;
            updateTaskStatus(taskId, newStatus);
        }
    });

    new Sortable(doneList, {
        group: 'kanban',
        animation: 150,
        onEnd: function (evt) {
            const taskId = evt.item.dataset.taskId;
            const newStatus = evt.to.dataset.status;
            updateTaskStatus(taskId, newStatus);
        }
    });
});
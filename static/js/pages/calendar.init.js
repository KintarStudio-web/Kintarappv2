document.addEventListener('DOMContentLoaded', function() {
    var calendarEl = document.getElementById('calendar');

    var calendar = new FullCalendar.Calendar(calendarEl, {
        locale: 'pl',
        slotDuration: "00:15:00",
        slotMinTime: "08:00:00",
        slotMaxTime: "19:00:00",
        themeSystem: "bootstrap",
        initialView: 'dayGridMonth',
        height: 'auto',
        headerToolbar: {
            left: 'prev,next today',
            center: 'title',
            right: 'dayGridMonth,timeGridWeek,timeGridDay,listMonth'
        },
        buttonText: {
            today: 'Dziś',
            month: 'Miesiąc',
            week: 'Tydzień',
            day: 'Dzień',
            list: 'Lista'
        },
        events: initialEvents,  // Zwróć uwagę na to, by initialEvents miały odpowiednie dane
        editable: true,
        droppable: true,
        selectable: true,
        eventClick: function(info) {
            // Przekierowanie do szczegółowego widoku wydarzenia
            window.location.href = info.event.extendedProps.detailUrl;
        },
        eventDrop: function(info) {
            $.ajax({
                url: updateEventUrl,
                type: 'POST',
                data: {
                    id: info.event.id,
                    start: info.event.start.toISOString(),
                    end: info.event.end ? info.event.end.toISOString() : null,
                    csrfmiddlewaretoken: $('[name=csrfmiddlewaretoken]').val()
                },
                success: function(response) {
                    if (response.status === 'success') {
                        console.log('Event updated successfully.');
                    } else {
                        console.error('Failed to update event:', response.message);
                    }
                },
                error: function() {
                    console.error('An error occurred while updating the event.');
                }
            });
        },
        eventDidMount: function(info) {
            var categoryColor = info.event.backgroundColor || info.event.extendedProps.categoryColor;
            if (categoryColor) {
                info.el.style.backgroundColor = categoryColor;
                info.el.style.borderColor = categoryColor;
            }
        }
    });

    calendar.render();
});

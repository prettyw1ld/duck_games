document.querySelectorAll('.item-form').forEach(form => {
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const response = await fetch(form.action, {
            method: 'POST',
            headers: {
                'X-CSRFToken': form.querySelector('[name=csrfmiddlewaretoken]').value,
            },
        });

        const data = await response.json();

        if (data.success) {
            const itemCard = form.closest('[id^="item-"]');
            if (itemCard) itemCard.remove();
            alert(data.message);
        } else {
            alert(data.error);
        }
    });
});
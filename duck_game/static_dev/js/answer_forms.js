document.addEventListener('DOMContentLoaded', function() {
    const useItemButtons = document.querySelectorAll('.use-item-btn');
    
    useItemButtons.forEach(button => {
        button.addEventListener('click', function(event) {
            event.preventDefault();
            event.stopPropagation();

            const itemForm = this.closest('form');
            if (itemForm) {
                itemForm.submit();
            }
        });
    });
});
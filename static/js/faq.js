/**
 * FAQ — exclusive accordion with ARIA support
 */
document.addEventListener('DOMContentLoaded', () => {
    const items = document.querySelectorAll('.faq__item');

    if (!items.length) {
        return;
    }

    const setItemState = (item, isOpen) => {
        const trigger = item.querySelector('.faq__trigger');
        const panel = item.querySelector('.faq__panel');

        item.classList.toggle('is-open', isOpen);
        trigger?.setAttribute('aria-expanded', String(isOpen));
        panel?.setAttribute('aria-hidden', String(!isOpen));
    };

    const closeAll = () => {
        items.forEach((item) => setItemState(item, false));
    };

    items.forEach((item) => {
        const trigger = item.querySelector('.faq__trigger');

        if (!trigger) {
            return;
        }

        setItemState(item, false);

        trigger.addEventListener('click', () => {
            const isOpen = item.classList.contains('is-open');

            closeAll();

            if (!isOpen) {
                setItemState(item, true);
            }
        });
    });
});

// Animate score bars on page load
document.addEventListener('DOMContentLoaded', function () {
    const bars = document.querySelectorAll('.score-bar-fill');
    bars.forEach(bar => {
        const target = bar.style.width;
        bar.style.width = '0%';
        setTimeout(() => { bar.style.width = target; }, 200);
    });

    // Animate stat values
    document.querySelectorAll('.stat-value').forEach(el => {
        const target = parseFloat(el.textContent);
        if (!isNaN(target)) {
            let start = 0;
            const duration = 800;
            const step = target / (duration / 16);
            const timer = setInterval(() => {
                start += step;
                if (start >= target) {
                    el.textContent = target + (el.textContent.includes('%') ? '%' : '');
                    clearInterval(timer);
                } else {
                    el.textContent = Math.floor(start) + (el.textContent.includes('%') ? '%' : '');
                }
            }, 16);
        }
    });
});

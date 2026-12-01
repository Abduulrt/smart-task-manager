
document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.getElementById("searchInput");
    const filterSelect = document.getElementById("filterSelect");
    const taskCards = document.querySelectorAll(".task-card");
    const noResults = document.getElementById("noResults");

    function filterTasks() {

        if (!searchInput || !filterSelect) return;

        const searchValue = searchInput.value.toLowerCase().trim();
        const filterValue = filterSelect.value;

        let visibleTasks = 0;

        taskCards.forEach(function (task) {

            const title = task.dataset.title || "";
            const completed = task.dataset.completed === "true";

            const matchesSearch = title.includes(searchValue);

            let matchesFilter = true;

            if (filterValue === "active") {
                matchesFilter = !completed;
            }

            if (filterValue === "completed") {
                matchesFilter = completed;
            }

            const visible = matchesSearch && matchesFilter;

            task.style.display = visible ? "flex" : "none";

            if (visible) {
                visibleTasks++;
            }

        });

        if (noResults) {
            noResults.hidden = visibleTasks !== 0;
        }
    }

    if (searchInput) {
        searchInput.addEventListener("input", filterTasks);
    }

    if (filterSelect) {
        filterSelect.addEventListener("change", filterTasks);
    }

});

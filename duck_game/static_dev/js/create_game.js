let count = 0;

function addQuestion() {
    count++;
    const container = document.getElementById("questions-container");
    const div = document.createElement("div");
    div.className = "border rounded p-3 mb-3";
    div.innerHTML = `
        <h6>Вопрос ${count}</h6>
        <div class="mb-2">
            <label>Категория</label>
            <input type="text" name="q_category_${count}" class="form-control" required>
        </div>
        <div class="mb-2">
            <label>Вопрос</label>
            <input type="text" name="q_question_${count}" class="form-control" required>
        </div>
        <div class="mb-2">
            <label>Правильный ответ</label>
            <input type="text" name="q_answer_${count}" class="form-control" required>
        </div>
        <div class="mb-2">
            <label>Цена</label>
            <input type="number" name="q_reward_${count}" class="form-control" value="100" required>
        </div>
        <button type="button" class="btn btn-danger btn-sm" onclick="this.parentElement.remove()">
            Удалить
        </button>
    `;
    container.appendChild(div);
}

// togglePassword — с защитой от null
(function () {
    const isPublic = document.getElementById("id_is_public");
    if (!isPublic) return;

    const passwordEl = document.getElementById("id_password");
    if (!passwordEl) return;

    const passwordField = passwordEl.closest("p") || passwordEl.closest("div") || passwordEl.parentElement;
    if (!passwordField) return;

    function togglePassword() {
        passwordField.style.display = isPublic.checked ? "none" : "block";
    }

    isPublic.addEventListener("change", togglePassword);
    togglePassword();
})();

function makeInput(type, name, value) {
    const input = document.createElement("input");
    input.type = type;
    input.name = name;
    input.value = value;
    input.className = "form-control";
    input.required = true;
    return input;
}

function loadPack() {
    const select = document.getElementById("pack-select");
    if (!select) return;

    const url = select.value;
    if (!url) {
        alert("Выберите пак из списка");
        return;
    }

    const status = document.getElementById("pack-status");
    if (status) status.textContent = "Загружаю...";

    fetch(url)
        .then(r => {
            if (!r.ok) throw new Error("HTTP " + r.status);
            return r.json();
        })
        .then(data => {
            const container = document.getElementById("questions-container");
            container.innerHTML = "";
            count = 0;

            data.questions.forEach(q => {
                count++;
                const div = document.createElement("div");
                div.className = "border rounded p-3 mb-3";

                const title = document.createElement("h6");
                title.textContent = "Вопрос " + count;
                div.appendChild(title);

                [
                    ["Категория",       "text",   "q_category_" + count, q.category],
                    ["Вопрос",          "text",   "q_question_" + count, q.question],
                    ["Правильный ответ","text",   "q_answer_"   + count, q.answer],
                    ["Цена",            "number", "q_reward_"   + count, q.reward],
                ].forEach(([label, type, name, value]) => {
                    const wrap = document.createElement("div");
                    wrap.className = "mb-2";
                    const lbl = document.createElement("label");
                    lbl.textContent = label;
                    wrap.appendChild(lbl);
                    wrap.appendChild(makeInput(type, name, value));
                    div.appendChild(wrap);
                });

                const btn = document.createElement("button");
                btn.type = "button";
                btn.className = "btn btn-danger btn-sm mt-1";
                btn.textContent = "Удалить";
                btn.onclick = () => div.remove();
                div.appendChild(btn);

                container.appendChild(div);
            });

            if (status) status.textContent = "Загружено вопросов: " + data.questions.length;
        })
        .catch(err => {
            console.error("Ошибка загрузки пака:", err);
            if (status) status.textContent = "Ошибка: " + err.message;
        });
}

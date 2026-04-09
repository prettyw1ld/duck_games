const classes = ["cell", "waiting-cell", "wrong-cell", "ok-cell"]
const game_id = document.getElementById("gameId").innerHTML

function result_update(update) {
    player_tag = document.getElementById(`player${update.player}`);
    player_tag.innerHTML = update.new_result
}

function move_update(update) {
    status_tag = document.getElementById("statusBar");
    status_tag.innerHTML = `Ходит: ${update.player_name}`;
}

function to_results() {
    window.location = `/game/results/${game_id}/`;
}

window.onload = function() {
    const evtSource = new ReconnectingEventSource(`/game/events/${game_id}/`);

    evtSource.addEventListener("answer", (event) => {
        const data = JSON.parse(event.data);
        q_tag = document.getElementById(`cell${data.question}`);
        q_tag.classList.remove("cell");
        q_tag.classList.remove("waiting-cell");
        q_tag.classList.remove("ok-cell");
        q_tag.classList.remove("wrong-cell");

        q_tag.classList.add(classes[data.status]);
        result_update(data.result_update);
        move_update(data.move_update);
    })

    evtSource.addEventListener("question_status", (event) => {
        const data = JSON.parse(event.data);
        q_tag = document.getElementById(`cell${data.question}`);
        q_tag.classList.remove("cell");
        q_tag.classList.remove("waiting-cell");
        q_tag.classList.remove("ok-cell");
        q_tag.classList.remove("wrong-cell");

        q_tag.classList.add(classes[data.status]);
    })

    evtSource.addEventListener("change_move", (event) => {
        const data = JSON.parse(event.data);
        q_tag = document.getElementById(`cell${data.question}`);
        move_update(data);
    })

    evtSource.addEventListener("end_game", (event) => {
        overlay.hidden = false
        message.innerHTML = `
            <h2>Игра завершилась!</h2>
            <button onclick="to_results()" type="button" class="btn btn-outline-primary">К результатам</button>
        `
    })
}

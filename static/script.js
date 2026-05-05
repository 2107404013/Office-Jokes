let isLoading = false;

async function generateJokes() {
    const input = document.getElementById("topicInput");
    const topic = input.value.trim();

    if (!topic) {
        showError("请输入一个主题呗～");
        input.focus();
        return;
    }

    if (isLoading) return;

    setLoading(true);
    hideError();

    try {
        const res = await fetch("/api/generate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ topic }),
        });

        const data = await res.json();

        if (!res.ok) {
            showError(data.error || "生成失败，请重试");
            return;
        }

        displayJokes(data.jokes);
    } catch (err) {
        showError("网络错误，请检查后端是否启动");
    } finally {
        setLoading(false);
    }
}

function displayJokes(jokes) {
    document.getElementById("emptyState").classList.add("hidden");
    document.getElementById("errorMsg").classList.add("hidden");

    const section = document.getElementById("jokesSection");
    section.classList.remove("hidden");
    // Trigger reflow to restart animations
    section.style.animation = "none";
    section.offsetHeight;
    section.style.animation = "";

    document.getElementById("joke1").textContent = jokes[0] || "";
    document.getElementById("joke2").textContent = jokes[1] || "";
    document.getElementById("joke3").textContent = jokes[2] || "";
}

function showError(msg) {
    const el = document.getElementById("errorMsg");
    el.textContent = msg;
    el.classList.remove("hidden");
    document.getElementById("jokesSection").classList.add("hidden");
    document.getElementById("emptyState").classList.add("hidden");
}

function hideError() {
    document.getElementById("errorMsg").classList.add("hidden");
}

function setLoading(loading) {
    isLoading = loading;
    const btn = document.getElementById("generateBtn");
    const btnText = document.getElementById("btnText");
    const btnLoading = document.getElementById("btnLoading");

    btn.disabled = loading;
    if (loading) {
        btnText.classList.add("hidden");
        btnLoading.classList.remove("hidden");
    } else {
        btnText.classList.remove("hidden");
        btnLoading.classList.add("hidden");
    }
}

function quickTopic(topic) {
    document.getElementById("topicInput").value = topic;
    generateJokes();
}

// Enter key submit
document.getElementById("topicInput").addEventListener("keydown", function (e) {
    if (e.key === "Enter") {
        generateJokes();
    }
});

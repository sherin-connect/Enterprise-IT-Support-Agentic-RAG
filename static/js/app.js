const questionInput = document.getElementById("questionInput");
const sendButton = document.getElementById("sendButton");

const chatContainer = document.getElementById("chatContainer");
const welcomeScreen = document.getElementById("welcomeScreen");

const executionPanel = document.getElementById("executionPanel");
const traceContainer = document.getElementById("traceContainer");

const sourceBadge = document.getElementById("sourceBadge");

const queryRewriteContainer =
    document.getElementById("queryRewriteContainer");

const currentQuery =
    document.getElementById("currentQuery");

const statusDot =
    document.getElementById("statusDot");

const statusText =
    document.getElementById("statusText");

const documentInput =
    document.getElementById("documentInput");

const adminKey =
    document.getElementById("adminKey");

const uploadButton =
    document.getElementById("uploadButton");

const uploadStatus =
    document.getElementById("uploadStatus");


/* =========================================================
   API HEALTH
   ========================================================= */

async function checkHealth() {

    try {

        const response = await fetch("/api/health");

        if (!response.ok) {
            throw new Error("API unavailable");
        }

        const data = await response.json();

        statusDot.className = "status-dot online";

        statusText.textContent =
            `${data.service || "API"} — Online`;

    } catch (error) {

        statusDot.className = "status-dot offline";

        statusText.textContent =
            "API unavailable";
    }
}


checkHealth();


/* =========================================================
   TEXTAREA AUTO RESIZE
   ========================================================= */

questionInput.addEventListener(
    "input",
    () => {

        questionInput.style.height = "auto";

        questionInput.style.height =
            Math.min(
                questionInput.scrollHeight,
                120
            ) + "px";
    }
);


/* =========================================================
   ENTER TO SEND
   ========================================================= */

questionInput.addEventListener(
    "keydown",
    (event) => {

        if (
            event.key === "Enter" &&
            !event.shiftKey
        ) {

            event.preventDefault();

            sendQuestion();
        }
    }
);


/* =========================================================
   SEND BUTTON
   ========================================================= */

sendButton.addEventListener(
    "click",
    sendQuestion
);


/* =========================================================
   SUGGESTIONS
   ========================================================= */

document
    .querySelectorAll(".suggestion")
    .forEach(button => {

        button.addEventListener(
            "click",
            () => {

                questionInput.value =
                    button.dataset.question;

                sendQuestion();
            }
        );
    });


/* =========================================================
   SEND QUESTION
   ========================================================= */

async function sendQuestion() {

    const question =
        questionInput.value.trim();

    if (!question) {
        return;
    }


    hideWelcome();

    addUserMessage(question);

    questionInput.value = "";

    questionInput.style.height = "auto";

    showTyping();

    sendButton.disabled = true;


    try {

        const response = await fetch(
            "/api/chat",
            {
                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify({
                    question: question
                })
            }
        );


        const data =
            await response.json();


        if (!response.ok) {

            throw new Error(
                data.detail ||
                "Request failed"
            );
        }


        removeTyping();

        addAssistantMessage(
            data.answer
        );


        updateExecution(
            data
        );


    } catch (error) {

        removeTyping();

        addAssistantMessage(
            `Request failed: ${error.message}`
        );

    } finally {

        sendButton.disabled = false;

        questionInput.focus();

    }
}


/* =========================================================
   USER MESSAGE
   ========================================================= */

function addUserMessage(question) {

    const wrapper =
        document.createElement("div");

    wrapper.className =
        "message user";


    const bubble =
        document.createElement("div");

    bubble.className =
        "user-bubble";

    bubble.textContent =
        question;


    wrapper.appendChild(bubble);

    chatContainer.appendChild(wrapper);

    scrollToBottom();
}


/* =========================================================
   ASSISTANT MESSAGE
   ========================================================= */

function addAssistantMessage(answer) {

    const wrapper =
        document.createElement("div");

    wrapper.className =
        "message";


    const assistant =
        document.createElement("div");

    assistant.className =
        "assistant-message";


    const icon =
        document.createElement("div");

    icon.className =
        "assistant-icon";

    icon.textContent =
        "AI";


    const content =
        document.createElement("div");

    content.className =
        "assistant-content";


    const answerElement =
        document.createElement("div");

    answerElement.className =
        "assistant-answer";

    answerElement.textContent =
        answer;


    content.appendChild(answerElement);

    assistant.appendChild(icon);

    assistant.appendChild(content);

    wrapper.appendChild(assistant);

    chatContainer.appendChild(wrapper);

    scrollToBottom();
}


/* =========================================================
   TYPING INDICATOR
   ========================================================= */

function showTyping() {

    removeTyping();


    const wrapper =
        document.createElement("div");

    wrapper.id =
        "typingMessage";

    wrapper.className =
        "message";


    wrapper.innerHTML = `
        <div class="assistant-message">

            <div class="assistant-icon">
                AI
            </div>

            <div class="assistant-content">

                <div class="typing">

                    <span></span>
                    <span></span>
                    <span></span>

                </div>

            </div>

        </div>
    `;


    chatContainer.appendChild(wrapper);

    scrollToBottom();
}


function removeTyping() {

    const typing =
        document.getElementById(
            "typingMessage"
        );

    if (typing) {
        typing.remove();
    }
}


/* =========================================================
   EXECUTION TRACE
   ========================================================= */

function updateExecution(data) {

    executionPanel.classList.remove(
        "hidden"
    );


    traceContainer.innerHTML = "";


    const trace =
        data.trace || [];


    trace.forEach(
        (node, index) => {

            const nodeWrapper =
                document.createElement("div");

            nodeWrapper.className =
                "trace-node";


            const step =
                document.createElement("div");

            step.className =
                "trace-step";

            step.textContent =
                formatNodeName(node);


            nodeWrapper.appendChild(step);


            if (
                index < trace.length - 1
            ) {

                const arrow =
                    document.createElement("span");

                arrow.className =
                    "trace-arrow";

                arrow.textContent =
                    "→";


                nodeWrapper.appendChild(
                    arrow
                );
            }


            traceContainer.appendChild(
                nodeWrapper
            );

        }
    );


    updateSource(
        data.source_used
    );


    const query =
        data.current_query;


    if (
        query &&
        query.trim() !== ""
    ) {

        currentQuery.textContent =
            query;

        queryRewriteContainer.classList.remove(
            "hidden"
        );

    } else {

        queryRewriteContainer.classList.add(
            "hidden"
        );
    }


    scrollToBottom();
}


/* =========================================================
   SOURCE BADGE
   ========================================================= */

function updateSource(source) {

    sourceBadge.className =
        "source-badge";


    const normalized =
        (source || "").toLowerCase();


    if (
        normalized.includes(
            "private kb"
        )
    ) {

        sourceBadge.classList.add(
            "private-kb"
        );

    } else if (
        normalized.includes(
            "web"
        )
    ) {

        sourceBadge.classList.add(
            "web"
        );

    } else if (
        normalized.includes(
            "direct"
        )
    ) {

        sourceBadge.classList.add(
            "direct"
        );

    } else if (
        normalized.includes(
            "insufficient"
        )
    ) {

        sourceBadge.classList.add(
            "insufficient"
        );
    }


    sourceBadge.textContent =
        source || "Unknown source";
}


/* =========================================================
   FORMAT NODE NAMES
   ========================================================= */

function formatNodeName(name) {

    if (!name) {
        return "";
    }


    return name
        .replaceAll("_", " ")
        .replace(
            /\b\w/g,
            char => char.toUpperCase()
        );
}


/* =========================================================
   HIDE WELCOME
   ========================================================= */

function hideWelcome() {

    if (welcomeScreen) {
        welcomeScreen.remove();
    }
}


/* =========================================================
   SCROLL
   ========================================================= */

function scrollToBottom() {

    requestAnimationFrame(
        () => {

            chatContainer.scrollTop =
                chatContainer.scrollHeight;

        }
    );
}


/* =========================================================
   DOCUMENT UPLOAD
   ========================================================= */

uploadButton.addEventListener(
    "click",
    uploadDocument
);


documentInput.addEventListener(
    "change",
    () => {

        if (!documentInput.files.length) {
            return;
        }

        uploadStatus.textContent =
            documentInput.files[0].name;
    }
);


async function uploadDocument() {

    const file =
        documentInput.files[0];

    if (!file) {

        uploadStatus.textContent =
            "Select a document first.";

        return;
    }


    const key =
        adminKey.value.trim();


    if (!key) {

        uploadStatus.textContent =
            "Enter the admin key.";

        return;
    }


    const formData =
        new FormData();

    formData.append(
        "file",
        file
    );


    uploadButton.disabled =
        true;

    uploadStatus.textContent =
        "Indexing document...";


    try {

        const response =
            await fetch(
                "/api/ingest",
                {
                    method: "POST",

                    headers: {
                        "x-admin-key":
                            key
                    },

                    body: formData
                }
            );


        const data =
            await response.json();


        if (!response.ok) {

            throw new Error(
                data.detail ||
                "Upload failed"
            );
        }


        uploadStatus.textContent =
            `${data.file} indexed — ${data.chunks} chunks`;


        documentInput.value =
            "";


    } catch (error) {

        uploadStatus.textContent =
            error.message;

    } finally {

        uploadButton.disabled =
            false;

    }
}
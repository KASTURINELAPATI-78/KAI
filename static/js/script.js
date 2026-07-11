// ===============================
// DOM Elements
// ===============================
const sendBtn = document.getElementById("send-btn");
const messageInput = document.getElementById("message");
const chatBox = document.getElementById("chat-box");
const newChatBtn = document.getElementById("new-chat-btn");
const welcomeScreen = document.getElementById("welcome-screen");
const searchInput = document.getElementById("search-chat");
const historyListElement = document.getElementById("history-list");

let currentConversationId = null;

// ===============================
// Event Listeners
// ===============================
sendBtn.addEventListener("click", sendMessage);
newChatBtn.addEventListener("click", createNewChat);

messageInput.addEventListener("keypress", function (e) {
    if (e.key === "Enter") {
        sendMessage();
    }
});

window.onload = function () {
    loadConversations();
    welcomeScreen.style.display = "flex";
    chatBox.style.display = "none";
    messageInput.focus();
};

// ===============================
// Display Message
// ===============================
function addMessage(text, sender) {
    const div = document.createElement("div");
    div.className = `message ${sender}`;
    div.innerText = text;
    chatBox.appendChild(div);
    scrollBottom();
}

// ===============================
// Send Message
// ===============================
async function sendMessage() {
    const message = messageInput.value.trim();
    if (message === "") return;

    if (currentConversationId === null) {
        await createNewChat();
    }

    welcomeScreen.style.display = "none";
    chatBox.style.display = "block";

    addMessage(message, "user");
    messageInput.value = "";

    // Show typing indicator
    const typing = document.createElement("div");
    typing.className = "message bot";
    typing.id = "typing";
    typing.innerText = "KAI is typing...";
    chatBox.appendChild(typing);
    scrollBottom();

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                conversation_id: currentConversationId,
                message: message
            })
        });

        const data = await response.json();
        removeTypingIndicator();
        addMessage(data.response, "bot");
        
        loadConversations();
    } catch (error) {
        removeTypingIndicator();
        addMessage("Something went wrong.", "bot");
        console.error("Chat error:", error);
    }
}

function removeTypingIndicator() {
    const typingDiv = document.getElementById("typing");
    if (typingDiv) typingDiv.remove();
}

// ===============================
// Create New Chat
// ===============================
async function createNewChat() {
    try {
        const response = await fetch("/new_chat", { method: "POST" });
        const data = await response.json();

        // Safe check: Assign whichever ID property is returned by the server
        currentConversationId = data.id || data.conversation_id;

        chatBox.innerHTML = "";
        welcomeScreen.style.display = "flex";
        chatBox.style.display = "none";

        messageInput.value = "";
        messageInput.focus();

        await loadConversations();
    } catch (error) {
        console.error("Failed to create new chat:", error);
    }
}

// ===============================
// Load Conversations
// ===============================
async function loadConversations() {
    if (!historyListElement) return; // Guard clause
    
    try {
        const response = await fetch("/conversations");
        let conversations = await response.json();

        historyListElement.innerHTML = "";

        if (conversations.length === 0) {
            historyListElement.innerHTML = "<p style='color:#888;margin-top:10px;font-size:14px;'>No conversations yet</p>";
            return;
        }

        // Sort: Pinned conversations move directly to the top
        conversations.sort((a, b) => (b.pinned || false) - (a.pinned || false));

        conversations.forEach(chat => {
            const div = document.createElement("div");
            div.className = "chat-item";
            
            if (chat.id === currentConversationId) {
                div.classList.add("active");
            }
            if (chat.pinned) {
                div.classList.add("pinned");
            }

            div.innerHTML = `
                <div class="chat-left" style="display:flex; align-items:center; gap:8px; overflow:hidden; white-space:nowrap; text-overflow:ellipsis; flex:1;">
                    <i class="fa-solid fa-thumbtack pin-indicator" style="${chat.pinned ? 'display: inline-block; color:#7c3aed;' : 'display: none;'}"></i>
                    <span style="overflow:hidden; text-overflow:ellipsis;">${chat.title || "Untitled Chat"}</span>
                </div>
                <div class="chat-actions">
                    <i class="fa-solid fa-ellipsis-vertical menu-btn"></i>
                    <div class="chat-menu">
                        <div class="pin-chat">
                            <i class="fa-solid fa-thumbtack"></i> ${chat.pinned ? "Unpin" : "Pin"}
                        </div>
                        <div class="delete-chat" style="color: #ef4444;">
                            <i class="fa-solid fa-trash"></i> Delete
                        </div>
                    </div>
                </div>
            `;

            const menu = div.querySelector(".chat-menu");
            const menuBtn = div.querySelector(".menu-btn");

            // Toggle dropdown context menu on button click
            menuBtn.onclick = function (e) {
                e.stopPropagation();
                document.querySelectorAll(".chat-menu").forEach(m => {
                    if (m !== menu) m.style.display = "none";
                });
                menu.style.display = menu.style.display === "block" ? "none" : "block";
            };

            // Pin / Unpin click handler
            div.querySelector(".pin-chat").onclick = async function (e) {
                e.stopPropagation();
                try {
                    await fetch(`/pin/${chat.id}`, { 
                        method: "PUT",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ pinned: !chat.pinned })
                    });
                    loadConversations();
                } catch (err) {
                    console.error("Failed to pin chat:", err);
                }
            };

            // Delete conversation handler
            div.querySelector(".delete-chat").onclick = async function (e) {
                e.stopPropagation();
                if (!confirm("Delete this conversation?")) return;

                try {
                    await fetch(`/delete/${chat.id}`, { method: "DELETE" });
                    
                    if (currentConversationId === chat.id) {
                        currentConversationId = null;
                        chatBox.innerHTML = "";
                        welcomeScreen.style.display = "flex";
                        chatBox.style.display = "none";
                    }
                    loadConversations();
                } catch (err) {
                    console.error("Failed to delete chat:", err);
                }
            };

            // Switch active conversation views
            div.addEventListener("click", function () {
                currentConversationId = chat.id;
                document.querySelectorAll(".chat-item").forEach(item => item.classList.remove("active"));
                div.classList.add("active");
                loadMessages(chat.id);
            });

            historyListElement.appendChild(div);
        });
    } catch (error) {
        console.error("Error loading history:", error);
    }
}

// Global window closer for open dropdowns
document.addEventListener("click", () => {
    document.querySelectorAll(".chat-menu").forEach(m => m.style.display = "none");
});

// ===============================
// Load Messages
// ===============================
async function loadMessages(conversationId) {
    welcomeScreen.style.display = "none";
    chatBox.style.display = "block";
    chatBox.innerHTML = "";

    try {
        const response = await fetch(`/messages/${conversationId}`);
        const messages = await response.json();

        messages.forEach(msg => {
            addMessage(msg.message, msg.role === "user" ? "user" : "bot");
        });

        scrollBottom();
    } catch (error) {
        console.error("Error retrieving messages:", error);
    }
}

// ===============================
// Suggestion Cards
// ===============================
document.querySelectorAll(".suggestion-card").forEach(card => {
    card.addEventListener("click", function () {
        messageInput.value = this.innerText.trim();
        sendMessage();
    });
});

// ===============================
// Search Chats
// ===============================
searchInput.addEventListener("input", function () {
    const value = this.value.toLowerCase();
    document.querySelectorAll(".chat-item").forEach(chat => {
        const title = chat.querySelector("span").innerText.toLowerCase();
        chat.style.display = title.includes(value) ? "flex" : "none";
    });
});

// ===============================
// Scroll to Bottom Helper
// ===============================
function scrollBottom() {
    chatBox.scrollTop = chatBox.scrollHeight;
}
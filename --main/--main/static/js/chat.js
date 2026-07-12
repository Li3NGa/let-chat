/**
 * 聊天室前端脚本
 * 支持自动重连、多房间、消息类型区分
 */

// ========== 状态管理 ==========
const state = {
    socket: null,
    currentUser: null,
    currentRoom: "default",
    reconnectAttempts: 0,
    maxReconnectAttempts: 10,
    isConnected: false,
};

// ========== DOM元素 ==========
const elements = {
    messages: document.getElementById("messages"),
    input: document.getElementById("messageInput"),
    sendBtn: document.getElementById("sendBtn"),
    onlineCount: document.getElementById("onlineCount"),
    statusDot: document.getElementById("statusDot"),
    statusText: document.getElementById("statusText"),
    charCount: document.getElementById("charCount"),
    currentUser: document.getElementById("currentUser"),
    toast: document.getElementById("systemToast"),
    settingsModal: document.getElementById("settingsModal"),
    nicknameInput: document.getElementById("nicknameInput"),
    roomInput: document.getElementById("roomInput"),
};

// ========== 初始化 ==========
function init() {
    connectSocket();
    bindEvents();
    loadLocalSettings();
}

// ========== Socket.IO连接 ==========
function connectSocket() {
    updateConnectionStatus("connecting", "连接中...");
    
    state.socket = io({
        reconnection: true,
        reconnectionDelay: 1000,
        reconnectionDelayMax: 10000,
        reconnectionAttempts: state.maxReconnectAttempts,
    });

    // 连接成功
    state.socket.on("connect", () => {
        state.isConnected = true;
        state.reconnectAttempts = 0;
        updateConnectionStatus("connected", "已连接");
        showToast("连接成功", "success");
    });

    // 断开连接
    state.socket.on("disconnect", (reason) => {
        state.isConnected = false;
        updateConnectionStatus("disconnected", "已断开");
        
        if (reason === "io server disconnect") {
            showToast("被服务器断开连接", "error");
        } else if (state.reconnectAttempts >= state.maxReconnectAttempts) {
            showToast("连接失败，请刷新页面重试", "error");
        }
    });

    // 重连中
    state.socket.on("reconnecting", (attemptNumber) => {
        state.reconnectAttempts = attemptNumber;
        updateConnectionStatus("connecting", `重连中 (${attemptNumber}/${state.maxReconnectAttempts})...`);
    });

    // 重连成功
    state.socket.on("reconnect", () => {
        showToast("重新连接成功", "success");
    });

    // 重连失败
    state.socket.on("reconnect_failed", () => {
        updateConnectionStatus("disconnected", "连接失败");
        showToast("重连次数已达上限", "error");
    });

    // ========== 业务事件 ==========
    
    // 用户信息
    state.socket.on("user_info", (data) => {
        state.currentUser = data.username;
        state.currentRoom = data.room_id || "default";
        elements.currentUser.textContent = `昵称: ${state.currentUser}`;
        elements.nicknameInput.value = state.currentUser;
        elements.roomInput.value = state.currentRoom;
        
        // 保存到本地
        localStorage.setItem("chat_nickname", state.currentUser);
        localStorage.setItem("chat_room", state.currentRoom);
    });

    // 历史消息
    state.socket.on("history", (data) => {
        if (data.messages && data.messages.length > 0) {
            // 只在首次加载时清空
            if (elements.messages.children.length === 0) {
                data.messages.forEach(msg => addMessage(msg));
                scrollToBottom();
            }
        }
    });

    // 新消息
    state.socket.on("new_message", (data) => {
        addMessage(data);
        scrollToBottom();
    });

    // 系统消息
    state.socket.on("system_message", (data) => {
        addSystemMessage(data.content);
        scrollToBottom();
    });

    // 在线人数
    state.socket.on("online_count", (data) => {
        elements.onlineCount.textContent = data.count;
    });

    // 错误提示
    state.socket.on("error", (data) => {
        showToast(data.message || "发生错误", "error");
    });

    // 限流提示
    state.socket.on("rate_limit", (data) => {
        showToast(`${data.message} (等待 ${data.wait_seconds}s)`, "warning");
    });

    // 心跳响应
    state.socket.on("pong", () => {
        // 心跳正常
    });
}

// ========== 消息渲染 ==========
function addMessage(message) {
    const div = document.createElement("div");
    const isSelf = message.username === state.currentUser;
    
    div.className = `message ${isSelf ? "self" : "other"}`;
    
    const usernameHtml = isSelf ? "" : `<div class="message-username">${escapeHtml(message.username)}</div>`;
    const timeHtml = `<div class="message-time">${formatTime(message.time)}</div>`;
    
    div.innerHTML = `
        ${usernameHtml}
        <div class="message-content">${escapeHtml(message.content)}</div>
        ${timeHtml}
    `;
    
    elements.messages.appendChild(div);
}

function addSystemMessage(text) {
    const div = document.createElement("div");
    div.className = "message system";
    div.textContent = text;
    elements.messages.appendChild(div);
}

// ========== 发送消息 ==========
function sendMessage() {
    const text = elements.input.value.trim();
    
    if (!text) return;
    if (!state.isConnected) {
        showToast("未连接，请稍后再试", "warning");
        return;
    }
    
    state.socket.emit("send_message", { content: text });
    elements.input.value = "";
    updateCharCount();
    elements.input.focus();
}

// ========== 昵称管理 ==========
function changeNickname() {
    const newName = elements.nicknameInput.value.trim();
    
    if (!newName) {
        showToast("昵称不能为空", "warning");
        return;
    }
    
    if (newName.length > 16) {
        showToast("昵称不能超过16个字符", "warning");
        return;
    }
    
    state.socket.emit("set_nickname", { nickname: newName });
    closeSettings();
    showToast("昵称修改成功", "success");
}

// ========== 房间管理 ==========
function joinRoom() {
    const roomId = elements.roomInput.value.trim() || "default";
    
    if (roomId === state.currentRoom) {
        closeSettings();
        return;
    }
    
    // 清空消息
    elements.messages.innerHTML = "";
    state.socket.emit("join_room", { room_id: roomId });
    closeSettings();
    showToast(`已进入房间: ${roomId}`, "success");
}

// ========== 设置弹窗 ==========
function openSettings() {
    elements.nicknameInput.value = state.currentUser || "";
    elements.roomInput.value = state.currentRoom || "default";
    elements.settingsModal.classList.remove("hidden");
}

function closeSettings() {
    elements.settingsModal.classList.add("hidden");
}

// 点击弹窗外部关闭
document.addEventListener("click", (e) => {
    if (e.target === elements.settingsModal) {
        closeSettings();
    }
});

// ========== 表情 ==========
function insertEmoji(emoji) {
    elements.input.value += emoji;
    updateCharCount();
    elements.input.focus();
}

// ========== 工具函数 ==========
function updateConnectionStatus(status, text) {
    elements.statusDot.className = "status-dot";
    if (status === "connected") {
        elements.statusDot.classList.add("connected");
    } else if (status === "disconnected") {
        elements.statusDot.classList.add("disconnected");
    }
    elements.statusText.textContent = text;
}

function updateCharCount() {
    const count = elements.input.value.length;
    elements.charCount.textContent = `${count}/500`;
}

function scrollToBottom() {
    requestAnimationFrame(() => {
        elements.messages.scrollTop = elements.messages.scrollHeight;
    });
}

function showToast(message, type = "info") {
    elements.toast.textContent = message;
    elements.toast.className = `toast ${type}`;
    elements.toast.classList.remove("hidden");
    
    setTimeout(() => {
        elements.toast.classList.add("hidden");
    }, 3000);
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

function formatTime(isoString) {
    if (!isoString) return "";
    const date = new Date(isoString);
    const hours = date.getHours().toString().padStart(2, "0");
    const minutes = date.getMinutes().toString().padStart(2, "0");
    return `${hours}:${minutes}`;
}

function loadLocalSettings() {
    // 本地保存的昵称会在连接后自动尝试恢复
    const savedNickname = localStorage.getItem("chat_nickname");
    const savedRoom = localStorage.getItem("chat_room");
    if (savedRoom) {
        state.currentRoom = savedRoom;
    }
}

// ========== 事件绑定 ==========
function bindEvents() {
    // 回车发送
    elements.input.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    
    // 字数统计
    elements.input.addEventListener("input", updateCharCount);
    
    // 心跳
    setInterval(() => {
        if (state.isConnected) {
            state.socket.emit("ping");
        }
    }, 30000);
    
    // ESC关闭弹窗
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
            closeSettings();
        }
    });
}

// ========== 启动 ==========
document.addEventListener("DOMContentLoaded", init);

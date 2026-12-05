import { useState, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import ReactMarkdown from "react-markdown";
import "./Chat.css";
import { LogOut } from "lucide-react";
import remarkBreaks from "remark-breaks";

const API = "http://127.0.0.1:8001";
const storageKey = (userId) => `research_chats_${userId}`;
const migrationKey = (userId) => `research_chat_migration_${userId}`;
const getTitle = (text) => text.trim().slice(0, 60) || "New Chat";
const getLegacyChats = (userId) => {
  try {
    const value = JSON.parse(localStorage.getItem(storageKey(userId)) || "[]");
    return Array.isArray(value) ? value : [];
  } catch { return []; }
};

function Chat({ userId, userRole }) {
  const navigate = useNavigate();
  const [dbChats, setDbChats] = useState([]);
  const [dbMessages, setDbMessages] = useState({});
  const [legacyChats, setLegacyChats] = useState(() => getLegacyChats(userId));
  const [selected, setSelected] = useState(null); // {type: 'db'|'legacy', id}
  const [question, setQuestion] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [loadingChats, setLoadingChats] = useState(true);
  const [error, setError] = useState("");
  const migrationRunning = useRef(false);
  const legacyBackupKey = `research_chats_backup_${userId}`;

  const authHeaders = () => ({
    "Content-Type": "application/json",
    Authorization: `Bearer ${localStorage.getItem("token") || ""}`,
  });

  const request = async (path, options = {}) => {
    const response = await fetch(`${API}${path}`, {
      ...options,
      headers: { ...authHeaders(), ...(options.headers || {}) },
    });
    if (response.status === 401) {
      localStorage.removeItem("token");
      navigate("/login");
      throw new Error("Session expired. Please log in again.");
    }
    if (!response.ok) throw new Error(`Request failed (${response.status}): ${path}`);
    return response.json();
  };

  useEffect(() => {
    setLegacyChats(getLegacyChats(userId));
  }, [userId]);

  // Legacy history is retained until each chat is safely migrated.
  useEffect(() => {
    localStorage.setItem(storageKey(userId), JSON.stringify(legacyChats));
  }, [legacyChats, userId]);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      setLoadingChats(true);
      try {
        const data = await request("/chats");
        if (!cancelled) { setDbChats(data.chats); setError(""); }
      } catch (e) {
        if (!cancelled) setError(`Unable to load chats: ${e.message}`);
      } finally {
        if (!cancelled) setLoadingChats(false);
      }
    }
    load();
    return () => { cancelled = true; };
  }, [userId]);

  const openChat = async (chat) => {
    if (isLoading) return;
    setSelected({ type: chat.type, id: chat.id });
    setQuestion("");
    setError("");
    if (chat.type === "db" && !Object.prototype.hasOwnProperty.call(dbMessages, chat.id)) {
      try {
        const data = await request(`/chats/${chat.id}/messages`);
        setDbMessages((prev) => ({ ...prev, [chat.id]: data.messages }));
      } catch (e) { setError(`Unable to open chat: ${e.message}`); }
    }
  };

  const messages = !selected ? [] : selected.type === "db"
    ? (dbMessages[selected.id] || [])
    : (legacyChats.find((chat) => chat.id === selected.id)?.messages || []);

  const addDbMessage = (chatId, message) => setDbMessages((prev) => ({
    ...prev, [chatId]: [...(prev[chatId] || []), message],
  }));

  const deleteChat = async (chat) => {
    if (isLoading || !window.confirm(`Delete "${chat.title}"?`)) return;
    try {
      if (chat.type === "db") {
        await request(`/chats/${chat.id}`, { method: "DELETE" });
        setDbChats((prev) => prev.filter((item) => item.id !== chat.id));
        setDbMessages((prev) => {
          const next = { ...prev }; delete next[chat.id]; return next;
        });
      } else {
        setLegacyChats((prev) => prev.filter((item) => item.id !== chat.id));
      }
      if (selected?.id === chat.id && selected?.type === chat.type) setSelected(null);
    } catch (e) { setError(`Delete failed: ${e.message}`); }
  };

  // Resume-safe migration: record progress after each saved message.
  // Original localStorage history is NEVER deleted by migration.
  const migrateLegacyChat = async (legacyChat) => {
    if (!localStorage.getItem(legacyBackupKey)) {
      localStorage.setItem(legacyBackupKey, localStorage.getItem(storageKey(userId)) || "[]");
    }
    const key = migrationKey(userId);
    const state = JSON.parse(localStorage.getItem(key) || "{}");
    let progress = state[String(legacyChat.id)];
    if (!progress) {
      const created = await request("/chats", {
        method: "POST", body: JSON.stringify({ title: getTitle(legacyChat.title || legacyChat.messages?.find(m => m.role === "user")?.content || "New Chat") }),
      });
      progress = { id: created.id, saved: 0 };
      state[String(legacyChat.id)] = progress;
      localStorage.setItem(key, JSON.stringify(state));
      setDbChats((prev) => [created, ...prev]);
    }
    const items = legacyChat.messages || [];
    for (let i = progress.saved; i < items.length; i++) {
      const item = items[i];
      if (item.role === "user" || item.role === "assistant") {
        await request(`/chats/${progress.id}/messages`, {
          method: "POST", body: JSON.stringify({ role: item.role, content: item.content || " " }),
        });
      }
      progress.saved = i + 1;
      localStorage.setItem(key, JSON.stringify(state));
    }
    const data = await request(`/chats/${progress.id}/messages`);
    setDbMessages((prev) => ({ ...prev, [progress.id]: data.messages }));
    setLegacyChats((prev) => prev.filter((item) => item.id !== legacyChat.id));
    setSelected({ type: "db", id: progress.id });
    return progress.id;
  };

  const migrateAll = async () => {
    if (migrationRunning.current || isLoading) return;
    migrationRunning.current = true;
    setIsLoading(true);
    setError("");
    try {
      for (const chat of legacyChats) await migrateLegacyChat(chat);
      const data = await request("/chats");
      setDbChats(data.chats);
    } catch (e) { setError(`Migration paused: ${e.message}. You can retry safely.`); }
    finally { migrationRunning.current = false; setIsLoading(false); }
  };

  
const handleSend = async (event) => {
  event.preventDefault();

  const text = question.trim();

  if (text.length < 3 || isLoading) return;

  if (!localStorage.getItem("token")) {
    navigate("/login");
    return;
  }

  setIsLoading(true);
  setError("");

  let chat = selected;

  try {
    if (!chat) {
      const created = await request("/chats", {
        method: "POST",
        body: JSON.stringify({ title: getTitle(text) }),
      });

      setDbChats((prev) => [created, ...prev]);

      chat = { type: "db", id: created.id };
      setSelected(chat);
      setDbMessages((prev) => ({ ...prev, [created.id]: [] }));
    }

    if (chat.type === "legacy") {
      const original = legacyChats.find(
        (item) => item.id === chat.id
      );

      const id = await migrateLegacyChat(original);
      chat = { type: "db", id };
    }

    const savedUser = await request(
      `/chats/${chat.id}/messages`,
      {
        method: "POST",
        body: JSON.stringify({
          role: "user",
          content: text,
        }),
      }
    );

    addDbMessage(chat.id, savedUser);
    setQuestion("");

    const current = dbChats.find(
      (item) => item.id === chat.id
    );

    if (current?.title === "New Chat") {
      setDbChats((prev) =>
        prev.map((item) =>
          item.id === chat.id
            ? { ...item, title: getTitle(text) }
            : item
        )
      );
    }

    const answerData = await request("/research/ask", {
      method: "POST",
      body: JSON.stringify({ question: text }),
    });

    const savedAnswer = await request(
      `/chats/${chat.id}/messages`,
      {
        method: "POST",
        body: JSON.stringify({
          role: "assistant",
          content: answerData.answer || "No answer found.",
          source: answerData.source || null,
          sources: answerData.sources || [],
        }),
      }
    );

    addDbMessage(chat.id, savedAnswer);

  } catch (e) {
    setError(
      `Unable to complete request: ${e.message}. Your saved messages are preserved.`
    );
  } finally {
    setIsLoading(false);
  }
};

  const history = [
    ...dbChats.map((chat) => ({ ...chat, type: "db" })),
    ...legacyChats.map((chat) => ({ ...chat, type: "legacy" })),
  ];

  return (
    <div className="chat-layout">
      <aside className="chat-sidebar">
        <div className="sidebar-brand"><span className="brand-icon">✦</span><span>AI Research Agent</span></div>
        {userRole === "admin" && (
          <button type="button" className="back-dashboard-btn" onClick={() => navigate("/admin")}>← Back to Dashboard</button>
        )}
        <button type="button" className="new-chat-btn" disabled={isLoading} onClick={() => { setSelected(null); setQuestion(""); setError(""); }}>+ New Chat</button>
        <div className="sidebar-section">
          <p className="sidebar-label">CHAT HISTORY</p>
          {legacyChats.length > 0 && (
            <button type="button" className="back-dashboard-btn" disabled={isLoading} onClick={migrateAll}>
              Move {legacyChats.length} old chat(s) to database
            </button>
          )}
          {loadingChats ? <p className="empty-history">Loading chats...</p> : history.length === 0 ? (
            <p className="empty-history">No previous chats</p>
          ) : (
            <div className="history-list">
              {history.map((chat) => (
                <div key={`${chat.type}-${chat.id}`} className={`history-item ${selected?.id === chat.id && selected?.type === chat.type ? "active" : ""}`}>
                  <button type="button" className="history-title" disabled={isLoading} title={chat.title} onClick={() => openChat(chat)}>{chat.title || "Untitled Chat"}</button>
                  <button type="button" className="delete-chat-btn" disabled={isLoading} aria-label={`Delete ${chat.title}`} onClick={() => deleteChat(chat)}>×</button>
                </div>
              ))}
            </div>
          )}
        </div>
        <button type="button" className="logout-btn" onClick={() => { localStorage.removeItem("token"); localStorage.removeItem("user_id"); window.location.replace("/login"); }}><LogOut size={18} aria-hidden="true" />
<span>Log out</span></button>
      </aside>
      <main className="chat-main">
        <header className="chat-header"><h2>Research Assistant</h2><span className="header-status">● AI Assistant</span></header>
        <div className="chat-content">
          {error && <p role="alert" style={{ color: "#d9534f", padding: "12px" }}>{error}</p>}
          {messages.length === 0 ? (
            <div className="chat-welcome"><div className="welcome-icon">✦</div><h1>What would you like to research?</h1><p>Ask questions and explore information from uploaded documents and the web.</p></div>
          ) : (
            <div className="messages-list">
              {messages.map((message, index) => (
                <div key={message.id || index} className={`message ${message.role}`}>
                  <div className="message-avatar">{message.role === "user" ? "U" : "✦"}</div>
                  <div className="message-content">
                    <div className="markdown-content">{message.role === "assistant" ? <ReactMarkdown remarkPlugins={[remarkBreaks]}>
  {message.content}
</ReactMarkdown> : message.content}</div>
                   {message.role === "assistant" &&
                   ["document", "web"].includes(message.source) && (
                      <div className="answer-source">
                        <strong>Source: {message.source === "document" ? "Document" : message.source === "web" ? "Web Search" : "Unavailable"}</strong>
                        {message.sources?.map((source, i) => (
                          <div key={i} className="source-item">{typeof source === "string" ? <span>📄 {source}</span> : <a href={source.url} target="_blank" rel="noopener noreferrer">🔗 {source.title}</a>}</div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {isLoading && <div className="message assistant"><div className="message-avatar">✦</div><div className="message-content loading-text">Researching...</div></div>}
            </div>
          )}
        </div>
        <div className="chat-input-area">
          <form className="chat-input-box" onSubmit={handleSend}>
            <input type="text" placeholder="Ask a research question..." value={question} onChange={(e) => setQuestion(e.target.value)} maxLength={2000} disabled={isLoading || loadingChats} />
            <button type="submit" disabled={question.trim().length < 3 || isLoading || loadingChats}>{isLoading ? "Wait..." : "Send"}</button>
          </form>
          <p className="input-note">AI responses may contain mistakes. Verify important information.</p>
        </div>
      </main>
    </div>
  );
}

export default Chat;

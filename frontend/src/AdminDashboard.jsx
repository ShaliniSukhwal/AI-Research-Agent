
import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import "./AdminDashboard.css";
import { LogOut } from "lucide-react";

function AdminDashboard() {
  const navigate = useNavigate();

  const [activeTab, setActiveTab] = useState("overview");
  const [users, setUsers] = useState([]);
  const [loadingUsers, setLoadingUsers] = useState(false);
  const [usersError, setUsersError] = useState("");
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newUser, setNewUser] = useState({
    name: "",
    email: "",
    password: "",
  });
const [creatingUser, setCreatingUser] = useState(false);
const [createError, setCreateError] = useState("");
const [createSuccess, setCreateSuccess] = useState("");
const [refreshUsers, setRefreshUsers] = useState(0);
const [updatingUserId, setUpdatingUserId] = useState(null);
const [totalUsers, setTotalUsers] = useState(null);
const [totalDocuments, setTotalDocuments] = useState(null);
const [showUploadForm, setShowUploadForm] = useState(false);
const [selectedFile, setSelectedFile] = useState(null);
const [uploadingDocument, setUploadingDocument] = useState(false);
const [uploadError, setUploadError] = useState("");
const [uploadSuccess, setUploadSuccess] = useState("");
const [documents, setDocuments] = useState([]);
const [loadingDocuments, setLoadingDocuments] = useState(false);
const [refreshDocuments, setRefreshDocuments] = useState(0);
const [documentToDelete, setDocumentToDelete] = useState(null);

  // Logout
  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user_id");
    window.location.replace("/login");
  };

  useEffect(() => {
  if (activeTab !== "overview") return;

  const fetchUserCount = async () => {
    try {
      const token = localStorage.getItem("token");

      const response = await fetch(
        "http://127.0.0.1:8001/admin/users",
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!response.ok) {
        throw new Error("Failed to fetch users");
      }

      const data = await response.json();

      const userList = Array.isArray(data)
        ? data
        : data.users || [];

      setTotalUsers(userList.length);
    } catch (error) {
      console.error("User count error:", error);
      setTotalUsers(null);
    }
  };

  fetchUserCount();
}, [activeTab, refreshUsers]);

  // Fetch Users from Backend
  useEffect(() => {
    if (activeTab !== "users") return;

    const controller = new AbortController();

    const fetchUsers = async () => {
      setLoadingUsers(true);
      setUsersError("");

      try {
        const token = localStorage.getItem("token");

        const response = await fetch(
          "http://127.0.0.1:8001/admin/users",
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
            signal: controller.signal,
          }
        );

        if (!response.ok) {
          throw new Error(
            `Failed to fetch users (${response.status})`
          );
        }

        const data = await response.json();

        if (!controller.signal.aborted) {
          setUsers(
            Array.isArray(data)
              ? data
              : Array.isArray(data.users)
              ? data.users
              : []
          );
        }
      } catch (error) {
        if (error.name !== "AbortError") {
          setUsersError(error.message);
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoadingUsers(false);
        }
      }
    };

    fetchUsers();



    return () => controller.abort();
  }, [activeTab, refreshUsers]);

const handleCreateUser = async (event) => {
  event.preventDefault();

  if (creatingUser) return;

  setCreatingUser(true);
  setCreateError("");
  setCreateSuccess("");

  try {
    const token = localStorage.getItem("token");

    const response = await fetch(
      "http://127.0.0.1:8001/admin/users",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(newUser),
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : "Unable to create user."
      );
    }

    setCreateSuccess("User created successfully!");
    setNewUser({ name: "", email: "", password: "" });
    setShowCreateForm(false);
    setRefreshUsers((previous) => previous + 1);
  } catch (error) {
    setCreateError(error.message);
  } finally {
    setCreatingUser(false);
  }
};
useEffect(() => {
  if (activeTab !== "overview") return;

  const controller = new AbortController();

  const fetchDocumentsCount = async () => {
    try {
      const token = localStorage.getItem("token");

      const response = await fetch(
        "http://127.0.0.1:8001/documents/count",
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
          signal: controller.signal,
        }
      );

      if (!response.ok) {
        throw new Error("Failed to fetch documents count");
      }

      const data = await response.json();

      if (!controller.signal.aborted) {
        setTotalDocuments(data.total_documents);
      }
    } catch (error) {
      if (error.name !== "AbortError") {
        console.error("Documents count error:", error);
      }
    }
  };

  fetchDocumentsCount();

  return () => controller.abort();
}, [activeTab, refreshDocuments]);



const handleUploadDocument = async (event) => {
  event.preventDefault();

  if (!selectedFile || uploadingDocument) return;

  const allowedExtensions = [".pdf", ".docx", ".txt", ".csv", ".xlsx"];
  const extension = selectedFile.name
    .slice(selectedFile.name.lastIndexOf("."))
    .toLowerCase();

  setUploadError("");
  setUploadSuccess("");

  if (!allowedExtensions.includes(extension)) {
    setUploadError("Unsupported file format.");
    return;
  }

  if (selectedFile.size === 0) {
    setUploadError("File cannot be empty.");
    return;
  }

  if (selectedFile.size > 10 * 1024 * 1024) {
    setUploadError("File size must not exceed 10 MB.");
    return;
  }

  setUploadingDocument(true);

  try {
    const token = localStorage.getItem("token");
    const formData = new FormData();
    formData.append("file", selectedFile);

    const response = await fetch(
      "http://127.0.0.1:8001/documents/upload",
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: formData,
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : "Document upload failed."
      );
    }

    setUploadSuccess(
      `${selectedFile.name} uploaded and indexed successfully!`
    );
    setSelectedFile(null);
    setShowUploadForm(false);

    // Refresh document list after successful upload
    setRefreshDocuments((previous) => previous + 1);

    setTotalDocuments((previous) =>
      previous === null ? null : previous + 1
    );
  } catch (error) {
    setUploadError(error.message || "Document upload failed.");
  } finally {
    setUploadingDocument(false);
  }
};

useEffect(() => {
  if (activeTab !== "documents") return;

  const controller = new AbortController();

  const fetchDocuments = async () => {
    setLoadingDocuments(true);

    try {
      const token = localStorage.getItem("token");

      const response = await fetch(
        "http://127.0.0.1:8001/documents/",
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
          signal: controller.signal,
        }
      );

      if (!response.ok) {
        throw new Error(
          `Failed to fetch documents (${response.status})`
        );
      }

      const data = await response.json();

      if (!controller.signal.aborted) {
        setDocuments(
          Array.isArray(data.documents) ? data.documents : []
        );
      }
    } catch (error) {
      if (error.name !== "AbortError") {
        console.error("Documents fetch error:", error);
      }
    } finally {
      if (!controller.signal.aborted) {
        setLoadingDocuments(false);
      }
    }
  };

  fetchDocuments();

  return () => controller.abort();
}, [activeTab, refreshDocuments]);


const handleDeleteDocument = async () => {
  if (!documentToDelete) return;

  try {
    const token = localStorage.getItem("token");

    const response = await fetch(
      `http://127.0.0.1:8001/documents/${documentToDelete.document_id}`,
      {
        method: "DELETE",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    if (!response.ok) {
      const data = await response.json();
      throw new Error(data.detail || "Document deletion failed.");
    }

    setDocumentToDelete(null);

    // Refresh document list
    setRefreshDocuments((previous) => previous + 1);

    // Update document count
    setTotalDocuments((previous) =>
      previous === null ? null : Math.max(0, previous - 1)
    );

    alert("Document deleted successfully!");
  } catch (error) {
    alert(error.message || "Unable to delete document.");
  }
};


  return (
    <div className="admin-layout">
      {/* Sidebar */}
      <aside className="admin-sidebar">
        <h2>✦ AI Research Agent</h2>

        <button onClick={() => setActiveTab("overview")}>
          Overview
        </button>

        <button onClick={() => setActiveTab("users")}>
          User Management
        </button>

        <button onClick={() => setActiveTab("documents")}>
          Document Management
        </button>

        <button onClick={() => navigate("/chat")}>
          Research Chat
        </button>

        <button
          type="button"
          onClick={handleLogout}
          className="logout-btn"
        >
          <LogOut size={18} aria-hidden="true" />
          <span>Log out</span>
        </button>
      </aside>

      {/* Main Content */}
      <main className="admin-main">
        <header className="admin-header">
          <h2>Admin Dashboard</h2>
          <span>Administrator</span>
        </header>

        {/* Overview */}
        {activeTab === "overview" && (
          <section>
            <h1>Overview</h1>
            <p>
              Manage users, documents, and research activities.
            </p>

            <div className="admin-cards">
              <div className="admin-card">
                <h3>Total Users</h3>
                <p>{totalUsers === null ? "—" : totalUsers}</p>
              </div>

              <div className="admin-card">
                <h3>Total Documents</h3>
                  <p>{totalDocuments === null ? "—" : totalDocuments}</p>
              </div>
            </div>
          </section>
        )}

        {/* User Management */}
        {activeTab === "users" && (
          <section>
            <div className="user-management-header">
            <div>
              <h1>User Management</h1>
              <p>Manage registered users.</p>
            </div>

            {!showCreateForm && (
              <button
                type="button"
                className="create-user-btn"
                onClick={() => {
                  setShowCreateForm(true);
                  setCreateError("");
                  setCreateSuccess("");
                  setNewUser({ name: "", email: "", password: "" });
                }}
              >
                + Create User
              </button>
            )}
          </div>
  
{showCreateForm && (
  <div
    className="modal-overlay"
    onClick={() => {
      if (!creatingUser) setShowCreateForm(false);
    }}
  >
    <div
      className="create-user-modal"
      role="dialog"
      aria-modal="true"
      aria-labelledby="create-user-title"
      onClick={(e) => e.stopPropagation()}
    >
      <div className="modal-header">
        <div>
          <h2 id="create-user-title">Create New User</h2>
          <p>Enter details to add a new account.</p>
        </div>

        <button
          type="button"
          className="modal-close"
          aria-label="Close"
          disabled={creatingUser}
          onClick={() => setShowCreateForm(false)}
        >
          ×
        </button>
      </div>

      <form onSubmit={handleCreateUser} autoComplete="off">
        <div className="modal-body">
          <div className="form-field">
            <label htmlFor="new-user-name">Full Name</label>
            <input
              id="new-user-name"
              type="text"
              placeholder="Enter full name"
              value={newUser.name}
              onChange={(e) =>
                setNewUser({ ...newUser, name: e.target.value })
              }
              required
            />
          </div>

          <div className="form-field">
            <label htmlFor="new-user-email">Email Address</label>
            <input
              autoComplete="off"
              id="new-user-email"
              type="email"
              placeholder="name@example.com"
              value={newUser.email}
              onChange={(e) =>
                setNewUser({ ...newUser, email: e.target.value })
              }
              required
            />
          </div>

          <div className="form-field">
            <label htmlFor="new-user-password">Password</label>
            <input
              autoComplete="new-password"
              id="new-user-password"
              type="password"
              placeholder="Minimum 8 characters"
              value={newUser.password}
              onChange={(e) =>
                setNewUser({
                  ...newUser,
                  password: e.target.value,
                })
              }
              minLength={8}
              required
            />
          </div>

          {createError && (
            <p className="form-error">{createError}</p>
          )}
        </div>

        <div className="modal-footer">
          <button
            type="button"
            className="modal-cancel"
            disabled={creatingUser}
            onClick={() => setShowCreateForm(false)}
          >
            Cancel
          </button>

          <button
            type="submit"
            className="modal-submit"
            disabled={creatingUser}
          >
            {creatingUser ? "Creating..." : "Create User"}
          </button>
        </div>
      </form>
    </div>
  </div>
)}


            {loadingUsers && (
              <p>Loading users...</p>
            )}

            {usersError && (
              <p style={{ color: "red" }}>
                {usersError}
              </p>
            )}

            {!loadingUsers && !usersError && (
              <table className="users-table">
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>

                <tbody>
                  {users.length === 0 ? (
                    <tr>
                      <td colSpan={4}>
                        No users found.
                      </td>
                    </tr>
                  ) : (
                    users.map((user) => (
                      <tr key={user.id}>
                        <td>
                          {user.full_name ||
                            user.name ||
                            "—"}
                        </td>

                        <td>{user.email}</td>

                        <td>{user.role}</td>

                        <td>
                          <span
                            className={
                              user.is_active
                                ? "user-status-active"
                                : "user-status-inactive"
                            }
                          >
                            {user.is_active ? "Active" : "Inactive"}
                          </span>
                        </td>
                        <td>
                        {user.role === "admin" ? (
                          <span>—</span>
                        ) : (
                          <button
                            type="button"
                            className={
                              user.is_active
                                ? "deactivate-user-btn"
                                : "activate-user-btn"
                            }
                            onClick={() => handleUserStatus(user)}
                            disabled={updatingUserId !== null}
                          >
                            {updatingUserId === user.id
                              ? "Updating..."
                              : user.is_active
                              ? "Deactivate"
                              : "Activate"}
                          </button>
                        )}
                      </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            )}
          </section>
        )}

        {/* Document Management */}
        {activeTab === "documents" && (
          <section>
            <div className="user-management-header">
              <div>
                <h1>Document Management</h1>
                <p>Upload and manage research documents.</p>
              </div>
              <button
                type="button"
                className="create-user-btn"
                onClick={() => {
                  setSelectedFile(null);
                  setUploadError("");
                  setUploadSuccess("");
                  setShowUploadForm(true);
                }}
              >
                + Upload Document
              </button>
            </div>


<div className="documents-list">
  <h2>Uploaded Documents</h2>

  {loadingDocuments ? (
    <p>Loading documents...</p>
  ) : documents.length === 0 ? (
    <p>No documents uploaded yet.</p>
  ) : (
    
<table className="users-table">
  <thead>
    <tr>
      <th>File Name</th>
      <th>File Type</th>
      <th>Status</th>
      <th>Action</th>
    </tr>
  </thead>

  <tbody>
    {documents.map((doc) => (
      <tr key={doc.document_id}>
        <td>{doc.filename}</td>
        <td>
          {doc.filename.split(".").pop().toUpperCase()}
        </td>
        <td>
          <span className="user-status-active">
            Indexed
          </span>
        </td>
        <td>
          <button
            type="button"
            className="document-delete-btn"
            onClick={() => setDocumentToDelete(doc)}
          >
            Delete
          </button>
        </td>
      </tr>
    ))}
  </tbody>
</table>

  )}
</div>


            {uploadSuccess && <p role="status">{uploadSuccess}</p>}

            {showUploadForm && (
              <div className="modal-overlay">
                <div
                  className="create-user-modal"
                  role="dialog"
                  aria-modal="true"
                  aria-labelledby="upload-document-title"
                >
                  <div className="modal-header">
                    <div>
                      <h2 id="upload-document-title">Upload Document</h2>
                      <p>Select a document to index for research.</p>
                    </div>
                    <button
                      type="button"
                      className="modal-close"
                      aria-label="Close"
                      disabled={uploadingDocument}
                      onClick={() => setShowUploadForm(false)}
                    >
                      ×
                    </button>
                  </div>

                  <form onSubmit={handleUploadDocument}>
                    <div className="modal-body">
                      <div className="form-field">
                        <label htmlFor="document-file">Select Document</label>
                        <input
                          id="document-file"
                          type="file"
                          accept=".pdf,.docx,.txt,.csv,.xlsx"
                          required
                          disabled={uploadingDocument}
                          onChange={(event) => {
                            setSelectedFile(event.target.files?.[0] || null);
                            setUploadError("");
                          }}
                        />
                        <p>Supported: PDF, DOCX, TXT, CSV, XLSX (Max 10 MB)</p>
                      </div>
                      {uploadError && (
                        <p className="form-error" role="alert">{uploadError}</p>
                      )}
                    </div>

                    <div className="modal-footer">
                      <button
                        type="button"
                        className="modal-cancel"
                        disabled={uploadingDocument}
                        onClick={() => setShowUploadForm(false)}
                      >
                        Cancel
                      </button>
                      <button
                        type="submit"
                        className="modal-submit"
                        disabled={!selectedFile || uploadingDocument}
                      >
                        {uploadingDocument ? "Uploading..." : "Upload Document"}
                      </button>
                    </div>
                  </form>
                </div>
              </div>
            )}
          </section>
        )}
      </main>


{documentToDelete && (
  <div className="modal-overlay">
    <div className="create-user-modal">
      <div className="modal-header">
        <h3>Delete Document?</h3>
        <button
          type="button"
          className="modal-close"
          onClick={() => setDocumentToDelete(null)}
        >
          ×
        </button>
      </div>

      <div className="modal-body">
        <p>
          Are you sure you want to delete
          <strong> {documentToDelete.filename}</strong>?
        </p>
        <p>This action cannot be undone.</p>
      </div>

      <div className="modal-footer">
        <button
          type="button"
          className="modal-cancel delete-modal-cancel"
          onClick={() => setDocumentToDelete(null)}
        >
          Cancel
        </button>

        <button
          type="button"
          className="modal-submit delete-modal-confirm"
          onClick={handleDeleteDocument}
        >
          Delete
        </button>
      </div>
    </div>
  </div>
)}

    </div>
  );
}

export default AdminDashboard;

import { useEffect, useState } from "react";

const apiUrl = import.meta.env.VITE_API_URL;

function App() {
  const [items, setItems] = useState([]);
  const [title, setTitle] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const apiReady = Boolean(apiUrl);

  async function request(path, options = {}) {
    if (!apiReady) {
      throw new Error("Set VITE_API_URL in frontend/.env");
    }

    const response = await fetch(`${apiUrl}${path}`, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.message || "Request failed");
    }
    return data;
  }

  async function loadTodos() {
    setLoading(true);
    setError("");
    try {
      const data = await request("/todos");
      setItems(data.items || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadTodos();
  }, []);

  async function addTodo(event) {
    event.preventDefault();
    const trimmed = title.trim();
    if (!trimmed) return;

    setError("");
    try {
      await request("/todos", {
        method: "POST",
        body: JSON.stringify({ title: trimmed }),
      });
      setTitle("");
      loadTodos();
    } catch (err) {
      setError(err.message);
    }
  }

  async function toggleTodo(item) {
    setError("");
    try {
      await request(`/todos/${item.id}`, {
        method: "PUT",
        body: JSON.stringify({ completed: !item.completed }),
      });
      loadTodos();
    } catch (err) {
      setError(err.message);
    }
  }

  async function renameTodo(item) {
    const nextTitle = window.prompt("Edit todo title", item.title);
    if (!nextTitle) return;

    setError("");
    try {
      await request(`/todos/${item.id}`, {
        method: "PUT",
        body: JSON.stringify({ title: nextTitle }),
      });
      loadTodos();
    } catch (err) {
      setError(err.message);
    }
  }

  async function removeTodo(id) {
    setError("");
    try {
      await request(`/todos/${id}`, { method: "DELETE" });
      loadTodos();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <main className="container">
      <h1>Simple Todo CRUD</h1>
      <p className="hint">Python Lambda + API Gateway + DynamoDB + React</p>

      {!apiReady && (
        <p className="error">Set `VITE_API_URL` first (see `frontend/.env.example`).</p>
      )}

      <form onSubmit={addTodo} className="row">
        <input
          value={title}
          onChange={(event) => setTitle(event.target.value)}
          placeholder="Add a todo..."
        />
        <button type="submit" disabled={!apiReady}>
          Add
        </button>
      </form>

      {loading && <p>Loading...</p>}
      {error && <p className="error">{error}</p>}

      <ul>
        {items.map((item) => (
          <li key={item.id} className={item.completed ? "done" : ""}>
            <label>
              <input
                type="checkbox"
                checked={item.completed}
                onChange={() => toggleTodo(item)}
              />
              <span>{item.title}</span>
            </label>
            <div className="actions">
              <button type="button" onClick={() => renameTodo(item)}>
                Edit
              </button>
              <button type="button" onClick={() => removeTodo(item.id)}>
                Delete
              </button>
            </div>
          </li>
        ))}
      </ul>
    </main>
  );
}

export default App;

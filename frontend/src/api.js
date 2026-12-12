const TOKEN_KEY = "agriflow_token";

// Empty in local dev (Vite proxies /api). Set VITE_API_URL when the backend is hosted elsewhere.
const API_BASE = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

export const getToken = () => localStorage.getItem(TOKEN_KEY);

export const setToken = (token) => {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
};

async function send(path, options) {
  const res = await fetch(`${API_BASE}/api${path}`, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || "Something went wrong");
  return data;
}

function authHeaders() {
  const token = getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function api(path, { method = "GET", body } = {}) {
  return send(path, {
    method,
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: body ? JSON.stringify(body) : undefined,
  });
}

export async function uploadImage(file) {
  const form = new FormData();
  form.append("image", file);
  const data = await send("/upload", { method: "POST", headers: authHeaders(), body: form });
  return data.url;
}

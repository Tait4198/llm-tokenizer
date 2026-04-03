const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/$/, "");

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {})
    },
    ...options
  });

  if (!response.ok) {
    let detail = `Request failed: ${response.status}`;
    try {
      const data = await response.json();
      detail = data.detail || detail;
    } catch {
      // Ignore invalid JSON responses.
    }
    throw new Error(detail);
  }

  return response.json();
}

export function getApiBaseUrl() {
  return API_BASE_URL;
}

export function fetchTokenizers() {
  return request("/tokenizers", { method: "GET" });
}

export function tokenize(payload) {
  return request("/tokenize", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function visualize(payload) {
  return request("/visualize", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function detokenize(payload) {
  return request("/detokenize", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `HTTP ${response.status}`);
  }

  return response.json();
}

export function fetchAdminBootstrap() {
  return request("/api/admin/bootstrap", {
    cache: "no-store",
  });
}

export function buildApiUrl(path) {
  return `${API_BASE}${path}`;
}

export function updateAdminStatus(resource, id, status) {
  return request(`/api/admin/${resource}/${id}/status`, {
    method: "POST",
    body: JSON.stringify({ status }),
  });
}

export function updateAdminSettings(settings) {
  return request("/api/admin/settings", {
    method: "POST",
    body: JSON.stringify(settings),
  });
}

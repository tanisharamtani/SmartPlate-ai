// Backend URL. Change this if the backend runs on another machine.
export const DEFAULT_API = "http://localhost:8000/api";

async function request(apiUrl, path, options) {
  const res = await fetch(`${apiUrl}${path}`, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || "Server error");
  return data;
}

// Check if the backend is running
export const checkHealth = (apiUrl) => request(apiUrl, "/health");

// Send an image to the backend and get the detected plate
export function detectPlate(apiUrl, file) {
  const fd = new FormData();
  fd.append("file", file);
  return request(apiUrl, "/detect", { method: "POST", body: fd });
}

// Load all saved detections
export const fetchHistory = (apiUrl) => request(apiUrl, "/history");

// Delete all saved detections
export const clearHistory = (apiUrl) => request(apiUrl, "/history", { method: "DELETE" });

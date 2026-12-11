// Backend ready hone par sirf is URL ko badalna hai
export const DEFAULT_API = "http://localhost:8000/api";

// Backend se number plate detect karwata hai
// Expected response: { plate: "DL 8C AX 7321", confidence: 0.96 }
export async function detectPlate(apiUrl, file) {
  const fd = new FormData();
  fd.append("file", file);
  const res = await fetch(`${apiUrl}/detect`, { method: "POST", body: fd });
  if (!res.ok) throw new Error("Server error");
  const data = await res.json();
  return { plate: data.plate, conf: Math.round((data.confidence ?? 0) * 100) };
}

// Demo data (backend ready hone tak)
export const demoHistory = [
  { id: 1, time: "2026-12-10 10:24", plate: "DL 8C AX 7321", conf: 96, img: null },
  { id: 2, time: "2026-12-10 09:12", plate: "UP 16 BK 4587", conf: 91, img: null },
  { id: 3, time: "2026-12-09 17:36", plate: "HR 26 DV 9043", conf: 88, img: null },
];
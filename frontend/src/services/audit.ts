const API_URL = "http://127.0.0.1:8000";

export async function obtenerAuditoria() {
  const response = await fetch(`${API_URL}/analytics/audit`);

  if (!response.ok) {
    throw new Error("No fue posible obtener la auditoría.");
  }

  return response.json();
}
import { useEffect, useState } from "react";
import { obtenerAuditoria } from "../services/audit";
import { Link } from "react-router-dom";

interface ResumenAuditoria {
  total_eventos: number;
  accesos_permitidos: number;
  accesos_bloqueados: number;
  respuestas_exitosas: number;
}

interface RegistroAuditoria {
  fecha_hora: string;
  usuario: string;
  rol: string;
  area_usuario: string;
  pregunta: string;
  documento_consultado: string;
  area_documento: string;
  score: number;
  acceso_permitido: boolean;
  motivo_bloqueo: string;
  respuesta_exitosa: boolean;
  tiempo_respuesta: number;
  modelo_llm: string;
}

interface AuditoriaResponse {
  resumen: ResumenAuditoria;
  registros: RegistroAuditoria[];
}

function AuditPage() {
  const [auditoria, setAuditoria] = useState<AuditoriaResponse | null>(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function cargarAuditoria() {
      try {
        setCargando(true);
        setError("");

        const datos = await obtenerAuditoria();
        setAuditoria(datos);
      } catch (error) {
        console.error(error);
        setError("No fue posible cargar los registros de auditoría.");
      } finally {
        setCargando(false);
      }
    }

    cargarAuditoria();
  }, []);

  if (cargando) {
    return <p>Cargando auditoría...</p>;
  }

  if (error) {
    return <p>{error}</p>;
  }

  if (!auditoria) {
    return <p>No hay información de auditoría disponible.</p>;
  }

  return (
    <main style={{ padding: "24px" }}>
      <header
        style={{
            marginBottom: "24px",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "flex-start",
            gap: "16px",
            flexWrap: "wrap",
        }}
        >
        <div>
            <h1>Auditoría y trazabilidad</h1>

            <p>
            Consulta los accesos permitidos, bloqueos y respuestas generadas por
            el asistente empresarial.
            </p>
        </div>

        <nav
            style={{
            display: "flex",
            gap: "12px",
            flexWrap: "wrap",
            }}
        >
            <Link to="/" style={estiloBoton}>
            Chat
            </Link>

            <Link to="/dashboard" style={estiloBoton}>
            Dashboard
            </Link>
        </nav>
        </header>

      <section
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
          gap: "16px",
          marginBottom: "28px",
        }}
      >
        <article style={estiloTarjeta}>
          <span>Total de eventos</span>
          <strong style={estiloNumero}>
            {auditoria.resumen.total_eventos}
          </strong>
        </article>

        <article style={estiloTarjeta}>
          <span>Accesos permitidos</span>
          <strong style={estiloNumero}>
            {auditoria.resumen.accesos_permitidos}
          </strong>
        </article>

        <article style={estiloTarjeta}>
          <span>Accesos bloqueados</span>
          <strong style={estiloNumero}>
            {auditoria.resumen.accesos_bloqueados}
          </strong>
        </article>

        <article style={estiloTarjeta}>
          <span>Respuestas exitosas</span>
          <strong style={estiloNumero}>
            {auditoria.resumen.respuestas_exitosas}
          </strong>
        </article>
      </section>

      <section>
        <h2>Registro de actividad</h2>

        <div style={{ overflowX: "auto" }}>
          <table
            style={{
              width: "100%",
              borderCollapse: "collapse",
              marginTop: "16px",
            }}
          >
            <thead>
              <tr>
                <th style={estiloEncabezado}>Fecha</th>
                <th style={estiloEncabezado}>Usuario</th>
                <th style={estiloEncabezado}>Rol</th>
                <th style={estiloEncabezado}>Pregunta</th>
                <th style={estiloEncabezado}>Documento</th>
                <th style={estiloEncabezado}>Área</th>
                <th style={estiloEncabezado}>Acceso</th>
                <th style={estiloEncabezado}>Resultado</th>
                <th style={estiloEncabezado}>Tiempo</th>
                <th style={estiloEncabezado}>Modelo</th>
              </tr>
            </thead>

            <tbody>
              {auditoria.registros.map((registro, indice) => (
                <tr key={`${registro.fecha_hora}-${indice}`}>
                  <td style={estiloCelda}>
                    {new Date(registro.fecha_hora).toLocaleString()}
                  </td>

                  <td style={estiloCelda}>{registro.usuario}</td>

                  <td style={estiloCelda}>{registro.rol || "Sin rol"}</td>

                  <td style={estiloCelda}>{registro.pregunta}</td>

                  <td style={estiloCelda}>
                    {registro.documento_consultado || "Sin documento"}
                  </td>

                  <td style={estiloCelda}>
                    {registro.area_documento || "Sin área"}
                  </td>

                  <td style={estiloCelda}>
                    {registro.acceso_permitido ? "Permitido" : "Bloqueado"}
                  </td>

                  <td style={estiloCelda}>
                    {registro.respuesta_exitosa ? "Exitosa" : "No exitosa"}
                  </td>

                  <td style={estiloCelda}>
                    {registro.tiempo_respuesta.toFixed(2)} s
                  </td>

                  <td style={estiloCelda}>
                    {registro.modelo_llm || "No aplica"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  );
}

const estiloTarjeta = {
  padding: "18px",
  border: "1px solid #d9d9d9",
  borderRadius: "10px",
  backgroundColor: "#ffffff",
  display: "flex",
  flexDirection: "column" as const,
  gap: "8px",
};

const estiloNumero = {
  fontSize: "28px",
};

const estiloEncabezado = {
  textAlign: "left" as const,
  padding: "12px",
  borderBottom: "2px solid #d9d9d9",
  backgroundColor: "#f5f5f5",
  whiteSpace: "nowrap" as const,
};

const estiloCelda = {
  padding: "12px",
  borderBottom: "1px solid #e5e5e5",
  verticalAlign: "top" as const,
};
const estiloBoton = {
  padding: "10px 16px",
  border: "1px solid #d9d9d9",
  borderRadius: "8px",
  backgroundColor: "#ffffff",
  color: "#1e293b",
  textDecoration: "none",
  fontWeight: 600,
};

export default AuditPage;
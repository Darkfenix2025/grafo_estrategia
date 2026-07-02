import { useState, useRef } from "react";
import { ingestCase } from "../api/client";
import type { IngestResult } from "../api/client";

interface Props {
  onIngested?: (result: IngestResult) => void;
}

const CASE_TYPES = [
  { value: "", label: "Detectar automáticamente" },
  { value: "divorcio", label: "Divorcio" },
  { value: "division_bienes", label: "División de bienes" },
  { value: "insania", label: "Insanía / Interdicción" },
  { value: "comunicacion", label: "Comunicación / Visitas" },
  { value: "alimentos", label: "Alimentos" },
  { value: "violencia", label: "Violencia" },
  { value: "tenencia", label: "Tenencia / Custodia" },
];

export default function IngestForm({ onIngested }: Props) {
  const [file, setFile] = useState<File | null>(null);
  const [clientName, setClientName] = useState("");
  const [clientDni, setClientDni] = useState("");
  const [caseNumber, setCaseNumber] = useState("");
  const [caseType, setCaseType] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<IngestResult | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file || !clientName.trim()) return;

    const formData = new FormData();
    formData.append("file", file);
    formData.append("client_name", clientName.trim());
    if (clientDni.trim()) formData.append("client_dni", clientDni.trim());
    if (caseNumber.trim()) formData.append("case_number", caseNumber.trim());
    if (caseType) formData.append("case_type", caseType);

    setLoading(true);
    setResult(null);
    try {
      const res = await ingestCase(formData);
      setResult(res);
      setFile(null);
      setCaseNumber("");
      if (fileRef.current) fileRef.current.value = "";
      onIngested?.(res);
    } catch (e: any) {
      alert(`Error en ingesta: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: 20, border: "1px solid #e5e7eb", borderRadius: 8, background: "#fafafa", marginBottom: 20 }}>
      <h3 style={{ margin: "0 0 16px", fontSize: 16 }}>Ingresar expediente</h3>
      <form onSubmit={handleSubmit}>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginBottom: 12 }}>
          <div style={{ gridColumn: "1 / -1" }}>
            <label style={labelStyle}>Archivo .md del expediente *</label>
            <input
              ref={fileRef}
              type="file"
              accept=".md,.txt"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              required
              style={{ ...inputStyle, padding: "6px 10px" }}
            />
          </div>
          <div>
            <label style={labelStyle}>Nombre del cliente *</label>
            <input
              value={clientName}
              onChange={(e) => setClientName(e.target.value)}
              placeholder="Ej: García, María"
              required
              style={inputStyle}
            />
          </div>
          <div>
            <label style={labelStyle}>DNI del cliente</label>
            <input
              value={clientDni}
              onChange={(e) => setClientDni(e.target.value)}
              placeholder="Ej: 28.456.789"
              style={inputStyle}
            />
          </div>
          <div>
            <label style={labelStyle}>Número de expediente</label>
            <input
              value={caseNumber}
              onChange={(e) => setCaseNumber(e.target.value)}
              placeholder="Ej: GAM655-1085991"
              style={inputStyle}
            />
          </div>
          <div>
            <label style={labelStyle}>Tipo de caso</label>
            <select
              value={caseType}
              onChange={(e) => setCaseType(e.target.value)}
              style={inputStyle}
            >
              {CASE_TYPES.map((t) => (
                <option key={t.value} value={t.value}>{t.label}</option>
              ))}
            </select>
          </div>
        </div>
        <button
          type="submit"
          disabled={loading || !file || !clientName.trim()}
          style={{
            padding: "8px 20px",
            border: "none",
            borderRadius: 6,
            background: loading ? "#9ca3af" : "#16a34a",
            color: "#fff",
            cursor: loading ? "default" : "pointer",
            fontWeight: 500,
            fontSize: 13,
          }}
        >
          {loading ? "Procesando..." : "Ingresar expediente"}
        </button>
      </form>

      {result && (
        <div style={{
          marginTop: 12,
          padding: 12,
          border: "1px solid #bbf7d0",
          borderRadius: 6,
          background: "#f0fdf4",
          fontSize: 13,
        }}>
          <p style={{ margin: "0 0 4px", fontWeight: 600, color: "#16a34a" }}>Expediente ingresado</p>
          <p style={{ margin: "0 0 2px" }}>ID: {result.case_id} — Cliente ID: {result.client_id}</p>
          <p style={{ margin: "0 0 2px" }}>Secciones detectadas: {result.sections_count}</p>
          <p style={{ margin: 0, color: "#555" }}>{result.summary.slice(0, 200)}...</p>
        </div>
      )}
    </div>
  );
}

const labelStyle: React.CSSProperties = {
  display: "block",
  fontSize: 12,
  fontWeight: 500,
  color: "#374151",
  marginBottom: 4,
};

const inputStyle: React.CSSProperties = {
  width: "100%",
  padding: "8px 10px",
  border: "1px solid #d1d5db",
  borderRadius: 6,
  fontSize: 13,
  fontFamily: "inherit",
  boxSizing: "border-box",
};

import { useState } from "react";
import { searchSemantic } from "../api/client";

interface SearchResult {
  content: string;
  metadata: Record<string, any>;
}

export default function SearchBar() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [analysis, setAnalysis] = useState("");
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);

  const handleSearch = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setSearched(false);
    try {
      const data = await searchSemantic(query.trim());
      setResults(data.results || []);
      setAnalysis(data.analysis || "");
      setSearched(true);
    } catch (e: any) {
      alert(`Error en búsqueda: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") handleSearch();
  };

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <h2 style={{ margin: "0 0 4px", fontSize: 18 }}>Búsqueda Semántica</h2>
        <p style={{ margin: "0 0 12px", fontSize: 12, color: "#666" }}>
          Buscá por conceptos, hechos o estrategias en todos los expedientes
        </p>
        <div style={{ display: "flex", gap: 8 }}>
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder='Ej: "pruebas de violencia doméstica" o "resoluciones sobre alimentos"'
            style={{
              flex: 1,
              padding: "10px 14px",
              border: "1px solid #d1d5db",
              borderRadius: 8,
              fontSize: 14,
              fontFamily: "inherit",
              outline: "none",
            }}
          />
          <button
            onClick={handleSearch}
            disabled={loading || !query.trim()}
            style={{
              padding: "10px 20px",
              border: "none",
              borderRadius: 8,
              background: loading ? "#9ca3af" : "#2563eb",
              color: "#fff",
              cursor: loading ? "default" : "pointer",
              fontWeight: 500,
              fontSize: 14,
              flexShrink: 0,
            }}
          >
            {loading ? "Buscando..." : "Buscar"}
          </button>
        </div>
      </div>

      {/* Análisis LLM */}
      {searched && analysis && (
        <div style={{
          padding: 16,
          border: "1px solid #e0e7ff",
          borderLeft: "4px solid #6366f1",
          borderRadius: 8,
          background: "#eef2ff",
          marginBottom: 16,
        }}>
          <p style={{ margin: "0 0 6px", fontSize: 12, fontWeight: 600, color: "#6366f1" }}>
            Análisis de Gemini
          </p>
          <p style={{ margin: 0, fontSize: 13, lineHeight: 1.6, whiteSpace: "pre-wrap" }}>
            {analysis}
          </p>
        </div>
      )}

      {/* Fragmentos encontrados */}
      {searched && results.length === 0 && (
        <p style={{ color: "#999", fontSize: 13, textAlign: "center", marginTop: 24 }}>
          No se encontraron fragmentos relevantes para esa búsqueda
        </p>
      )}

      {results.length > 0 && (
        <div>
          <p style={{ margin: "0 0 10px", fontSize: 12, color: "#666" }}>
            {results.length} fragmento{results.length !== 1 ? "s" : ""} encontrado{results.length !== 1 ? "s" : ""}:
          </p>
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            {results.map((r, i) => (
              <div
                key={i}
                style={{
                  padding: 14,
                  border: "1px solid #e5e7eb",
                  borderRadius: 8,
                  background: "#fff",
                }}
              >
                <div style={{ display: "flex", gap: 8, marginBottom: 8, flexWrap: "wrap" }}>
                  {r.metadata.case_id && (
                    <span style={badgeStyle}>Expediente #{r.metadata.case_id}</span>
                  )}
                  {r.metadata.section_type && (
                    <span style={{ ...badgeStyle, background: "#f0fdf4", borderColor: "#bbf7d0", color: "#16a34a" }}>
                      {r.metadata.section_type}
                    </span>
                  )}
                </div>
                <p style={{ margin: 0, fontSize: 13, lineHeight: 1.5, color: "#374151" }}>
                  {r.content}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

const badgeStyle: React.CSSProperties = {
  display: "inline-block",
  padding: "2px 8px",
  borderRadius: 10,
  background: "#eff6ff",
  border: "1px solid #bfdbfe",
  color: "#2563eb",
  fontSize: 11,
  fontWeight: 500,
};

import { useEffect, useRef } from "react";
import cytoscape from "cytoscape";
import { getClientGraph } from "../api/client";
import type { GraphData } from "../api/client";

interface Props {
  clientId: number;
}

const NODE_COLORS: Record<string, string> = {
  client: "#3b82f6",
  case: "#22c55e",
  entity: "#eab308",
  hallazgo: "#f97316",
  presentacion: "#a855f7",
  pattern: "#ef4444",
};

export default function GraphView({ clientId }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<cytoscape.Core | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    let cancelled = false;

    getClientGraph(clientId).then((data: GraphData) => {
      if (cancelled || !containerRef.current) return;

      // Destruir instancia anterior
      if (cyRef.current) {
        cyRef.current.destroy();
      }

      const elements: cytoscape.ElementDefinition[] = [
        ...data.nodes.map((n) => ({
          data: { id: n.id, label: n.label, nodeType: n.type },
        })),
        ...data.edges.map((e) => ({
          data: { id: e.id, source: e.source, target: e.target, label: e.label },
        })),
      ];

      cyRef.current = cytoscape({
        container: containerRef.current,
        elements,
        style: [
          {
            selector: "node",
            style: {
              label: "data(label)",
              "background-color": (ele: any) => NODE_COLORS[ele.data("nodeType")] || "#94a3b8",
              color: "#1e293b",
              "text-valign": "bottom",
              "text-margin-y": 6,
              "font-size": "11px",
              width: 40,
              height: 40,
              "border-width": 2,
              "border-color": "#fff",
            } as any,
          },
          {
            selector: "edge",
            style: {
              label: "data(label)",
              "font-size": "9px",
              color: "#6b7280",
              "text-rotation": "autorotate",
              "curve-style": "bezier",
              "target-arrow-shape": "triangle",
              "target-arrow-color": "#9ca3af",
              "line-color": "#d1d5db",
              width: 1.5,
            } as any,
          },
          {
            selector: "node:selected",
            style: {
              "border-width": 3,
              "border-color": "#2563eb",
            },
          },
        ],
        layout: { name: "cose", idealEdgeLength: 120, nodeRepulsion: 6000 } as any,
        minZoom: 0.3,
        maxZoom: 3,
      });

      // Tooltip on hover
      cyRef.current.on("mouseover", "node", (e) => {
        const node = e.target;
        containerRef.current!.title = `${node.data("nodeType")}: ${node.data("label")}`;
      });
    });

    return () => {
      cancelled = true;
      if (cyRef.current) {
        cyRef.current.destroy();
        cyRef.current = null;
      }
    };
  }, [clientId]);

  return (
    <div
      ref={containerRef}
      style={{
        width: "100%",
        height: "100%",
        minHeight: 500,
        border: "1px solid #e5e7eb",
        borderRadius: 8,
        background: "#fafafa",
      }}
    />
  );
}

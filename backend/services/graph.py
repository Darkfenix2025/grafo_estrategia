import json
import networkx as nx
from sqlalchemy.orm import Session

from models.db import Case, Client, Entity, Pattern, Hallazgo, Presentacion, HallazgoCaso, HallazgoPresentacion


def build_client_graph(db: Session, client_id: int) -> dict:
    """Construye el grafo de conocimiento para un cliente."""
    G = nx.DiGraph()

    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        return {"nodes": [], "edges": []}

    # Nodo cliente
    G.add_node(f"client_{client.id}", label=client.name, type="client", data={"dni": client.dni})

    cases = db.query(Case).filter(Case.client_id == client_id).all()

    for case in cases:
        case_id = f"case_{case.id}"
        G.add_node(
            case_id,
            label=case.case_number or f"Expediente {case.id}",
            type="case",
            data={"case_type": case.case_type, "source": case.source, "status": case.status},
        )
        G.add_edge(f"client_{client.id}", case_id, label="tiene")

        # Entidades del expediente
        entities = db.query(Entity).filter(Entity.case_id == case.id).all()
        for ent in entities:
            ent_id = f"entity_{ent.entity_type}_{ent.name}"
            if not G.has_node(ent_id):
                G.add_node(ent_id, label=ent.name, type="entity", data={"entity_type": ent.entity_type})
            G.add_edge(case_id, ent_id, label="menciona")

        # Presentaciones
        presentaciones = db.query(Presentacion).filter(Presentacion.case_id == case.id).all()
        for pres in presentaciones:
            pres_id = f"presentacion_{pres.id}"
            G.add_node(
                pres_id,
                label=pres.title,
                type="presentacion",
                data={"presentacion_type": pres.presentacion_type, "estado": pres.estado},
            )
            G.add_edge(case_id, pres_id, label="tiene_escrito")

            # Hallazgos que fundamentan la presentación
            for h in pres.hallazgos:
                h_id = f"hallazgo_{h.id}"
                if not G.has_node(h_id):
                    G.add_node(
                        h_id,
                        label=h.title,
                        type="hallazgo",
                        data={"hallazgo_type": h.hallazgo_type, "area_legal": h.area_legal},
                    )
                G.add_edge(h_id, pres_id, label="fundamenta")

    # Hallazgos vinculados al cliente
    hallazgos_caso = (
        db.query(HallazgoCaso)
        .join(Hallazgo, HallazgoCaso.hallazgo_id == Hallazgo.id)
        .join(Case, HallazgoCaso.case_id == Case.id)
        .filter(Case.client_id == client_id)
        .all()
    )
    for hc in hallazgos_caso:
        h = db.query(Hallazgo).filter(Hallazgo.id == hc.hallazgo_id).first()
        if h:
            h_id = f"hallazgo_{h.id}"
            if not G.has_node(h_id):
                G.add_node(
                    h_id,
                    label=h.title,
                    type="hallazgo",
                    data={"hallazgo_type": h.hallazgo_type, "area_legal": h.area_legal},
                )
            G.add_edge(h_id, f"case_{hc.case_id}", label=hc.relevance)

    return _graph_to_dict(G)


def build_full_graph(db: Session) -> dict:
    """Construye el grafo completo del estudio."""
    G = nx.DiGraph()

    clients = db.query(Client).all()
    for client in clients:
        G.add_node(f"client_{client.id}", label=client.name, type="client", data={})

        cases = db.query(Case).filter(Case.client_id == client.id).all()
        for case in cases:
            case_id = f"case_{case.id}"
            G.add_node(
                case_id,
                label=case.case_number or f"Exp {case.id}",
                type="case",
                data={"case_type": case.case_type},
            )
            G.add_edge(f"client_{client.id}", case_id, label="tiene")

            # Patrones
            patterns = db.query(Pattern).filter(Pattern.client_id == client.id).all()
            for pat in patterns:
                pat_id = f"pattern_{pat.id}"
                G.add_node(
                    pat_id,
                    label=pat.title,
                    type="pattern",
                    data={"pattern_type": pat.pattern_type, "priority": pat.priority},
                )
                G.add_edge(pat_id, case_id, label="conecta")

    # Hallazgos
    hallazgos = db.query(Hallazgo).all()
    for h in hallazgos:
        h_id = f"hallazgo_{h.id}"
        G.add_node(
            h_id,
            label=h.title,
            type="hallazgo",
            data={"hallazgo_type": h.hallazgo_type, "is_reusable": h.is_reusable},
        )
        if h.source_case_id:
            G.add_edge(h_id, f"case_{h.source_case_id}", label="originado_en")

    # Presentaciones
    presentaciones = db.query(Presentacion).all()
    for pres in presentaciones:
        pres_id = f"presentacion_{pres.id}"
        G.add_node(
            pres_id,
            label=pres.title,
            type="presentacion",
            data={"presentacion_type": pres.presentacion_type, "estado": pres.estado},
        )
        if pres.case_id:
            G.add_edge(f"case_{pres.case_id}", pres_id, label="tiene_escrito")

    return _graph_to_dict(G)


def _graph_to_dict(G: nx.DiGraph) -> dict:
    nodes = [
        {"id": n, "label": d.get("label", n), "type": d.get("type", "unknown"), "data": d.get("data", {})}
        for n, d in G.nodes(data=True)
    ]
    edges = [
        {"id": f"{u}_{v}_{i}", "source": u, "target": v, "label": d.get("label", "")}
        for i, (u, v, d) in enumerate(G.edges(data=True))
    ]
    return {"nodes": nodes, "edges": edges}
